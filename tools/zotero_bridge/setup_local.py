"""One-command local onboarding helper for team members cloning this repository.

Generates two gitignored local files tailored to the current machine:
1. <repo_root>/research.config.local.json
2. <repo_root>/.agents/plugins/maria-research/mcp_config.json
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Configure local Zotero & Antigravity MCP paths for this machine (gitignored)."
    )
    parser.add_argument(
        "--collection",
        default="",
        help="Default Zotero collection key, exact name, or 'Parent/Child' path.",
    )
    parser.add_argument(
        "--report-dir",
        default="Reports/my-report",
        help="Relative or absolute path to your active nested report folder (default: Reports/my-report).",
    )
    parser.add_argument(
        "--bib",
        default="",
        help="Relative or absolute path to your .bib file (default: <report-dir>/Bibliography.bib).",
    )
    parser.add_argument(
        "--python",
        dest="python_cmd",
        default="python",
        help="Python executable for MCP config (default: python).",
    )
    parser.add_argument(
        "--force",
        action="store_true",
        help="Overwrite existing research.config.local.json if present.",
    )
    args = parser.parse_args(argv)

    repo_root = Path(__file__).resolve().parents[2]
    repo_posix = repo_root.as_posix()
    zotero_mcp_script = (repo_root / "tools" / "zotero_bridge" / "mcp_server.py").as_posix()
    skills_mcp_script = (repo_root / "tools" / "research_skills" / "mcp_server.py").as_posix()

    bib_path = args.bib or f"{args.report_dir.rstrip('/\\')}/Bibliography.bib"

    # 1. Generate or preserve research.config.local.json
    local_cfg_path = repo_root / "research.config.local.json"
    if local_cfg_path.exists() and not args.force:
        print(f"[kept] {local_cfg_path} already exists (use --force to overwrite).")
    else:
        local_cfg = {
            "paths": {
                "reports_root": "Reports",
                "report_dir": args.report_dir,
                "bib_path": bib_path,
            },
            "zotero": {
                "default_collection": args.collection,
                "include_subcollections": True,
            },
            "overleaf": {
                "project_repo_url": "https://git.overleaf.com/YOUR_PROJECT_ID",
                "git_auth_token": "YOUR_OVERLEAF_GIT_TOKEN",
                "local_folder": Path(args.report_dir).name,
            },
        }
        local_cfg_path.write_text(
            json.dumps(local_cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )
        print(f"[wrote] {local_cfg_path}")

    # 2. Generate .agents/plugins/maria-research/mcp_config.json with this machine's paths
    mcp_cfg_path = repo_root / ".agents" / "plugins" / "maria-research" / "mcp_config.json"
    mcp_cfg = {
        "mcpServers": {
            "maria-research-zotero": {
                "command": args.python_cmd,
                "args": ["-u", zotero_mcp_script],
                "env": {
                    "PYTHONUTF8": "1",
                    "MARIA_REPO_ROOT": repo_posix,
                },
            },
            "maria-research-skills": {
                "command": args.python_cmd,
                "args": ["-u", skills_mcp_script],
                "env": {
                    "PYTHONUTF8": "1",
                    "MARIA_REPO_ROOT": repo_posix,
                },
            },
        }
    }
    mcp_cfg_path.parent.mkdir(parents=True, exist_ok=True)
    mcp_cfg_path.write_text(
        json.dumps(mcp_cfg, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"[wrote] {mcp_cfg_path}")
    print("\nNext steps:")
    print("  1. Enable Zotero 7 Local API: Settings -> Advanced -> 'Allow other applications on this computer to communicate with Zotero'")
    print("  2. Verify with: python -m tools.zotero_bridge.cli status")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
