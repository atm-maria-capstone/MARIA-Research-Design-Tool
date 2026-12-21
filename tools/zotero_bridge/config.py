"""Layered configuration loader for the ATM / MARIA Research Zotero Bridge.

Resolution precedence (highest to lowest):
1. Environment variables (ZOTERO_*, MARIA_*)
2. Personal local overrides: <repo_root>/research.config.local.json (gitignored)
3. Shared team defaults:     <repo_root>/research.config.default.json (tracked in Git)
4. Built-in fallback defaults
"""

from __future__ import annotations

import json
import os
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


DEFAULT_CONFIG_FILENAME = "research.config.default.json"
LOCAL_CONFIG_FILENAME = "research.config.local.json"


def _deep_merge(base: dict[str, Any], override: dict[str, Any]) -> dict[str, Any]:
    merged = dict(base)
    for k, v in override.items():
        if isinstance(v, dict) and isinstance(merged.get(k), dict):
            merged[k] = _deep_merge(merged[k], v)
        else:
            merged[k] = v
    return merged


def _resolve_path(repo_root: Path, raw: str) -> Path:
    p = Path(raw)
    return p if p.is_absolute() else (repo_root / p)


def _parse_bool(val: Any, default: bool) -> bool:
    if isinstance(val, bool):
        return val
    if val is None or val == "":
        return default
    return str(val).strip().lower() in ("1", "true", "yes", "on")


@dataclass
class BridgeConfig:
    repo_root: Path
    project_name: str = "MARIA"
    project_domain: str = "Air Traffic Management (ATM)"
    project_organization: str = "MARIA Organization (NAV Portugal / IST)"
    report_dir: Path = field(default_factory=lambda: Path("Report"))
    bib_path: Path = field(default_factory=lambda: Path("Report/Bibliography.bib"))
    research_dir: Path = field(default_factory=lambda: Path("Research"))
    architecture_dir: Path = field(default_factory=lambda: Path("Architecture"))
    api_base: str = "http://localhost:23119/api"
    bbt_rpc: str = "http://localhost:23119/better-bibtex/json-rpc"
    library_type: str = "users"
    library_id: str = "0"
    default_collection: str = ""
    include_subcollections: bool = True
    timeout: float = 12.0
    loaded_files: list[str] = field(default_factory=list)


def load_config(repo_root: Path | str | None = None) -> BridgeConfig:
    """Load merged default + local + environment configuration."""
    root = Path(
        repo_root
        or os.environ.get("MARIA_REPO_ROOT")
        or Path(__file__).resolve().parents[2]
    ).resolve()

    data: dict[str, Any] = {
        "project": {
            "name": "MARIA",
            "domain": "Air Traffic Management (ATM)",
            "organization": "MARIA Organization (NAV Portugal / IST)",
        },
        "paths": {
            "report_dir": "Report",
            "bib_path": "Report/Bibliography.bib",
            "research_dir": "Research",
            "architecture_dir": "Architecture",
        },
        "zotero": {
            "api_base": "http://localhost:23119/api",
            "bbt_rpc": "http://localhost:23119/better-bibtex/json-rpc",
            "library_type": "users",
            "library_id": "0",
            "default_collection": "",
            "include_subcollections": True,
            "timeout": 12,
        },
    }

    loaded_files: list[str] = []
    for filename in (DEFAULT_CONFIG_FILENAME, LOCAL_CONFIG_FILENAME):
        cfg_file = root / filename
        if cfg_file.is_file():
            try:
                raw = json.loads(cfg_file.read_text(encoding="utf-8"))
                if isinstance(raw, dict):
                    data = _deep_merge(data, raw)
                    loaded_files.append(filename)
            except (OSError, json.JSONDecodeError):
                pass

    proj = data.get("project") or {}
    paths = data.get("paths") or {}
    zot = data.get("zotero") or {}

    report_dir_raw = os.environ.get("MARIA_REPORT_DIR") or str(paths.get("report_dir", "Report"))
    bib_path_raw = os.environ.get("MARIA_BIB_PATH") or str(
        paths.get("bib_path", f"{report_dir_raw}/Bibliography.bib")
    )
    research_dir_raw = os.environ.get("MARIA_RESEARCH_DIR") or str(
        paths.get("research_dir", "Research")
    )
    arch_dir_raw = os.environ.get("MARIA_ARCHITECTURE_DIR") or str(
        paths.get("architecture_dir", "Architecture")
    )

    api_base = (os.environ.get("ZOTERO_API_BASE") or str(zot.get("api_base", "http://localhost:23119/api"))).rstrip("/")
    bbt_rpc = os.environ.get("ZOTERO_BBT_RPC") or str(
        zot.get("bbt_rpc", "http://localhost:23119/better-bibtex/json-rpc")
    )
    library_type = os.environ.get("ZOTERO_LIBRARY_TYPE") or str(zot.get("library_type", "users"))
    library_id = os.environ.get("ZOTERO_LIBRARY_ID") or str(zot.get("library_id", "0"))
    env_col = os.environ.get("ZOTERO_DEFAULT_COLLECTION", "").strip()
    default_collection = env_col if env_col else str(zot.get("default_collection", "")).strip()
    include_subcollections = _parse_bool(
        os.environ.get("ZOTERO_INCLUDE_SUBCOLLECTIONS"),
        bool(zot.get("include_subcollections", True)),
    )
    timeout = float(os.environ.get("ZOTERO_TIMEOUT") or zot.get("timeout", 12))

    return BridgeConfig(
        repo_root=root,
        project_name=str(proj.get("name", "MARIA")),
        project_domain=str(proj.get("domain", "Air Traffic Management (ATM)")),
        project_organization=str(proj.get("organization", "")),
        report_dir=_resolve_path(root, report_dir_raw),
        bib_path=_resolve_path(root, bib_path_raw),
        research_dir=_resolve_path(root, research_dir_raw),
        architecture_dir=_resolve_path(root, arch_dir_raw),
        api_base=api_base,
        bbt_rpc=bbt_rpc,
        library_type=library_type,
        library_id=library_id,
        default_collection=default_collection,
        include_subcollections=include_subcollections,
        timeout=timeout,
        loaded_files=loaded_files,
    )
