"""Safe Overleaf Git repository manager for nested repositories inside Reports/.

Clones, pulls, checks status, and pushes Overleaf LaTeX projects into Reports/<name>/
as independent nested Git repositories (ignored by the outer repo's .gitignore).
Credentials are read from gitignored research.config.local.json (or OVERLEAF_GIT_TOKEN)
and passed ephemerally via GIT_ASKPASS — never persisted in .git/config or printed.
"""

from __future__ import annotations

import argparse
import json
import os
import re
import stat
import subprocess
import sys
import tempfile
import urllib.parse
from contextlib import contextmanager
from pathlib import Path
from typing import Iterator

REPO_ROOT = Path(__file__).resolve().parents[1]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.zotero_bridge.config import LOCAL_CONFIG_FILENAME, load_config


def _sanitize_overleaf_url(raw_url: str) -> str:
    """Normalize Overleaf Git URL to clean https://git.overleaf.com/<id> without embedded credentials."""
    url = raw_url.strip()
    if not url:
        return ""
    parsed = urllib.parse.urlparse(url)
    host = parsed.hostname or ""
    port = f":{parsed.port}" if parsed.port else ""
    scheme = parsed.scheme or "https"
    if host:
        return urllib.parse.urlunparse((scheme, f"{host}{port}", parsed.path, "", "", ""))
    return url


def _default_folder_from_url(url: str) -> str:
    path = urllib.parse.urlparse(url).path.strip("/")
    tail = path.rsplit("/", 1)[-1] if path else "overleaf_report"
    tail = re.sub(r"\.git$", "", tail)
    safe = re.sub(r"[^a-zA-Z0-9._-]+", "_", tail).strip("_")
    return safe or "overleaf_report"


_PLACEHOLDER_URL_MARKERS = ("YOUR_PROJECT_LINK", "YOUR_PROJECT_ID")
_PLACEHOLDER_TOKEN_MARKERS = ("YOUR_PROJECT_AUTHENTICATION_TOKEN", "YOUR_OVERLEAF_GIT_TOKEN")


def _clean_token(raw_token: str) -> str:
    token = raw_token.strip()
    if any(marker in token for marker in _PLACEHOLDER_TOKEN_MARKERS):
        return ""
    return token


@contextmanager
def _ephemeral_askpass(token: str) -> Iterator[dict[str, str]]:
    """Create a short-lived GIT_ASKPASS script so tokens are never written to .git/config."""
    env = dict(os.environ)
    if not token:
        yield env
        return

    is_windows = os.name == "nt"
    suffix = ".cmd" if is_windows else ".sh"
    with tempfile.TemporaryDirectory(prefix="overleaf_askpass_") as td:
        script_path = Path(td) / f"askpass{suffix}"
        if is_windows:
            # Git invokes askpass with prompt as %1; return 'git' for Username, token for Password
            script_path.write_text(
                "@echo off\r\n"
                "setlocal enabledelayedexpansion\r\n"
                "echo %~1 | findstr /I \"username\" >nul\r\n"
                "if %errorlevel%==0 (\r\n"
                "  echo git\r\n"
                ") else (\r\n"
                "  echo !OVERLEAF_ASKPASS_TOKEN!\r\n"
                ")\r\n",
                encoding="utf-8",
            )
        else:
            script_path.write_text(
                "#!/bin/sh\n"
                "case \"$1\" in\n"
                "  *[Uu]sername*) echo \"git\" ;;\n"
                "  *) printf '%s\\n' \"$OVERLEAF_ASKPASS_TOKEN\" ;;\n"
                "esac\n",
                encoding="utf-8",
            )
            os.chmod(script_path, stat.S_IRWXU)

        env["GIT_ASKPASS"] = str(script_path)
        env["GIT_TERMINAL_PROMPT"] = "0"
        env["GCM_INTERACTIVE"] = "never"
        env["OVERLEAF_ASKPASS_TOKEN"] = token
        yield env


