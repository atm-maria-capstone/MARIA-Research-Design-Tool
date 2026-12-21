"""Zero-dependency MCP stdio server (`maria-research-skills`) for skills.sh curation & synthesis."""

from __future__ import annotations

import json
import sys
import traceback
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.research_skills.skills_client import SkillCuratorError, SkillsCurator

SERVER_NAME = "maria-research-skills"
SERVER_VERSION = "1.0.0"
SUPPORTED_PROTOCOLS = {"2024-11-05", "2025-03-26", "2025-06-18"}

TOOLS: list[dict[str, Any]] = [
    {
        "name": "skills_find",
        "description": (
            "Search the public skills.sh catalog (via skills.sh API and/or `npx skills find`) "
            "for reusable agent skills by topic/keyword."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Search keyword(s), e.g. 'archimate', 'drawio', 'latex', 'research', 'data-modeling'.",
                },
                "limit": {
                    "type": "integer",
                    "description": "Maximum number of results to return (1-50).",
                    "default": 15,
                },
                "prefer_cli": {
                    "type": "boolean",
                    "description": "If true, prefer invoking `npx skills find` before HTTP API.",
                    "default": False,
                },
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    {
        "name": "skills_stage",
        "description": (
            "Download a public skill from skills.sh / GitHub into isolated quarantine (.skills_staging/, gitignored) "
            "using `npx skills add` in a temp sandbox with GitHub API fallback. Never touches active .agents/ skills."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "source": {
                    "type": "string",
                    "description": "GitHub repo or spec, e.g. 'vercel-labs/agent-skills' or 'owner/repo@skill-name'.",
                },
                "skill_name": {
                    "type": "string",
                    "description": "Optional specific skill name inside the repository.",
                },
                "method": {
                    "type": "string",
                    "enum": ["auto", "npx", "github"],
                    "description": "Staging backend: 'auto' (tries npx skills add then GitHub API), 'npx', or 'github'.",
                    "default": "auto",
                },
            },
            "required": ["source"],
            "additionalProperties": False,
        },
    },
    {
        "name": "skills_list_staged",
        "description": "List all public skills currently quarantined in .skills_staging/.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "skills_inspect",
        "description": (
            "Inspect and security-audit a quarantined skill in .skills_staging/: extracts frontmatter, "
            "section outline, references/scripts, external URLs, risky shell patterns, and other-agent assumptions."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "staged_id_or_path": {
                    "type": "string",
                    "description": "staged_id from skills_list_staged or path to staged skill folder.",
                },
                "include_content": {
                    "type": "boolean",
                    "description": "Include SKILL.md full text for concept extraction.",
                    "default": True,
                },
                "max_chars": {
                    "type": "integer",
                    "default": 25000,
                },
            },
            "required": ["staged_id_or_path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "skills_list_local",
        "description": (
            "List all active skills currently installed in this repository's plugin "
            "(.agents/plugins/maria-research/skills/) with validation and provenance status."
        ),
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
    {
        "name": "skills_compare",
        "description": (
            "Compare a quarantined public skill against an existing local plugin skill to identify "
            "reusable sections, checklists, patterns, and structural gaps."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "staged_id_or_path": {
                    "type": "string",
                    "description": "staged_id from skills_list_staged.",
                },
                "local_skill_name": {
                    "type": "string",
                    "description": "Name of an existing local skill (e.g. 'drawio-skill', 'archimate', 'research').",
                },
            },
            "required": ["staged_id_or_path", "local_skill_name"],
            "additionalProperties": False,
        },
    },
    {
        "name": "skills_validate",
        "description": (
            "Validate a local skill directory against Antigravity SKILL.md rules (frontmatter, kebab-case name, "
            "relative links, progressive disclosure, security, and PROVENANCE.md)."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "skill_name_or_path": {
                    "type": "string",
                    "description": "Local skill directory name (e.g. 'drawio-skill') or absolute path.",
                }
            },
            "required": ["skill_name_or_path"],
            "additionalProperties": False,
        },
    },
    {
        "name": "skills_clean_staging",
        "description": "Remove one staged skill or clear the entire .skills_staging/ quarantine folder.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "staged_id": {
                    "type": "string",
                    "description": "Optional specific staged_id to remove; omit to clear all staged skills.",
                }
            },
            "additionalProperties": False,
        },
    },
]


def _dispatch_tool(curator: SkillsCurator, name: str, args: dict[str, Any]) -> Any:
    if name == "skills_find":
        return curator.find_skills(
            query=str(args["query"]),
            limit=int(args.get("limit", 15)),
            prefer_cli=bool(args.get("prefer_cli", False)),
        )
    if name == "skills_stage":
        return curator.stage_skill(
            source=str(args["source"]),
            skill_name=args.get("skill_name"),
            method=str(args.get("method", "auto")),
        )
    if name == "skills_list_staged":
        return curator.list_staged()
    if name == "skills_inspect":
        return curator.inspect_staged(
            staged_id_or_path=str(args["staged_id_or_path"]),
            include_content=bool(args.get("include_content", True)),
            max_chars=int(args.get("max_chars", 25000)),
        )
    if name == "skills_list_local":
        return curator.list_local_skills()
    if name == "skills_compare":
        return curator.compare_with_local(
            staged_id_or_path=str(args["staged_id_or_path"]),
            local_skill_name=str(args["local_skill_name"]),
        )
    if name == "skills_validate":
        return curator.validate_skill(str(args["skill_name_or_path"]))
    if name == "skills_clean_staging":
        return curator.clean_staging(staged_id=args.get("staged_id"))
    raise ValueError(f"Unknown tool: {name}")


def _write_message(msg: dict[str, Any]) -> None:
    sys.stdout.write(json.dumps(msg, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def handle_request(curator: SkillsCurator, req: dict[str, Any]) -> dict[str, Any] | None:
    method = req.get("method")
    req_id = req.get("id")
    params = req.get("params") or {}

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
            data = _dispatch_tool(curator, tool_name, tool_args)
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "content": [
                        {"type": "text", "text": json.dumps(data, indent=2, ensure_ascii=False)}
                    ],
                    "isError": False,
                },
            }
        except (SkillCuratorError, KeyError, ValueError) as exc:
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
    if hasattr(sys.stdin, "reconfigure"):
        sys.stdin.reconfigure(encoding="utf-8")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    curator = SkillsCurator()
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
        resp = handle_request(curator, req)
        if resp is not None:
            _write_message(resp)


if __name__ == "__main__":
    main()
