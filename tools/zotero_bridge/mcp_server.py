"""Zero-dependency MCP stdio server for Zotero 7 Local API, Better BibTeX, and MARIA BibTeX sync."""

from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path
from typing import Any

# Support running either as `python -m tools.zotero_bridge.mcp_server` or `python tools/zotero_bridge/mcp_server.py`
if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.zotero_bridge.config import load_config
from tools.zotero_bridge.bib_sync import (
    DEFAULT_BIB_PATH,
    DEFAULT_REPORT_DIR,
    audit_latex_citations,
    make_default_client,
    search_bib_entries,
    sync_items_to_bib,
)
from tools.zotero_bridge.zotero_api import ZoteroClient, ZoteroError

SERVER_NAME = "maria-research-zotero"
SERVER_VERSION = "1.0.0"
SUPPORTED_PROTOCOLS = {"2024-11-05", "2025-03-26", "2025-06-18"}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "zotero_status",
        "description": (
            "Check connectivity to Zotero 7 Local API (localhost:23119/api) and "
            "Better BibTeX JSON-RPC, returning item/collection counts and setup diagnostics."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "zotero_list_collections",
        "description": (
            "List Zotero collections (folders) with keys, hierarchical paths, parent links, and item counts. "
            "Can optionally filter to the default project collection subtree or a specific root collection."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "top_only": {
                    "type": "boolean",
                    "description": "If true, only list direct children (or top-level collections).",
                    "default": False,
                },
                "root_collection": {
                    "type": "string",
                    "description": "Optional collection key, exact name, or 'Parent/Child' path to list its subtree.",
                },
                "use_default_collection": {
                    "type": "boolean",
                    "description": "If true (default when ZOTERO_DEFAULT_COLLECTION is set), scope listing to the default collection and its subcollections. Set false to list the whole Zotero library.",
                    "default": True,
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "zotero_search_items",
        "description": (
            "Search items in the local Zotero library by keyword, collection (key, name, or 'Parent/Child' path), "
            "tag, or item type. Automatically searches within the configured default collection and all its "
            "subcollections unless use_default_collection=false or collection_key='*'."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search query (leave empty to list recent items).",
                    "default": "",
                },
                "collection_key": {
                    "type": "string",
                    "description": "Optional Zotero collection key, exact name, or 'Parent/Child' path. Pass '*' or 'all' to search the entire library.",
                },
                "include_subcollections": {
                    "type": "boolean",
                    "description": "When searching a collection, recursively include all descendant subcollections (default: true).",
                    "default": True,
                },
                "use_default_collection": {
                    "type": "boolean",
                    "description": "If true (default) and collection_key is omitted, automatically scope search to ZOTERO_DEFAULT_COLLECTION (+ subcollections).",
                    "default": True,
                },
                "tag": {"type": "string", "description": "Optional Zotero tag filter."},
                "item_type": {
                    "type": "string",
                    "description": "Optional Zotero itemType (e.g., journalArticle, book, conferencePaper).",
                },
                "qmode": {
                    "type": "string",
                    "enum": ["titleCreatorYear", "everything"],
                    "description": "Search scope: 'titleCreatorYear' (fast metadata) or 'everything' (includes indexed PDF fulltext and notes).",
                    "default": "titleCreatorYear",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of items to return (1-100).",
                    "default": 25,
                },
                "start": {
                    "type": "integer",
                    "description": "Pagination offset.",
                    "default": 0,
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "zotero_get_item",
        "description": (
            "Get full metadata, Better BibTeX citation key, abstract, relations, and attachment summary "
            "for a single Zotero item (accepts either a Zotero 8-char itemKey or a Better BibTeX citation key)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "key_or_citekey": {
                    "type": "string",
                    "description": "Zotero itemKey (e.g. 'AB12CD34') or Better BibTeX citation key (e.g. 'santos2017').",
                }
            },
            "required": ["key_or_citekey"],
            "additionalProperties": False,
        },
    },
    {
        "name": "zotero_get_fulltext",
        "description": (
            "Read Zotero-indexed full text of an item's attached PDF with chunked pagination "
            "(offset and max_chars). Use for deep reading and evidence-grounded citations."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "key_or_citekey": {
                    "type": "string",
                    "description": "Zotero itemKey (parent or attachment) or Better BibTeX citation key.",
                },
                "attachment_key": {
                    "type": "string",
                    "description": "Optional specific PDF attachment key if the item has multiple attachments.",
                },
                "offset": {
                    "type": "integer",
                    "description": "Character offset for pagination.",
                    "default": 0,
                },
                "max_chars": {
                    "type": "integer",
                    "description": "Maximum characters to return per call (default 30000, max 100000).",
                    "default": 30000,
                },
            },
            "required": ["key_or_citekey"],
            "additionalProperties": False,
        },
    },
    {
        "name": "zotero_get_notes",
        "description": (
            "Read all Zotero notes (converted to Markdown), PDF highlights/annotations (with page numbers "
            "and user comments), and attachments for an item."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "key_or_citekey": {
                    "type": "string",
                    "description": "Zotero itemKey or Better BibTeX citation key.",
                }
            },
            "required": ["key_or_citekey"],
            "additionalProperties": False,
        },
    },
    {
        "name": "zotero_get_selected",
        "description": (
            "Return the items currently selected in the Zotero Desktop UI (requires Better BibTeX)."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "zotero_export_bibtex",
        "description": (
            "Export one or more Zotero items (or an entire collection and its subcollections) as BibTeX "
            "via Better BibTeX with automatic fallback to Zotero 7 Local API."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "keys_or_citekeys": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of Zotero itemKeys or Better BibTeX citation keys.",
                },
                "collection_key": {
                    "type": "string",
                    "description": "Export all top-level items in this Zotero collection (key, exact name, or 'Parent/Child' path).",
                },
                "include_subcollections": {
                    "type": "boolean",
                    "description": "When exporting a collection, include all descendant subcollections (default: true).",
                    "default": True,
                },
                "use_default_collection": {
                    "type": "boolean",
                    "description": "If true and no keys or collection_key are passed, export the configured default collection (+ subcollections).",
                    "default": True,
                },
                "translator": {
                    "type": "string",
                    "description": "Better BibTeX translator name (e.g. 'better-bibtex' or 'better-biblatex').",
                    "default": "better-bibtex",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "bib_list_entries",
        "description": (
            "List or search bibliographic entries currently stored in PIC_report/Bibliography.bib."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Optional substring filter across citekey, title, author, year, DOI.",
                    "default": "",
                },
                "bib_path": {
                    "type": "string",
                    "description": f"Optional path to .bib file (default: {DEFAULT_BIB_PATH}).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "bib_audit_latex",
        "description": (
            "Audit all LaTeX citations in PIC_report/ against PIC_report/Bibliography.bib, "
            "identifying missing keys, empty \\cite{} placeholders, duplicate BibTeX keys, and unused entries."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "report_dir": {
                    "type": "string",
                    "description": f"Path to LaTeX report directory (default: {DEFAULT_REPORT_DIR}).",
                },
                "bib_path": {
                    "type": "string",
                    "description": f"Path to .bib file (default: {DEFAULT_BIB_PATH}).",
                },
            },
            "additionalProperties": False,
        },
    },
    {
        "name": "bib_sync_from_zotero",
        "description": (
            "Preview (dry_run=true, default) or append BibTeX entries exported from Zotero/Better BibTeX "
            "into PIC_report/Bibliography.bib, automatically skipping duplicates by citekey or DOI. "
            "If neither keys_or_citekeys nor collection_key is provided, syncs the configured default collection and its subcollections."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "keys_or_citekeys": {
                    "type": "array",
                    "items": {"type": "string"},
                    "description": "List of Zotero itemKeys or Better BibTeX citation keys to sync.",
                },
                "collection_key": {
                    "type": "string",
                    "description": "Optional Zotero collection key, exact name, or 'Parent/Child' path to sync items from.",
                },
                "include_subcollections": {
                    "type": "boolean",
                    "description": "When syncing a collection, recursively include all descendant subcollections (default: true).",
                    "default": True,
                },
                "use_default_collection": {
                    "type": "boolean",
                    "description": "If true (default) and neither keys nor collection_key are given, sync ZOTERO_DEFAULT_COLLECTION (+ subcollections).",
                    "default": True,
                },
                "translator": {
                    "type": "string",
                    "default": "better-bibtex",
                },
                "bib_path": {
                    "type": "string",
                    "description": f"Target .bib file (default: {DEFAULT_BIB_PATH}).",
                },
                "dry_run": {
                    "type": "boolean",
                    "description": "If true (default), only previews additions without editing the file.",
                    "default": True,
                },
            },
            "additionalProperties": False,
        },
    },
]


