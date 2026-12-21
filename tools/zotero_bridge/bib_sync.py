"""BibTeX parsing, LaTeX citation auditing, and safe Zotero -> Bibliography.bib sync."""

from __future__ import annotations

import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from .config import load_config
from .zotero_api import ZoteroClient, ZoteroConfig

_CFG = load_config()
DEFAULT_REPO_ROOT = _CFG.repo_root
DEFAULT_REPORT_DIR = _CFG.report_dir
DEFAULT_BIB_PATH = _CFG.bib_path
# Default Zotero collection key, name, or "Parent/Child" path.
# Loaded from research.config.default.json -> research.config.local.json -> ZOTERO_DEFAULT_COLLECTION env var.
DEFAULT_ZOTERO_COLLECTION = _CFG.default_collection


def make_default_client() -> ZoteroClient:
    """Create a ZoteroClient honoring default/local JSON configs and environment variables."""
    cfg_data = load_config()
    col = cfg_data.default_collection or DEFAULT_ZOTERO_COLLECTION
    return ZoteroClient(
        ZoteroConfig(
            api_base=cfg_data.api_base,
            bbt_rpc=cfg_data.bbt_rpc,
            library_type=cfg_data.library_type,
            library_id=cfg_data.library_id,
            default_collection=col,
            timeout=cfg_data.timeout,
        )
    )


# Matches common BibLaTeX / Natbib / LaTeX citation commands
_CITE_CMD_RE = re.compile(
    r"\\(?:[a-zA-Z]*cite[a-zA-Z]*|Cite[a-zA-Z]*)\s*(?:\[[^\]]*\]\s*){0,2}\{([^}]*)\}"
)


@dataclass
class BibEntry:
    citekey: str
    entry_type: str
    raw: str
    title: str = ""
    author: str = ""
    year: str = ""
    doi: str = ""
    url: str = ""

    def to_dict(self) -> dict[str, str]:
        return {
            "citekey": self.citekey,
            "entry_type": self.entry_type,
            "title": self.title,
            "author": self.author,
            "year": self.year,
            "doi": self.doi,
            "url": self.url,
        }


def _extract_field(raw_entry: str, field_name: str) -> str:
    pattern = re.compile(
        rf"(?i)\b{re.escape(field_name)}\s*=\s*(?:\{{((?:[^{{}}]|\{{[^{{}}]*\}})*)\}}|\"([^\"]*)\"|(\d{{4}}))"
    )
    m = pattern.search(raw_entry)
    if not m:
        return ""
    val = m.group(1) or m.group(2) or m.group(3) or ""
    val = re.sub(r"\s+", " ", val).strip()
    return val.strip("{}")


def parse_bibtex_string(text: str) -> tuple[list[BibEntry], list[str]]:
    """Parse BibTeX entries from raw text, returning (entries, duplicate_keys)."""
    entries: list[BibEntry] = []
    seen: set[str] = set()
    duplicates: list[str] = []

    n = len(text)
    i = 0
    while i < n:
        at_idx = text.find("@", i)
        if at_idx == -1:
            break
        header_match = re.match(r"@([a-zA-Z]+)\s*([{(])", text[at_idx:])
        if not header_match:
            i = at_idx + 1
            continue

        entry_type = header_match.group(1).lower()
        open_ch = header_match.group(2)
        close_ch = "}" if open_ch == "{" else ")"
        start_brace = at_idx + header_match.end() - 1

        depth = 0
        j = start_brace
        while j < n:
            ch = text[j]
            if ch == open_ch:
                depth += 1
            elif ch == close_ch:
                depth -= 1
                if depth == 0:
                    j += 1
                    break
            j += 1

        raw = text[at_idx:j].strip()
        i = j

        if entry_type in ("comment", "preamble", "string"):
            continue

        key_match = re.match(r"@[a-zA-Z]+\s*[{(]\s*([^,\s]+)\s*,", raw)
        if not key_match:
            continue
        citekey = key_match.group(1).strip()
        if citekey in seen:
            duplicates.append(citekey)
        seen.add(citekey)

        year = _extract_field(raw, "year")
        if not year:
            date_val = _extract_field(raw, "date")
            ym = re.search(r"\b(1[89]\d{2}|20\d{2})\b", date_val)
            year = ym.group(1) if ym else date_val

        entries.append(
            BibEntry(
                citekey=citekey,
                entry_type=entry_type,
                raw=raw,
                title=_extract_field(raw, "title"),
                author=_extract_field(raw, "author"),
                year=year,
                doi=_extract_field(raw, "doi").lower(),
                url=_extract_field(raw, "url"),
            )
        )
    return entries, duplicates


def parse_bib_file(bib_path: Path | str = DEFAULT_BIB_PATH) -> tuple[list[BibEntry], list[str]]:
    path = Path(bib_path)
    if not path.exists():
        return [], []
    return parse_bibtex_string(path.read_text(encoding="utf-8", errors="replace"))


def search_bib_entries(
    query: str = "", bib_path: Path | str = DEFAULT_BIB_PATH
) -> dict[str, Any]:
    entries, duplicates = parse_bib_file(bib_path)
    q = query.strip().lower()
    if q:
        filtered = [
            e.to_dict()
            for e in entries
            if q in e.citekey.lower()
            or q in e.title.lower()
            or q in e.author.lower()
            or q in e.year.lower()
            or q in e.doi.lower()
        ]
    else:
        filtered = [e.to_dict() for e in entries]
    return {
        "bib_path": str(Path(bib_path)),
        "total_entries": len(entries),
        "matched": len(filtered),
        "duplicate_keys": duplicates,
        "entries": filtered,
    }


