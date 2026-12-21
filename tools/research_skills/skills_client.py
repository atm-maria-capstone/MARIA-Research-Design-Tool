"""Core engine for discovering, staging (quarantining), auditing, comparing, and validating skills from skills.sh.

Uses `npx skills` (vercel-labs/skills) and the public skills.sh search API with
a direct GitHub API/Raw fallback, requiring zero npm installs or Python third-party packages.
"""

from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import subprocess
import tempfile
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any


SKILLS_SH_SEARCH_URL = os.environ.get("SKILLS_SH_SEARCH_URL", "https://skills.sh/api/search")
DEFAULT_REPO_ROOT = Path(
    os.environ.get("MARIA_REPO_ROOT", Path(__file__).resolve().parents[2])
).resolve()
DEFAULT_STAGING_DIR = DEFAULT_REPO_ROOT / ".skills_staging"
DEFAULT_PLUGIN_SKILLS_DIR = (
    DEFAULT_REPO_ROOT / ".agents" / "plugins" / "maria-research" / "skills"
)

_ANSI_RE = re.compile(r"\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])")

_RISKY_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("pipe_to_shell", re.compile(r"(?i)\b(?:curl|wget)\b[^\n|]*\|\s*(?:sh|bash|zsh|pwsh|powershell)\b")),
    ("destructive_delete", re.compile(r"(?i)\brm\s+-rf\b|\bRemove-Item\b[^\n]*-Recurse[^\n]*-Force")),
    ("privilege_escalation", re.compile(r"(?i)\bsudo\b|\bchmod\s+\+x\b")),
    ("sensitive_paths", re.compile(r"(?i)(?:~/\.ssh|/etc/passwd|id_rsa|\.aws/credentials|config\.json)")),
    ("dynamic_eval", re.compile(r"(?i)\beval\s*\(|\bInvoke-Expression\b|\biex\b")),
]

_AGENT_ASSUMPTION_PATTERNS: list[tuple[str, re.Pattern[str]]] = [
    ("claude_code", re.compile(r"(?i)\bclaude(?:\s+code)?\b|\.claude/|CLAUDE\.md")),
    ("cursor", re.compile(r"(?i)\.cursor/|\.cursorrules")),
    ("codex", re.compile(r"(?i)\.codex/|AGENTS\.override")),
    ("windsurf", re.compile(r"(?i)\.windsurf/|\.windsurfrules")),
]


class SkillCuratorError(RuntimeError):
    """Raised when skills discovery, staging, auditing, or validation fails."""


def strip_ansi(text: str) -> str:
    return _ANSI_RE.sub("", text or "")


def _safe_slug(value: str) -> str:
    cleaned = re.sub(r"[^a-zA-Z0-9._-]+", "_", value.strip())
    return cleaned.strip("_") or "skill"


def _http_get_json(url: str, timeout: float = 15.0) -> Any:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "MariaResearchSkillsCurator/1.0",
            "Accept": "application/json",
        },
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return json.loads(resp.read().decode("utf-8", errors="replace"))
    except (urllib.error.HTTPError, urllib.error.URLError, json.JSONDecodeError) as exc:
        raise SkillCuratorError(f"HTTP request failed ({url}): {exc}") from exc