def _dispatch_tool(client: ZoteroClient, name: str, args: dict[str, Any]) -> Any:
    if name == "zotero_status":
        st = client.status()
        cfg = load_config()
        st["config"] = {
            "loaded_files": cfg.loaded_files,
            "report_dir": str(cfg.report_dir),
            "bib_path": str(cfg.bib_path),
            "research_dir": str(cfg.research_dir),
        }
        return st
    if name == "zotero_list_collections":
        return client.list_collections(
            top_only=bool(args.get("top_only", False)),
            root_collection=args.get("root_collection"),
            use_default_collection=bool(args.get("use_default_collection", True)),
        )
    if name == "zotero_search_items":
        return client.search_items(
            query=str(args.get("query", "")),
            collection_key=args.get("collection_key"),
            tag=args.get("tag"),
            item_type=args.get("item_type"),
            qmode=str(args.get("qmode", "titleCreatorYear")),
            limit=int(args.get("limit", 25)),
            start=int(args.get("start", 0)),
            include_subcollections=bool(args.get("include_subcollections", True)),
            use_default_collection=bool(args.get("use_default_collection", True)),
        )
    if name == "zotero_get_item":
        return client.get_item(str(args["key_or_citekey"]))
    if name == "zotero_get_fulltext":
        return client.get_item_fulltext(
            key_or_citekey=str(args["key_or_citekey"]),
            attachment_key=args.get("attachment_key"),
            offset=int(args.get("offset", 0)),
            max_chars=int(args.get("max_chars", 30000)),
        )
    if name == "zotero_get_notes":
        return client.get_item_children(str(args["key_or_citekey"]))
    if name == "zotero_get_selected":
        return {"selected": client.get_selected_items()}
    if name == "zotero_export_bibtex":
        return client.export_bibtex(
            keys_or_citekeys=args.get("keys_or_citekeys"),
            collection_key=args.get("collection_key"),
            translator=str(args.get("translator", "better-bibtex")),
            include_subcollections=bool(args.get("include_subcollections", True)),
            use_default_collection=bool(args.get("use_default_collection", True)),
        )
    if name == "bib_list_entries":
        return search_bib_entries(
            query=str(args.get("query", "")),
            bib_path=args.get("bib_path") or DEFAULT_BIB_PATH,
        )
    if name == "bib_audit_latex":
        return audit_latex_citations(
            report_dir=args.get("report_dir") or DEFAULT_REPORT_DIR,
            bib_path=args.get("bib_path") or DEFAULT_BIB_PATH,
        )
    if name == "bib_sync_from_zotero":
        return sync_items_to_bib(
            client=client,
            keys_or_citekeys=args.get("keys_or_citekeys"),
            collection_key=args.get("collection_key"),
            bib_path=args.get("bib_path") or DEFAULT_BIB_PATH,
            translator=str(args.get("translator", "better-bibtex")),
            dry_run=bool(args.get("dry_run", True)),
            include_subcollections=bool(args.get("include_subcollections", True)),
            use_default_collection=bool(args.get("use_default_collection", True)),
        )
    raise ValueError(f"Unknown tool: {name}")