def _strip_tex_comment(line: str) -> str:
    """Remove unescaped LaTeX % comments from a line."""
    for idx, ch in enumerate(line):
        if ch == "%" and (idx == 0 or line[idx - 1] != "\\"):
            return line[:idx]
    return line


def audit_latex_citations(
    report_dir: Path | str = DEFAULT_REPORT_DIR,
    bib_path: Path | str = DEFAULT_BIB_PATH,
) -> dict[str, Any]:
    """Audit all LaTeX \\cite* calls under report_dir against Bibliography.bib."""
    report_root = Path(report_dir)
    bib_file = Path(bib_path)

    entries, duplicates = parse_bib_file(bib_file)
    bib_keys = {e.citekey for e in entries}

    cited_map: dict[str, list[str]] = {}
    empty_citations: list[dict[str, Any]] = []

    tex_files = sorted(report_root.rglob("*.tex")) if report_root.exists() else []
    for tex in tex_files:
        rel = str(tex.relative_to(report_root)).replace("\\", "/")
        lines = tex.read_text(encoding="utf-8", errors="replace").splitlines()
        # Also handle multi-line citations by joining after stripping comments per line,
        # while tracking approximate line numbers via line scan + joined scan.
        cleaned_lines = [_strip_tex_comment(ln) for ln in lines]
        full_text = "\n".join(cleaned_lines)

        for match in _CITE_CMD_RE.finditer(full_text):
            line_no = full_text.count("\n", 0, match.start()) + 1
            raw_keys = match.group(1).strip()
            if not raw_keys:
                empty_citations.append(
                    {"file": rel, "line": line_no, "snippet": match.group(0)}
                )
                continue
            for key in (k.strip() for k in raw_keys.split(",") if k.strip()):
                cited_map.setdefault(key, []).append(f"{rel}:{line_no}")

    cited_keys = set(cited_map.keys())
    missing_in_bib = sorted(cited_keys - bib_keys)
    unused_in_tex = sorted(bib_keys - cited_keys)

    return {
        "report_dir": str(report_root),
        "bib_path": str(bib_file),
        "tex_files_scanned": len(tex_files),
        "total_bib_entries": len(entries),
        "total_unique_cited_keys": len(cited_keys),
        "duplicate_bib_keys": duplicates,
        "missing_in_bib": [
            {"key": k, "locations": cited_map[k]} for k in missing_in_bib
        ],
        "empty_citations": empty_citations,
        "unused_in_tex": unused_in_tex,
    }


def sync_items_to_bib(
    client: ZoteroClient,
    keys_or_citekeys: list[str] | None = None,
    collection_key: str | None = None,
    bib_path: Path | str = DEFAULT_BIB_PATH,
    translator: str = "better-bibtex",
    dry_run: bool = True,
    include_subcollections: bool = True,
    use_default_collection: bool = True,
) -> dict[str, Any]:
    """Export BibTeX from Zotero/BBT and safely append non-duplicate entries to Bibliography.bib.

    If neither keys_or_citekeys nor collection_key is supplied and use_default_collection is True,
    falls back to DEFAULT_ZOTERO_COLLECTION (or client.config.default_collection) including subcollections.
    """
    target = Path(bib_path)
    existing_entries, _ = parse_bib_file(target)
    existing_keys = {e.citekey for e in existing_entries}
    existing_dois = {e.doi for e in existing_entries if e.doi}

    effective_collection = collection_key
    if not keys_or_citekeys and not effective_collection and use_default_collection:
        effective_collection = client.config.default_collection or DEFAULT_ZOTERO_COLLECTION or None

    exported = client.export_bibtex(
        keys_or_citekeys=keys_or_citekeys,
        collection_key=effective_collection,
        translator=translator,
        include_subcollections=include_subcollections,
        use_default_collection=use_default_collection,
    )
    new_entries, _ = parse_bibtex_string(exported.get("bibtex", ""))

    to_add: list[BibEntry] = []
    skipped: list[dict[str, str]] = []

    for entry in new_entries:
        if entry.citekey in existing_keys:
            skipped.append({"citekey": entry.citekey, "reason": "citekey already in Bibliography.bib"})
            continue
        if entry.doi and entry.doi in existing_dois:
            skipped.append(
                {"citekey": entry.citekey, "reason": f"DOI {entry.doi} already in Bibliography.bib"}
            )
            continue
        to_add.append(entry)
        existing_keys.add(entry.citekey)
        if entry.doi:
            existing_dois.add(entry.doi)

    applied = False
    if not dry_run and to_add:
        current_text = target.read_text(encoding="utf-8") if target.exists() else ""
        separator = "\n\n" if current_text.strip() else ""
        addition = "\n\n".join(e.raw for e in to_add) + "\n"
        target.write_text(current_text.rstrip() + separator + addition, encoding="utf-8")
        applied = True

    return {
        "bib_path": str(target),
        "export_source": exported.get("source"),
        "collection_scope": exported.get("collection_scope"),
        "dry_run": dry_run,
        "applied": applied,
        "to_add_count": len(to_add),
        "to_add": [e.to_dict() for e in to_add],
        "skipped": skipped,
        "preview_bibtex": "\n\n".join(e.raw for e in to_add),
    }