def _run_git(args: list[str], cwd: Path, token: str = "") -> subprocess.CompletedProcess[str]:
    with _ephemeral_askpass(token) as env:
        cmd = ["git"]
        if token:
            # Clear system/global credential helpers (e.g., Windows Git Credential Manager)
            # so Git uses our ephemeral GIT_ASKPASS token instead of opening a login dialog.
            cmd.extend(["-c", "credential.helper="])
        cmd.extend(args)
        return subprocess.run(
            cmd,
            cwd=str(cwd),
            env=env,
            text=True,
            encoding="utf-8",
            errors="replace",
        )


def _resolve_target_dir(name: str | None) -> Path:
    cfg = load_config()
    if name:
        safe_name = name.strip().strip("/\\")
        if ".." in Path(safe_name).parts:
            raise SystemExit("Error: Report folder name cannot contain '..'")
        return (cfg.reports_root / safe_name).resolve()
    if cfg.overleaf_local_folder:
        return (cfg.reports_root / cfg.overleaf_local_folder).resolve()
    return cfg.report_dir.resolve()


def _update_local_active_report(target_dir: Path) -> None:
    cfg = load_config()
    local_file = cfg.repo_root / LOCAL_CONFIG_FILENAME
    data: dict = {}
    if local_file.is_file():
        try:
            data = json.loads(local_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            data = {}
    try:
        rel = target_dir.relative_to(cfg.repo_root).as_posix()
    except ValueError:
        rel = target_dir.as_posix()

    # Auto-detect existing .bib file inside the cloned repo if present
    bib_candidates = sorted(target_dir.glob("*.bib"))
    bib_rel = (
        f"{rel}/{bib_candidates[0].name}" if bib_candidates else f"{rel}/Bibliography.bib"
    )

    paths = data.setdefault("paths", {})
    paths["reports_root"] = "Reports"
    paths["report_dir"] = rel
    paths["bib_path"] = bib_rel

    overleaf = data.setdefault("overleaf", {})
    if target_dir.parent == cfg.reports_root:
        overleaf["local_folder"] = target_dir.name

    local_file.write_text(
        json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print(f"[updated] {LOCAL_CONFIG_FILENAME} -> report_dir={rel}, bib_path={bib_rel}")


def cmd_clone(args: argparse.Namespace) -> int:
    cfg = load_config()
    raw_url = (args.url or cfg.overleaf_project_url).strip()
    if not raw_url or any(marker in raw_url for marker in _PLACEHOLDER_URL_MARKERS):
        print(
            "Error: Configure overleaf.project_repo_url in research.config.local.json or pass --url.",
            file=sys.stderr,
        )
        return 1

    clean_url = _sanitize_overleaf_url(raw_url)
    token = _clean_token(args.token or cfg.overleaf_git_token)

    folder_name = args.name or cfg.overleaf_local_folder or _default_folder_from_url(clean_url)
    target_dir = (cfg.reports_root / folder_name).resolve()
    if cfg.reports_root not in target_dir.parents:
        print("Error: Target folder must stay inside Reports/.", file=sys.stderr)
        return 1
    if target_dir.exists() and any(target_dir.iterdir()):
        print(f"Error: Destination already exists and is not empty: {target_dir}", file=sys.stderr)
        return 1

    cfg.reports_root.mkdir(parents=True, exist_ok=True)
    print(f"[cloning] {clean_url} -> {target_dir}")
    proc = _run_git(["clone", clean_url, str(target_dir)], cwd=cfg.repo_root, token=token)
    if proc.returncode != 0:
        return proc.returncode

    if not args.no_set_active:
        _update_local_active_report(target_dir)
    print("[done] Nested Overleaf repository ready (ignored by outer Git repo).")
    return 0


def cmd_pull(args: argparse.Namespace) -> int:
    cfg = load_config()
    target_dir = _resolve_target_dir(args.name)
    if not (target_dir / ".git").exists():
        print(f"Error: Not a Git repository: {target_dir}", file=sys.stderr)
        return 1
    token = _clean_token(args.token or cfg.overleaf_git_token)
    print(f"[pulling] {target_dir}")
    proc = _run_git(["pull", "--rebase"], cwd=target_dir, token=token)
    return proc.returncode


def cmd_push(args: argparse.Namespace) -> int:
    cfg = load_config()
    target_dir = _resolve_target_dir(args.name)
    if not (target_dir / ".git").exists():
        print(f"Error: Not a Git repository: {target_dir}", file=sys.stderr)
        return 1
    token = _clean_token(args.token or cfg.overleaf_git_token)

    if args.message:
        _run_git(["add", "-A"], cwd=target_dir)
        commit_proc = _run_git(["commit", "-m", args.message], cwd=target_dir)
        if commit_proc.returncode != 0:
            print("[note] Commit skipped or failed (possibly nothing new to commit); continuing to push.")
    print(f"[pushing] {target_dir}")
    proc = _run_git(["push"], cwd=target_dir, token=token)
    return proc.returncode


def cmd_status(args: argparse.Namespace) -> int:
    cfg = load_config()
    print(f"Reports root : {cfg.reports_root}")
    print(f"Active report: {cfg.report_dir}")
    print(f"Active .bib  : {cfg.bib_path}")
    print("-" * 60)

    if args.name:
        dirs = [_resolve_target_dir(args.name)]
    elif cfg.reports_root.is_dir():
        dirs = [p for p in sorted(cfg.reports_root.iterdir()) if p.is_dir()]
    else:
        dirs = []

    if not dirs:
        print("No report folders found inside Reports/. Run `python tools/overleaf_sync.py clone --name <folder>`.")
        return 0

    for d in dirs:
        is_git = (d / ".git").exists()
        marker = " [ACTIVE]" if d.resolve() == cfg.report_dir.resolve() else ""
        print(f"\nFolder: {d.name}{marker} ({'Overleaf/Git repo' if is_git else 'plain folder'})")
        if is_git:
            _run_git(["status", "-sb"], cwd=d)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="overleaf_sync",
        description="Manage nested Overleaf Git repositories inside Reports/.",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    p_clone = sub.add_parser("clone", help="Clone an Overleaf project into Reports/<name>/.")
    p_clone.add_argument("--name", help="Subfolder name inside Reports/ (e.g. PIC_report).")
    p_clone.add_argument("--url", help="Overleaf Git URL (defaults to research.config.local.json).")
    p_clone.add_argument("--token", help="Overleaf Git token (defaults to research.config.local.json).")
    p_clone.add_argument(
        "--no-set-active",
        action="store_true",
        help="Do not update paths.report_dir / bib_path in research.config.local.json.",
    )
    p_clone.set_defaults(func=cmd_clone)

    p_pull = sub.add_parser("pull", help="Pull latest Overleaf edits (git pull --rebase).")
    p_pull.add_argument("--name", help="Subfolder name inside Reports/ (defaults to active report).")
    p_pull.add_argument("--token", help="Override Overleaf Git token.")
    p_pull.set_defaults(func=cmd_pull)

    p_push = sub.add_parser("push", help="Commit (if -m given) and push local edits to Overleaf.")
    p_push.add_argument("--name", help="Subfolder name inside Reports/ (defaults to active report).")
    p_push.add_argument("-m", "--message", help="Commit message (stages all changes before push).")
    p_push.add_argument("--token", help="Override Overleaf Git token.")
    p_push.set_defaults(func=cmd_push)

    p_status = sub.add_parser("status", help="Show active report config and git status of nested repos.")
    p_status.add_argument("--name", help="Check a specific subfolder inside Reports/.")
    p_status.set_defaults(func=cmd_status)

    args = parser.parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    raise SystemExit(main())