def _http_get_bytes(url: str, timeout: float = 15.0) -> bytes:
    req = urllib.request.Request(
        url,
        headers={"User-Agent": "MariaResearchSkillsCurator/1.0"},
        method="GET",
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return resp.read()
    except (urllib.error.HTTPError, urllib.error.URLError) as exc:
        raise SkillCuratorError(f"HTTP download failed ({url}): {exc}") from exc


def _npx_executable() -> str | None:
    return shutil.which("npx.cmd") or shutil.which("npx")


def parse_frontmatter(text: str) -> tuple[dict[str, str], str]:
    """Parse simple YAML frontmatter (supports scalar and folded/block >-, | strings)."""
    lines = text.splitlines()
    if not lines or lines[0].strip() != "---":
        return {}, text

    end_idx = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end_idx = i
            break
    if end_idx is None:
        return {}, text

    fm_lines = lines[1:end_idx]
    body = "\n".join(lines[end_idx + 1 :]).lstrip("\n")
    meta: dict[str, str] = {}

    i = 0
    while i < len(fm_lines):
        line = fm_lines[i]
        m = re.match(r"^([a-zA-Z0-9_-]+)\s*:\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key = m.group(1).strip()
        val = m.group(2).strip()
        if val in (">", ">-", "|", "|-"):
            block: list[str] = []
            i += 1
            while i < len(fm_lines) and (fm_lines[i].startswith("  ") or fm_lines[i].strip() == ""):
                block.append(fm_lines[i].strip())
                i += 1
            joiner = " " if val.startswith(">") else "\n"
            meta[key] = joiner.join(part for part in block if part).strip()
        else:
            meta[key] = val.strip("\"'")
            i += 1
    return meta, body


def _extract_headings(body: str) -> list[dict[str, Any]]:
    headings: list[dict[str, Any]] = []
    in_code = False
    for idx, line in enumerate(body.splitlines(), start=1):
        if line.strip().startswith("```"):
            in_code = not in_code
            continue
        if in_code:
            continue
        m = re.match(r"^(#{1,4})\s+(.+)$", line)
        if m:
            headings.append({"level": len(m.group(1)), "title": m.group(2).strip(), "line": idx})
    return headings


def _extract_relative_links(body: str) -> list[str]:
    links: list[str] = []
    for m in re.finditer(r"\[[^\]]*\]\(([^)]+)\)", body):
        target = m.group(1).strip().split("#", 1)[0].strip()
        if not target or re.match(r"^[a-zA-Z][a-zA-Z0-9+.-]*://", target) or target.startswith("mailto:"):
            continue
        links.append(target)
    return links


def audit_skill_dir(skill_dir: Path, include_content: bool = True, max_chars: int = 25000) -> dict[str, Any]:
    """Inspect and audit a skill directory (staged or local) for structure, portability, and security."""
    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        raise SkillCuratorError(f"No SKILL.md found in {skill_dir}")

    raw_text = skill_md.read_text(encoding="utf-8", errors="replace")
    meta, body = parse_frontmatter(raw_text)
    headings = _extract_headings(body)

    files: list[str] = []
    subdirs: dict[str, list[str]] = {"references": [], "scripts": [], "examples": [], "resources": [], "other": []}
    for p in sorted(skill_dir.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(skill_dir).as_posix()
        if rel == ".stage_meta.json":
            continue
        files.append(rel)
        top = rel.split("/", 1)[0] if "/" in rel else ""
        if top in subdirs:
            subdirs[top].append(rel)
        elif rel != "SKILL.md":
            subdirs["other"].append(rel)

    # Scan SKILL.md + text files in scripts/references for risky patterns & agent assumptions
    security_flags: list[dict[str, str]] = []
    portability_flags: list[dict[str, str]] = []
    external_urls: set[str] = set()

    for rel in files:
        fpath = skill_dir / rel
        if fpath.stat().st_size > 200_000:
            continue
        try:
            content = fpath.read_text(encoding="utf-8", errors="replace")
        except OSError:
            continue
        for url_m in re.findall(r"https?://[^\s\)\"'>]+", content):
            external_urls.add(url_m.rstrip(".,;"))
        for flag_name, pat in _RISKY_PATTERNS:
            for m in pat.finditer(content):
                security_flags.append(
                    {"file": rel, "rule": flag_name, "match": m.group(0)[:120]}
                )
        for agent_name, pat in _AGENT_ASSUMPTION_PATTERNS:
            if rel.lower().endswith("provenance.md"):
                continue
            if pat.search(content):
                portability_flags.append({"file": rel, "assumed_agent": agent_name})

    stage_meta = {}
    stage_meta_file = skill_dir / ".stage_meta.json"
    if stage_meta_file.is_file():
        try:
            stage_meta = json.loads(stage_meta_file.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError):
            stage_meta = {}

    result: dict[str, Any] = {
        "path": str(skill_dir),
        "stage_meta": stage_meta,
        "frontmatter": meta,
        "line_count": len(raw_text.splitlines()),
        "char_count": len(raw_text),
        "headings": headings,
        "files": files,
        "subdirectories": {k: v for k, v in subdirs.items() if v},
        "external_urls": sorted(external_urls)[:30],
        "security_flags": security_flags,
        "portability_flags": portability_flags,
        "risk_level": "review_required" if security_flags else "clean",
    }
    if include_content:
        result["skill_md_content"] = raw_text[: max(1000, min(max_chars, 80000))]
        result["truncated"] = len(raw_text) > len(result["skill_md_content"])
    return result


def validate_local_skill(skill_dir: Path) -> dict[str, Any]:
    """Validate a local Antigravity skill directory against SKILL.md standards."""
    errors: list[str] = []
    warnings: list[str] = []

    if not skill_dir.is_dir():
        return {"valid": False, "path": str(skill_dir), "errors": [f"Directory not found: {skill_dir}"], "warnings": []}

    skill_md = skill_dir / "SKILL.md"
    if not skill_md.is_file():
        return {"valid": False, "path": str(skill_dir), "errors": ["Missing required SKILL.md"], "warnings": []}

    raw_text = skill_md.read_text(encoding="utf-8", errors="replace")
    meta, body = parse_frontmatter(raw_text)

    name = meta.get("name", "").strip()
    desc = meta.get("description", "").strip()

    if not name:
        errors.append("Missing required frontmatter field: 'name'")
    elif not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", name):
        errors.append(f"Frontmatter 'name' must be lowercase kebab-case, got: '{name}'")
    elif name != skill_dir.name:
        warnings.append(f"Frontmatter name '{name}' differs from directory name '{skill_dir.name}'")

    if not desc:
        errors.append("Missing required frontmatter field: 'description'")
    elif len(desc) < 25:
        warnings.append("Frontmatter 'description' is very short; include clear 'what' and 'when to use' triggers.")

    # Validate relative markdown links
    broken_links: list[str] = []
    for link in _extract_relative_links(body):
        resolved = (skill_dir / link).resolve()
        if not resolved.exists():
            broken_links.append(link)
    if broken_links:
        errors.append(f"Broken relative links in SKILL.md: {broken_links}")

    lines = len(raw_text.splitlines())
    has_refs = (skill_dir / "references").is_dir() and any((skill_dir / "references").iterdir())
    if lines > 250 and not has_refs:
        warnings.append(
            f"SKILL.md is {lines} lines without a references/ folder. Consider Progressive Disclosure to keep SKILL.md concise."
        )

    audit = audit_skill_dir(skill_dir, include_content=False)
    if audit["security_flags"]:
        warnings.append(f"Security audit flagged {len(audit['security_flags'])} pattern(s) for review.")
    if audit["portability_flags"]:
        warnings.append(f"Portability check found references to other agents: {audit['portability_flags']}")

    return {
        "valid": len(errors) == 0,
        "path": str(skill_dir),
        "name": name,
        "line_count": lines,
        "has_references": has_refs,
        "has_provenance": (skill_dir / "references" / "PROVENANCE.md").is_file(),
        "errors": errors,
        "warnings": warnings,
    }


def _parse_source_spec(source: str, skill_name: str | None = None) -> tuple[str, str, str | None]:
    """Parse 'owner/repo', 'owner/repo@skill', or GitHub URL into (owner, repo, skill_name)."""
    token = source.strip()
    parsed_skill = skill_name.strip() if skill_name else None

    if "@" in token and not token.startswith("http"):
        base, at_skill = token.rsplit("@", 1)
        token = base.strip()
        if not parsed_skill and at_skill.strip():
            parsed_skill = at_skill.strip()

    token = re.sub(r"^https?://(?:www\.)?github\.com/", "", token).strip("/")
    token = re.sub(r"\.git$", "", token)
    parts = token.split("/")
    if len(parts) < 2 or not parts[0] or not parts[1]:
        raise SkillCuratorError(
            f"Invalid skill source '{source}'. Expected 'owner/repo', 'owner/repo@skill', or a GitHub URL."
        )
    return parts[0], parts[1], parsed_skill


class SkillsCurator:
    """Curates public skills from skills.sh into isolated quarantine for synthesis into local plugin skills."""

    def __init__(
        self,
        repo_root: Path | str | None = None,
        staging_dir: Path | str | None = None,
        local_skills_dir: Path | str | None = None,
    ) -> None:
        self.repo_root = Path(repo_root or DEFAULT_REPO_ROOT).resolve()
        self.staging_dir = Path(staging_dir or (self.repo_root / ".skills_staging")).resolve()
        self.local_skills_dir = Path(
            local_skills_dir
            or (self.repo_root / ".agents" / "plugins" / "maria-research" / "skills")
        ).resolve()

    # ------------------------------------------------------------------
    # 1. Discover (skills.sh API + npx skills find)
    # ------------------------------------------------------------------

    def find_skills(
        self, query: str, limit: int = 15, prefer_cli: bool = False
    ) -> dict[str, Any]:
        """Search skills.sh registry using structured HTTP API and/or `npx skills find`."""
        q = query.strip()
        if not q:
            raise SkillCuratorError("Provide a non-empty search query (e.g., 'archimate', 'drawio', 'latex').")
        safe_limit = max(1, min(limit, 50))

        errors: list[str] = []
        if not prefer_cli:
            try:
                return self._find_via_http(q, safe_limit)
            except SkillCuratorError as exc:
                errors.append(f"HTTP API: {exc}")

        try:
            return self._find_via_npx(q, safe_limit)
        except SkillCuratorError as exc:
            errors.append(f"npx CLI: {exc}")

        if prefer_cli:
            try:
                return self._find_via_http(q, safe_limit)
            except SkillCuratorError as exc:
                errors.append(f"HTTP API fallback: {exc}")

        raise SkillCuratorError("Could not search skills.sh. " + " | ".join(errors))

    def _find_via_http(self, query: str, limit: int) -> dict[str, Any]:
        url = f"{SKILLS_SH_SEARCH_URL}?{urllib.parse.urlencode({'q': query, 'limit': limit})}"
        data = _http_get_json(url, timeout=12.0)

        raw_items = (
            data.get("skills")
            if isinstance(data, dict) and isinstance(data.get("skills"), list)
            else data
            if isinstance(data, list)
            else []
        )
        normalized: list[dict[str, Any]] = []
        for item in raw_items[:limit]:
            if not isinstance(item, dict):
                continue
            source = str(item.get("source") or item.get("topSource") or item.get("repo") or "").strip()
            name = str(item.get("name") or item.get("skillId") or item.get("id") or "").strip()
            if "/" in name and not source:
                parts = name.split("/")
                if len(parts) >= 3:
                    source = f"{parts[0]}/{parts[1]}"
                    name = parts[-1]
            install_spec = f"{source}@{name}" if source and name else (source or name)
            normalized.append(
                {
                    "name": name,
                    "source": source,
                    "install_spec": install_spec,
                    "installs": item.get("installs"),
                    "description": str(item.get("description") or "").strip(),
                    "url": f"https://skills.sh/{source}/{name}" if source and name else "",
                }
            )
        return {
            "provider": "skills.sh API",
            "query": query,
            "count": len(normalized),
            "skills": normalized,
        }

    def _find_via_npx(self, query: str, limit: int) -> dict[str, Any]:
        npx = _npx_executable()
        if not npx:
            raise SkillCuratorError("npx not found on PATH.")

        env = {**os.environ, "CI": "1", "NO_COLOR": "1", "FORCE_COLOR": "0"}
        try:
            proc = subprocess.run(
                [npx, "--yes", "skills", "find", query],
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=45,
                env=env,
            )
        except (OSError, subprocess.SubprocessError) as exc:
            raise SkillCuratorError(f"Failed running 'npx skills find': {exc}") from exc

        combined = strip_ansi((proc.stdout or "") + "\n" + (proc.stderr or ""))
        if proc.returncode != 0 and not combined.strip():
            raise SkillCuratorError(f"'npx skills find' exited with code {proc.returncode}")

        # Parse owner/repo@skill entries printed by `npx skills find`
        found: list[dict[str, Any]] = []
        seen: set[str] = set()
        for m in re.finditer(r"([a-zA-Z0-9_.-]+/[a-zA-Z0-9_.-]+)@([a-zA-Z0-9_.-]+)", combined):
            source, name = m.group(1), m.group(2)
            spec = f"{source}@{name}"
            if spec in seen:
                continue
            seen.add(spec)
            found.append(
                {
                    "name": name,
                    "source": source,
                    "install_spec": spec,
                    "url": f"https://skills.sh/{source}/{name}",
                }
            )
            if len(found) >= limit:
                break

        return {
            "provider": "npx skills find",
            "query": query,
            "count": len(found),
            "skills": found,
            "raw_excerpt": combined.strip()[:2500] if not found else None,
        }

    # ------------------------------------------------------------------
    # 2. Stage into Quarantine (.skills_staging/)
    # ------------------------------------------------------------------

    def stage_skill(
        self,
        source: str,
        skill_name: str | None = None,
        method: str = "auto",
    ) -> dict[str, Any]:
        """Download a public skill into isolated quarantine (.skills_staging/) without touching .agents/."""
        owner, repo, target_skill = _parse_source_spec(source, skill_name)
        repo_slug = f"{owner}/{repo}"
        self.staging_dir.mkdir(parents=True, exist_ok=True)

        errors: list[str] = []
        if method in ("auto", "npx"):
            try:
                return self._stage_via_npx(owner, repo, target_skill)
            except SkillCuratorError as exc:
                errors.append(f"npx: {exc}")
                if method == "npx":
                    raise

        if method in ("auto", "github"):
            try:
                return self._stage_via_github(owner, repo, target_skill)
            except SkillCuratorError as exc:
                errors.append(f"github: {exc}")

        raise SkillCuratorError(
            f"Failed to stage '{repo_slug}' (skill={target_skill or 'any'}). " + " | ".join(errors)
        )

    def _stage_via_npx(self, owner: str, repo: str, target_skill: str | None) -> dict[str, Any]:
        npx = _npx_executable()
        if not npx:
            raise SkillCuratorError("npx not found on PATH.")

        repo_slug = f"{owner}/{repo}"
        with tempfile.TemporaryDirectory(prefix="maria_skill_stage_") as tmp:
            tmp_path = Path(tmp)
            cmd = [npx, "--yes", "skills", "add", repo_slug, "-y"]
            if target_skill:
                cmd.extend(["--skill", target_skill])

            env = {**os.environ, "CI": "1", "NO_COLOR": "1"}
            try:
                proc = subprocess.run(
                    cmd,
                    cwd=str(tmp_path),
                    capture_output=True,
                    text=True,
                    encoding="utf-8",
                    errors="replace",
                    timeout=60,
                    env=env,
                )
            except (OSError, subprocess.SubprocessError) as exc:
                raise SkillCuratorError(f"npx skills add failed: {exc}") from exc

            # Locate any SKILL.md written inside the isolated temp directory
            skill_mds = sorted(tmp_path.rglob("SKILL.md"))
            if not skill_mds:
                out = strip_ansi((proc.stdout or "") + "\n" + (proc.stderr or ""))[:600]
                raise SkillCuratorError(
                    f"npx skills add produced no SKILL.md (exit={proc.returncode}): {out}"
                )

            staged_results: list[dict[str, Any]] = []
            seen_dirs: set[str] = set()
            for smd in skill_mds:
                src_dir = smd.parent
                meta, _ = parse_frontmatter(smd.read_text(encoding="utf-8", errors="replace"))
                sname = meta.get("name") or src_dir.name
                if target_skill and sname.lower() != target_skill.lower() and src_dir.name.lower() != target_skill.lower():
                    continue
                if sname in seen_dirs:
                    continue
                seen_dirs.add(sname)

                staged_id = f"{_safe_slug(owner)}__{_safe_slug(repo)}__{_safe_slug(sname)}"
                dest = self.staging_dir / staged_id
                if dest.exists():
                    shutil.rmtree(dest)
                shutil.copytree(src_dir, dest)
                self._write_stage_meta(dest, repo_slug, sname, method="npx skills add")
                staged_results.append(
                    {
                        "staged_id": staged_id,
                        "skill_name": sname,
                        "source": repo_slug,
                        "path": str(dest),
                    }
                )

            if not staged_results:
                raise SkillCuratorError(
                    f"Skill '{target_skill}' not found among downloaded files from {repo_slug}."
                )
            return {
                "method": "npx skills add (isolated temp dir)",
                "staged_count": len(staged_results),
                "staged": staged_results,
            }

    def _stage_via_github(self, owner: str, repo: str, target_skill: str | None) -> dict[str, Any]:
        repo_slug = f"{owner}/{repo}"
        repo_info = _http_get_json(f"https://api.github.com/repos/{owner}/{repo}")
        default_branch = str(repo_info.get("default_branch") or "main")
        license_info = (repo_info.get("license") or {}).get("spdx_id") or "Unknown"

        tree_resp = _http_get_json(
            f"https://api.github.com/repos/{owner}/{repo}/git/trees/{default_branch}?recursive=1"
        )
        tree = tree_resp.get("tree") or []
        blobs = [entry["path"] for entry in tree if entry.get("type") == "blob" and entry.get("path")]

        skill_md_paths = [p for p in blobs if p == "SKILL.md" or p.endswith("/SKILL.md")]
        if not skill_md_paths:
            raise SkillCuratorError(f"No SKILL.md files found in GitHub repo {repo_slug}.")

        selected_dirs: list[tuple[str, str]] = []  # (dir_prefix, skill_label)
        for p in skill_md_paths:
            dir_prefix = p.rsplit("/", 1)[0] if "/" in p else ""
            folder_name = dir_prefix.rsplit("/", 1)[-1] if dir_prefix else repo
            if target_skill:
                if folder_name.lower() == target_skill.lower():
                    selected_dirs.append((dir_prefix, folder_name))
            else:
                selected_dirs.append((dir_prefix, folder_name))

        # If target_skill didn't match folder name, inspect SKILL.md frontmatter name
        if target_skill and not selected_dirs:
            for p in skill_md_paths:
                raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{default_branch}/{urllib.parse.quote(p)}"
                content = _http_get_bytes(raw_url).decode("utf-8", errors="replace")
                meta, _ = parse_frontmatter(content)
                if meta.get("name", "").lower() == target_skill.lower():
                    dir_prefix = p.rsplit("/", 1)[0] if "/" in p else ""
                    selected_dirs.append((dir_prefix, meta["name"]))
                    break

        if not selected_dirs:
            available = [p.rsplit("/", 2)[-2] if "/" in p else repo for p in skill_md_paths]
            raise SkillCuratorError(
                f"Skill '{target_skill}' not found in {repo_slug}. Available: {available}"
            )

        # Limit batch staging when no specific skill was requested to avoid downloading huge monorepos
        selected_dirs = selected_dirs[:10]
        staged_results: list[dict[str, Any]] = []

        for dir_prefix, label in selected_dirs:
            staged_id = f"{_safe_slug(owner)}__{_safe_slug(repo)}__{_safe_slug(label)}"
            dest = self.staging_dir / staged_id
            if dest.exists():
                shutil.rmtree(dest)
            dest.mkdir(parents=True, exist_ok=True)

            prefix_slash = f"{dir_prefix}/" if dir_prefix else ""
            matching_blobs = [
                b
                for b in blobs
                if (b.startswith(prefix_slash) if prefix_slash else True)
                and (not prefix_slash and "/" not in b or bool(prefix_slash))
            ]
            # Cap at 40 files per skill for safety
            for blob_path in matching_blobs[:40]:
                rel = blob_path[len(prefix_slash) :] if prefix_slash else blob_path
                raw_url = f"https://raw.githubusercontent.com/{owner}/{repo}/{default_branch}/{urllib.parse.quote(blob_path)}"
                file_bytes = _http_get_bytes(raw_url)
                out_file = dest / rel
                out_file.parent.mkdir(parents=True, exist_ok=True)
                out_file.write_bytes(file_bytes)

            self._write_stage_meta(
                dest,
                repo_slug,
                label,
                method="github-api-fallback",
                branch=default_branch,
                license_spdx=license_info,
            )
            staged_results.append(
                {
                    "staged_id": staged_id,
                    "skill_name": label,
                    "source": repo_slug,
                    "license": license_info,
                    "path": str(dest),
                }
            )

        return {
            "method": "github-api-fallback",
            "staged_count": len(staged_results),
            "staged": staged_results,
        }

    def _write_stage_meta(
        self,
        dest: Path,
        source: str,
        skill_name: str,
        method: str,
        branch: str | None = None,
        license_spdx: str | None = None,
    ) -> None:
        meta = {
            "source": source,
            "skill_name": skill_name,
            "method": method,
            "branch": branch,
            "license": license_spdx,
            "staged_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        }
        (dest / ".stage_meta.json").write_text(
            json.dumps(meta, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
        )

    # ------------------------------------------------------------------
    # 3. Inspect, List, Compare, Validate, Clean
    # ------------------------------------------------------------------

    def _resolve_staged_dir(self, staged_id_or_path: str) -> Path:
        candidate = Path(staged_id_or_path)
        if candidate.is_dir():
            resolved = candidate.resolve()
        else:
            resolved = (self.staging_dir / staged_id_or_path).resolve()
        if not resolved.is_dir():
            raise SkillCuratorError(
                f"Staged skill not found: '{staged_id_or_path}'. Run skills_list_staged to see available IDs."
            )
        return resolved

    def list_staged(self) -> dict[str, Any]:
        if not self.staging_dir.is_dir():
            return {"staging_dir": str(self.staging_dir), "count": 0, "staged": []}
        items: list[dict[str, Any]] = []
        for entry in sorted(self.staging_dir.iterdir()):
            if not entry.is_dir() or not (entry / "SKILL.md").is_file():
                continue
            meta = {}
            mf = entry / ".stage_meta.json"
            if mf.is_file():
                try:
                    meta = json.loads(mf.read_text(encoding="utf-8"))
                except (OSError, json.JSONDecodeError):
                    pass
            fm, _ = parse_frontmatter((entry / "SKILL.md").read_text(encoding="utf-8", errors="replace"))
            items.append(
                {
                    "staged_id": entry.name,
                    "name": fm.get("name", entry.name),
                    "description": fm.get("description", ""),
                    "source": meta.get("source", ""),
                    "license": meta.get("license"),
                    "staged_at": meta.get("staged_at"),
                    "path": str(entry),
                }
            )
        return {"staging_dir": str(self.staging_dir), "count": len(items), "staged": items}

    def inspect_staged(
        self, staged_id_or_path: str, include_content: bool = True, max_chars: int = 25000
    ) -> dict[str, Any]:
        sdir = self._resolve_staged_dir(staged_id_or_path)
        return audit_skill_dir(sdir, include_content=include_content, max_chars=max_chars)

    def list_local_skills(self) -> dict[str, Any]:
        skills: list[dict[str, Any]] = []
        roots = [self.local_skills_dir, self.repo_root / ".agents" / "skills"]
        seen: set[Path] = set()
        for root in roots:
            if not root.is_dir():
                continue
            for entry in sorted(root.iterdir()):
                if not entry.is_dir() or entry.resolve() in seen:
                    continue
                if not (entry / "SKILL.md").is_file():
                    continue
                seen.add(entry.resolve())
                val = validate_local_skill(entry)
                fm, _ = parse_frontmatter((entry / "SKILL.md").read_text(encoding="utf-8", errors="replace"))
                skills.append(
                    {
                        "name": fm.get("name", entry.name),
                        "dir_name": entry.name,
                        "description": fm.get("description", ""),
                        "line_count": val["line_count"],
                        "valid": val["valid"],
                        "has_references": val["has_references"],
                        "has_provenance": val["has_provenance"],
                        "path": str(entry),
                    }
                )
        return {"skills_dir": str(self.local_skills_dir), "count": len(skills), "skills": skills}

    def _resolve_local_skill_dir(self, skill_name_or_path: str) -> Path:
        p = Path(skill_name_or_path)
        if p.is_dir() and (p / "SKILL.md").is_file():
            return p.resolve()
        for root in (self.local_skills_dir, self.repo_root / ".agents" / "skills"):
            cand = root / skill_name_or_path
            if cand.is_dir():
                return cand.resolve()
        raise SkillCuratorError(
            f"Local skill '{skill_name_or_path}' not found in {self.local_skills_dir}."
        )

    def compare_with_local(self, staged_id_or_path: str, local_skill_name: str) -> dict[str, Any]:
        staged_audit = self.inspect_staged(staged_id_or_path, include_content=True, max_chars=20000)
        local_dir = self._resolve_local_skill_dir(local_skill_name)
        local_audit = audit_skill_dir(local_dir, include_content=True, max_chars=20000)

        staged_titles = {h["title"].lower(): h["title"] for h in staged_audit["headings"]}
        local_titles = {h["title"].lower(): h["title"] for h in local_audit["headings"]}

        return {
            "staged": {
                "path": staged_audit["path"],
                "frontmatter": staged_audit["frontmatter"],
                "line_count": staged_audit["line_count"],
                "subdirectories": staged_audit["subdirectories"],
                "security_flags": staged_audit["security_flags"],
                "portability_flags": staged_audit["portability_flags"],
                "headings": [h["title"] for h in staged_audit["headings"]],
            },
            "local": {
                "path": local_audit["path"],
                "frontmatter": local_audit["frontmatter"],
                "line_count": local_audit["line_count"],
                "subdirectories": local_audit["subdirectories"],
                "headings": [h["title"] for h in local_audit["headings"]],
            },
            "sections_only_in_staged": [
                v for k, v in staged_titles.items() if k not in local_titles
            ],
            "sections_only_in_local": [
                v for k, v in local_titles.items() if k not in staged_titles
            ],
            "staged_skill_md": staged_audit.get("skill_md_content", ""),
            "local_skill_md": local_audit.get("skill_md_content", ""),
        }

    def validate_skill(self, skill_name_or_path: str) -> dict[str, Any]:
        sdir = self._resolve_local_skill_dir(skill_name_or_path)
        return validate_local_skill(sdir)

    def _rmtree_safe(self, path: Path) -> None:
        import stat
        import time

        def _onexc(func: Any, fpath: str, exc: BaseException) -> None:
            try:
                os.chmod(fpath, stat.S_IWRITE | stat.S_IREAD)
            except OSError:
                pass
            time.sleep(0.15)
            func(fpath)

        for attempt in range(3):
            try:
                shutil.rmtree(path, onexc=_onexc)
                return
            except PermissionError:
                if attempt == 2:
                    raise
                time.sleep(0.3)

    def clean_staging(self, staged_id: str | None = None) -> dict[str, Any]:
        if not self.staging_dir.exists():
            return {"cleaned": [], "note": "Staging directory does not exist."}
        if staged_id:
            target = (self.staging_dir / staged_id).resolve()
            if self.staging_dir not in target.parents:
                raise SkillCuratorError(f"Refusing to delete path outside staging directory: {staged_id}")
            if not target.exists():
                return {"cleaned": [], "note": f"Staged item '{staged_id}' not found."}
            self._rmtree_safe(target)
            return {"cleaned": [staged_id]}

        removed = [p.name for p in self.staging_dir.iterdir()]
        self._rmtree_safe(self.staging_dir)
        return {"cleaned": removed, "staging_dir_removed": True}
