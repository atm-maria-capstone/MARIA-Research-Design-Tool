"""Command-line interface for tools/research_skills (skills.sh curation & synthesis)."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

if __package__ in (None, ""):
    sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from tools.research_skills.skills_client import SkillCuratorError, SkillsCurator


def _print_json(data: Any) -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print(json.dumps(data, indent=2, ensure_ascii=False))


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="research_skills",
        description="Discover, quarantine, audit, compare, and validate skills from skills.sh.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_find = sub.add_parser("find", help="Search skills.sh for public agent skills.")
    p_find.add_argument("query", help="Search keyword(s).")
    p_find.add_argument("--limit", type=int, default=15)
    p_find.add_argument("--prefer-cli", action="store_true", help="Prefer `npx skills find` over HTTP API.")

    p_stage = sub.add_parser("stage", help="Download a public skill into .skills_staging/ quarantine.")
    p_stage.add_argument("source", help="GitHub repo or spec ('owner/repo' or 'owner/repo@skill').")
    p_stage.add_argument("--skill", dest="skill_name", help="Specific skill name in the repository.")
    p_stage.add_argument("--method", choices=["auto", "npx", "github"], default="auto")

    sub.add_parser("staged", help="List quarantined skills in .skills_staging/.")

    p_insp = sub.add_parser("inspect", help="Audit and inspect a quarantined skill.")
    p_insp.add_argument("staged_id", help="Staged ID or directory path.")
    p_insp.add_argument("--no-content", action="store_true", help="Omit raw SKILL.md content.")

    sub.add_parser("local", help="List active skills in this repository's plugin.")

    p_cmp = sub.add_parser("compare", help="Compare a staged public skill with a local skill.")
    p_cmp.add_argument("staged_id", help="Staged ID in .skills_staging/.")
    p_cmp.add_argument("local_skill", help="Local skill name (e.g., drawio-skill).")

    p_val = sub.add_parser("validate", help="Validate a local skill against Antigravity rules.")
    p_val.add_argument("skill", help="Local skill name or path.")

    p_clean = sub.add_parser("clean", help="Clean one staged skill or all of .skills_staging/.")
    p_clean.add_argument("staged_id", nargs="?", default=None)

    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    curator = SkillsCurator()

    try:
        if args.command == "find":
            _print_json(curator.find_skills(args.query, limit=args.limit, prefer_cli=args.prefer_cli))
        elif args.command == "stage":
            _print_json(curator.stage_skill(args.source, skill_name=args.skill_name, method=args.method))
        elif args.command == "staged":
            _print_json(curator.list_staged())
        elif args.command == "inspect":
            _print_json(curator.inspect_staged(args.staged_id, include_content=not args.no_content))
        elif args.command == "local":
            _print_json(curator.list_local_skills())
        elif args.command == "compare":
            _print_json(curator.compare_with_local(args.staged_id, args.local_skill))
        elif args.command == "validate":
            _print_json(curator.validate_skill(args.skill))
        elif args.command == "clean":
            _print_json(curator.clean_staging(args.staged_id))
        return 0
    except SkillCuratorError as exc:
        print(json.dumps({"error": str(exc)}, indent=2, ensure_ascii=False), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