def _write_message(msg: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_request(client: ZoteroClient, req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

    # Notifications have no id and must not receive a response
    if req_id is None:
        return None

    if method == "initialize":
        requested = str(params.get("protocolVersion", "2025-03-26"))
        version = requested if requested in SUPPORTED_PROTOCOLS else "2025-03-26"
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": version,
                "capabilities": {"tools": {"listChanged": False}},
                "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
            },
        }

    if method == "ping":
        return {"jsonrpc": "2.0", "id": req_id, "result": {}}

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS}}

    if method == "tools/call":
        tool_name = params.get("name", "")
        tool_args = params.get("arguments") or {}
        try:
            data = _dispatch_tool(client, tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [
                        {
                            "type": "text",
                            "text": json.dumps(data, indent=2, ensure_ascii=False),
                        }
                    ],
                    "isError": False,
                },
            }
        except (ZoteroError, KeyError, ValueError) as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                    "isError": True,
                },
            }
        except Exception as exc:
            sys.stderr.write(traceback.format_exc() + "\n")
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [{"type": "text", "text": f"Unexpected error: {exc}"}],
                    "isError": True,
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def main() -> None:
    # Ensure UTF-8 stdio on Windows
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    client = make_default_client()
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            req = json.loads(line)
        except json.JSONDecodeError as exc:
            _write_message(
                {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": f"Parse error: {exc}"},
                }
            )
            continue

        resp = handle_request(client, req)
        if resp is not None:
            _write_message(resp)


if __name__ == "__main__":
    main()
