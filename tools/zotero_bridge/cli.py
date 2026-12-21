"""Command-line interface for the MARIA Research Zotero & BibTeX Bridge."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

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
from tools.zotero_bridge.zotero_api import ZoteroError


def _print_json(data: Any) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(data, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="zotero_bridge",
        description="CLI for Zotero 7 Local API, Better BibTeX, and PIC_report BibTeX sync.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("status", help="Check Zotero 7 Local API and Better BibTeX connectivity.")

    p_col = sub.add_parser("collections", help="List Zotero collections (with paths).")
    p_col.add_argument("--top-only", action="store_true", help="Only top-level/direct child collections.")
    p_col.add_argument("--root", dest="root_collection", help="Scope to a collection key, name, or 'Parent/Child' path.")
    p_col.add_argument("--all-library", action="store_true", help="Ignore DEFAULT_ZOTERO_COLLECTION and list entire library.")

    p_search = sub.add_parser("search", help="Search Zotero items (defaults to default collection + subcollections).")
    p_search.add_argument("query", nargs="?", default="", help="Search query string.")
    p_search.add_argument("--collection", dest="collection_key", help="Collection key, name, or 'Parent/Child' path (use '*' for entire library).")
    p_search.add_argument("--no-subcollections", action="store_true", help="Do not descend into subcollections.")
    p_search.add_argument("--all-library", action="store_true", help="Search entire Zotero library, ignoring DEFAULT_ZOTERO_COLLECTION.")
    p_search.add_argument("--tag", help="Filter by tag.")
    p_search.add_argument("--type", dest="item_type", help="Filter by Zotero itemType.")
    p_search.add_argument(
        "--qmode",
        choices=["titleCreatorYear", "everything"],
        default="titleCreatorYear",
        help="Search scope.",
    )
    p_search.add_argument("--limit", type=int, default=25)
    p_search.add_argument("--start", type=int, default=0)

    p_item = sub.add_parser("item", help="Get item metadata by Zotero key or BBT citekey.")
    p_item.add_argument("key_or_citekey")

    p_ft = sub.add_parser("fulltext", help="Read Zotero-indexed PDF full text.")
    p_ft.add_argument("key_or_citekey")
    p_ft.add_argument("--attachment", dest="attachment_key")
    p_ft.add_argument("--offset", type=int, default=0)
    p_ft.add_argument("--max-chars", type=int, default=30000)

    p_notes = sub.add_parser("notes", help="Read Zotero notes and PDF annotations.")
    p_notes.add_argument("key_or_citekey")

    sub.add_parser("selected", help="List items currently selected in Zotero Desktop (BBT).")

    p_bib = sub.add_parser("bibtex", help="Export BibTeX from Zotero / Better BibTeX.")
    p_bib.add_argument("keys", nargs="*", help="Zotero itemKeys or BBT citation keys.")
    p_bib.add_argument("--collection", dest="collection_key", help="Export collection (key, name, or path).")
    p_bib.add_argument("--no-subcollections", action="store_true", help="Do not include subcollections when exporting a collection.")
    p_bib.add_argument("--translator", default="better-bibtex")
    p_bib.add_argument("--raw", action="store_true", help="Print raw BibTeX instead of JSON.")

    p_blist = sub.add_parser("bib-list", help="Search/list entries in PIC_report/Bibliography.bib.")
    p_blist.add_argument("query", nargs="?", default="")
    p_blist.add_argument("--bib", default=str(DEFAULT_BIB_PATH))

    p_audit = sub.add_parser("bib-audit", help="Audit LaTeX citations vs Bibliography.bib.")
    p_audit.add_argument("--report-dir", default=str(DEFAULT_REPORT_DIR))
    p_audit.add_argument("--bib", default=str(DEFAULT_BIB_PATH))

    p_sync = sub.add_parser("bib-sync", help="Sync Zotero items or default collection (+ subcollections) into Bibliography.bib.")
    p_sync.add_argument("keys", nargs="*", help="Zotero itemKeys or BBT citation keys (omit to sync collection).")
    p_sync.add_argument("--collection", dest="collection_key", help="Collection key, name, or path (defaults to DEFAULT_ZOTERO_COLLECTION).")
    p_sync.add_argument("--no-subcollections", action="store_true", help="Do not include subcollections when syncing a collection.")
    p_sync.add_argument("--translator", default="better-bibtex")
    p_sync.add_argument("--bib", default=str(DEFAULT_BIB_PATH))
    p_sync.add_argument(
        "--apply",
        action="store_true",
        help="Write new entries to Bibliography.bib (default is dry-run preview).",
    )

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    client = make_default_client()

    try:
        if args.command == "status":
            st = client.status()
            cfg = load_config()
            st["config"] = {
                "loaded_files": cfg.loaded_files,
                "report_dir": str(cfg.report_dir),
                "bib_path": str(cfg.bib_path),
                "research_dir": str(cfg.research_dir),
            }
            _print_json(st)
        elif args.command == "collections":
            _print_json(
                client.list_collections(
                    top_only=args.top_only,
                    root_collection=args.root_collection,
                    use_default_collection=not args.all_library,
                )
            )
        elif args.command == "search":
            _print_json(
                client.search_items(
                    query=args.query,
                    collection_key=args.collection_key,
                    tag=args.tag,
                    item_type=args.item_type,
                    qmode=args.qmode,
                    limit=args.limit,
                    start=args.start,
                    include_subcollections=not args.no_subcollections,
                    use_default_collection=not args.all_library,
                )
            )
        elif args.command == "item":
            _print_json(client.get_item(args.key_or_citekey))
        elif args.command == "fulltext":
            _print_json(
                client.get_item_fulltext(
                    key_or_citekey=args.key_or_citekey,
                    attachment_key=args.attachment_key,
                    offset=args.offset,
                    max_chars=args.max_chars,
                )
            )
        elif args.command == "notes":
            _print_json(client.get_item_children(args.key_or_citekey))
        elif args.command == "selected":
            _print_json({"selected": client.get_selected_items()})
        elif args.command == "bibtex":
            res = client.export_bibtex(
                keys_or_citekeys=args.keys,
                collection_key=args.collection_key,
                translator=args.translator,
                include_subcollections=not args.no_subcollections,
                use_default_collection=True,
            )
            if args.raw:
                print(res["bibtex"], end="")
            else:
                _print_json(res)
        elif args.command == "bib-list":
            _print_json(search_bib_entries(query=args.query, bib_path=args.bib))
        elif args.command == "bib-audit":
            _print_json(audit_latex_citations(report_dir=args.report_dir, bib_path=args.bib))
        elif args.command == "bib-sync":
            _print_json(
                sync_items_to_bib(
                    client=client,
                    keys_or_citekeys=args.keys,
                    collection_key=args.collection_key,
                    bib_path=args.bib,
                    translator=args.translator,
                    dry_run=not args.apply,
                    include_subcollections=not args.no_subcollections,
                    use_default_collection=True,
                )
            )
        return 0
    except ZoteroError as exc:
        print(json.dumps({"error": str(exc)}, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
