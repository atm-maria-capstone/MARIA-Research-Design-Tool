"""Zotero 7 Local API + Better BibTeX JSON-RPC client (pure Python stdlib)."""

from __future__ import annotations

import html
import json
import os
import re
import urllib.error
import urllib.parse
import urllib.request
from dataclasses import dataclass
from html.parser import HTMLParser
from typing import Any


class ZoteroError(RuntimeError):
    """Raised when Zotero Local API or Better BibTeX cannot be reached or returns an error."""


@dataclass
class ZoteroConfig:
    api_base: str = os.environ.get("ZOTERO_API_BASE", "http://localhost:23119/api").rstrip("/")
    bbt_rpc: str = os.environ.get(
        "ZOTERO_BBT_RPC", "http://localhost:23119/better-bibtex/json-rpc"
    )
    library_type: str = os.environ.get("ZOTERO_LIBRARY_TYPE", "users")
    library_id: str = os.environ.get("ZOTERO_LIBRARY_ID", "0")
    default_collection: str = os.environ.get("ZOTERO_DEFAULT_COLLECTION", "").strip()
    timeout: float = float(os.environ.get("ZOTERO_TIMEOUT", "12"))


class _HTMLToMarkdown(HTMLParser):
    """Lightweight HTML-to-Markdown converter for Zotero notes."""

    def __init__(self) -> None:
        super().__init__()
        self._parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        if t in ("p", "div", "section"):
            self._parts.append("\n")
        elif t == "br":
            self._parts.append("\n")
        elif t in ("h1", "h2", "h3", "h4"):
            level = int(t[1])
            self._parts.append("\n" + "#" * level + " ")
        elif t == "li":
            self._parts.append("\n- ")
        elif t in ("strong", "b"):
            self._parts.append("**")
        elif t in ("em", "i"):
            self._parts.append("*")
        elif t == "blockquote":
            self._parts.append("\n> ")

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in ("strong", "b"):
            self._parts.append("**")
        elif t in ("em", "i"):
            self._parts.append("*")
        elif t in ("p", "div", "h1", "h2", "h3", "h4", "ul", "ol", "blockquote"):
            self._parts.append("\n")

    def handle_data(self, data: str) -> None:
        self._parts.append(data)

    def get_markdown(self) -> str:
        raw = html.unescape("".join(self._parts))
        return re.sub(r"\n{3,}", "\n\n", raw).strip()


def html_to_markdown(value: str) -> str:
    if not value:
        return ""
    parser = _HTMLToMarkdown()
    parser.feed(value)
    return parser.get_markdown()


def _format_creators(creators: list[dict[str, Any]] | None) -> list[str]:
    if not creators:
        return []
    out: list[str] = []
    for c in creators:
        if c.get("name"):
            out.append(str(c["name"]))
        else:
            last = c.get("lastName", "").strip()
            first = c.get("firstName", "").strip()
            if last and first:
                out.append(f"{last}, {first}")
            elif last or first:
                out.append(last or first)
    return out


def _extract_year(date_str: str | None) -> str:
    if not date_str:
        return ""
    m = re.search(r"\b(1[89]\d{2}|20\d{2})\b", str(date_str))
    return m.group(1) if m else str(date_str).strip()


def _looks_like_zotero_key(value: str) -> bool:
    return bool(re.fullmatch(r"[A-Z0-9]{8}", value.strip()))


class ZoteroClient:
    """Client for Zotero 7 Local API with optional Better BibTeX JSON-RPC integration."""

    def __init__(self, config: ZoteroConfig | None = None) -> None:
        self.config = config or ZoteroConfig()

    @property
    def _prefix(self) -> str:
        return f"{self.config.api_base}/{self.config.library_type}/{self.config.library_id}"

    def _http_get(
        self,
        path: str,
        params: dict[str, Any] | None = None,
        expect_json: bool = True,
        timeout: float | None = None,
    ) -> tuple[Any, dict[str, str]]:
        url = f"{self._prefix}{path}"
        if params:
            clean = {k: v for k, v in params.items() if v is not None and v != ""}
            if clean:
                url = f"{url}?{urllib.parse.urlencode(clean, doseq=True)}"

        # Note: Do NOT send Mozilla User-Agent or Origin headers (Zotero local API blocks browser-like headers).
        req = urllib.request.Request(
            url,
            headers={
                "User-Agent": "MariaResearchBridge/1.0",
                "Accept": "application/json" if expect_json else "*/*",
                "Zotero-API-Version": "3",
            },
            method="GET",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.config.timeout) as resp:
                raw = resp.read().decode("utf-8", errors="replace")
                headers = {k.lower(): v for k, v in resp.headers.items()}
                if expect_json:
                    return (json.loads(raw) if raw.strip() else None), headers
                return raw, headers
        except urllib.error.HTTPError as exc:
            body = exc.read().decode("utf-8", errors="replace")[:300]
            if exc.code == 403:
                raise ZoteroError(
                    "Zotero Local API returned 403 Forbidden. Enable it in Zotero: "
                    "Settings -> Advanced -> 'Allow other applications on this computer "
                    "to communicate with Zotero'."
                ) from exc
            if exc.code == 404:
                raise ZoteroError(f"Zotero resource not found (404): {path}") from exc
            raise ZoteroError(f"Zotero Local API HTTP {exc.code} on {path}: {body}") from exc
        except urllib.error.URLError as exc:
            raise ZoteroError(
                f"Cannot connect to Zotero Local API at {self.config.api_base}. "
                "Make sure Zotero Desktop (v7+) is running and Local API is enabled "
                "(Settings -> Advanced -> 'Allow other applications on this computer "
                f"to communicate with Zotero'). Details: {exc.reason}"
            ) from exc

    def _bbt_call(self, method: str, params: list[Any], timeout: float | None = None) -> Any:
        payload = json.dumps(
            {"jsonrpc": "2.0", "id": 1, "method": method, "params": params}
        ).encode("utf-8")
        req = urllib.request.Request(
            self.config.bbt_rpc,
            data=payload,
            headers={
                "Content-Type": "application/json",
                "Accept": "application/json",
                "User-Agent": "MariaResearchBridge/1.0",
            },
            method="POST",
        )
        try:
            with urllib.request.urlopen(req, timeout=timeout or self.config.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8", errors="replace"))
        except (urllib.error.HTTPError, urllib.error.URLError) as exc:
            raise ZoteroError(f"Better BibTeX JSON-RPC unavailable ({method}): {exc}") from exc

        if isinstance(data, dict) and "error" in data and data["error"]:
            raise ZoteroError(f"Better BibTeX RPC error ({method}): {data['error']}")
        return data.get("result") if isinstance(data, dict) else data

    # ------------------------------------------------------------------
    # Diagnostics
    # ------------------------------------------------------------------

    def status(self) -> dict[str, Any]:
        """Check connectivity to Zotero 7 Local API and Better BibTeX JSON-RPC."""
        report: dict[str, Any] = {
            "api_base": self.config.api_base,
            "bbt_rpc": self.config.bbt_rpc,
            "default_collection": {"configured": self.config.default_collection or None},
            "zotero_local_api": {"connected": False},
            "better_bibtex": {"connected": False},
        }
        try:
            items, headers = self._http_get("/items/top", {"limit": 1}, timeout=3.0)
            cols, col_headers = self._http_get("/collections", {"limit": 100}, timeout=3.0)
            report["zotero_local_api"] = {
                "connected": True,
                "total_top_items": int(headers.get("total-results", len(items or []))),
                "total_collections": int(col_headers.get("total-results", len(cols or []))),
                "api_version": headers.get("zotero-api-version", "3"),
            }
            if self.config.default_collection:
                try:
                    resolved = self.resolve_collection(self.config.default_collection)
                    sub_keys = self.get_subcollection_keys(resolved["key"], include_root=True)
                    report["default_collection"] = {
                        "configured": self.config.default_collection,
                        "resolved_key": resolved["key"],
                        "resolved_name": resolved["name"],
                        "resolved_path": resolved["path"],
                        "subcollections_count": len(sub_keys) - 1,
                    }
                except ZoteroError as exc:
                    report["default_collection"] = {
                        "configured": self.config.default_collection,
                        "resolved": False,
                        "error": str(exc),
                    }
        except ZoteroError as exc:
            report["zotero_local_api"] = {"connected": False, "error": str(exc)}

        try:
            res = self._bbt_call("item.citationkey", [[]], timeout=3.0)
            report["better_bibtex"] = {"connected": True, "sample_response_type": type(res).__name__}
        except ZoteroError as exc:
            report["better_bibtex"] = {
                "connected": False,
                "note": "Optional plugin. Standard Zotero Local API BibTeX export will be used as fallback.",
                "details": str(exc),
            }
        return report

    # ------------------------------------------------------------------
    # Better BibTeX helpers
    # ------------------------------------------------------------------

    def get_citation_keys(self, item_keys: list[str]) -> dict[str, str]:
        """Map Zotero itemKeys to Better BibTeX citation keys (empty dict if BBT unavailable)."""
        if not item_keys:
            return {}
        try:
            res = self._bbt_call("item.citationkey", [item_keys])
            if isinstance(res, dict):
                # BBT may return keys prefixed with libraryID like "1:ABCD1234" or plain "ABCD1234"
                cleaned: dict[str, str] = {}
                for k, v in res.items():
                    if not v:
                        continue
                    bare = k.split(":", 1)[-1]
                    cleaned[bare] = str(v)
                return cleaned
        except ZoteroError:
            return {}
        return {}

    def resolve_citekey_to_item_key(self, key_or_citekey: str) -> str:
        """Accept either a Zotero 8-char itemKey or a Better BibTeX citekey and return itemKey."""
        token = key_or_citekey.strip()
        if _looks_like_zotero_key(token):
            return token
        # Try Better BibTeX search by citationKey
        try:
            matches = self._bbt_call("item.search", [[["citationKey", "is", token]]])
            if isinstance(matches, list):
                for m in matches:
                    item_key = m.get("itemKey") or m.get("key")
                    if item_key:
                        return str(item_key)
        except ZoteroError:
            pass
        # Fallback: search Zotero items by token
        items, _ = self._http_get("/items/top", {"q": token, "limit": 10})
        if isinstance(items, list):
            for it in items:
                extra = (it.get("data") or {}).get("extra", "")
                if f"Citation Key: {token}" in extra:
                    return str(it["key"])
            if len(items) == 1:
                return str(items[0]["key"])
        raise ZoteroError(
            f"Could not resolve '{token}' to a Zotero itemKey. "
            "Pass a Zotero itemKey (8 alphanumeric chars) or an exact Better BibTeX citation key."
        )

    def get_selected_items(self) -> list[dict[str, Any]]:
        """Return items currently selected in the Zotero Desktop UI (requires Better BibTeX)."""
        res = self._bbt_call("item.citationkey", ["selected"])
        if not isinstance(res, dict) or not res:
            return []
        out: list[dict[str, Any]] = []
        for raw_key, citekey in res.items():
            item_key = raw_key.split(":", 1)[-1]
            try:
                item = self.get_item(item_key, include_children=False)
                if citekey and not item.get("citation_key"):
                    item["citation_key"] = citekey
                out.append(item)
            except ZoteroError:
                out.append({"key": item_key, "citation_key": citekey})
        return out

    # ------------------------------------------------------------------
    # Collections (with hierarchical paths & recursive subcollections)
    # ------------------------------------------------------------------

    def _fetch_all_collections(self) -> list[dict[str, Any]]:
        """Fetch all collections in the library and compute full hierarchical paths."""
        raw_all: list[dict[str, Any]] = []
        start = 0
        page_size = 200
        while True:
            page, headers = self._http_get(
                "/collections", {"limit": page_size, "start": start}
            )
            batch = page if isinstance(page, list) else []
            raw_all.extend(batch)
            total = int(headers.get("total-results", len(raw_all)))
            if not batch or len(raw_all) >= total or len(batch) < page_size:
                break
            start += len(batch)

        by_key: dict[str, dict[str, Any]] = {}
        for c in raw_all:
            data = c.get("data") or {}
            meta = c.get("meta") or {}
            key = str(c.get("key") or data.get("key") or "")
            if not key:
                continue
            parent = data.get("parentCollection")
            parent_key = str(parent) if parent and parent is not False else None
            by_key[key] = {
                "key": key,
                "name": str(data.get("name", "")),
                "parent_collection": parent_key,
                "num_items": meta.get("numItems", 0),
                "num_subcollections": meta.get("numCollections", 0),
            }

        def build_path(k: str) -> str:
            parts: list[str] = []
            seen: set[str] = set()
            cur: str | None = k
            while cur and cur in by_key and cur not in seen:
                seen.add(cur)
                parts.append(by_key[cur]["name"])
                cur = by_key[cur]["parent_collection"]
            return "/".join(reversed(parts))

        for k, col in by_key.items():
            col["path"] = build_path(k)

        collections = list(by_key.values())
        collections.sort(key=lambda x: x["path"].lower())
        return collections

    def resolve_collection(
        self,
        collection_key_or_name: str | None = None,
        *,
        use_default_collection: bool = False,
        all_collections: list[dict[str, Any]] | None = None,
    ) -> dict[str, Any] | None:
        """Resolve a collection key, exact name, or 'Parent/Child' path to a collection dict.

        Pass '*' or 'all' explicitly to opt out of default collection scoping (returns None).
        """
        raw_target = (collection_key_or_name or "").strip()
        if raw_target.lower() in ("*", "all"):
            return None
        if not raw_target:
            if use_default_collection and self.config.default_collection:
                raw_target = self.config.default_collection.strip()
            else:
                return None

        collections = (
            all_collections if all_collections is not None else self._fetch_all_collections()
        )
        # 1. Exact key match
        for c in collections:
            if c["key"] == raw_target:
                return c

        # 2. Exact case-insensitive path match (normalize slashes)
        norm_target = "/".join(p.strip() for p in raw_target.replace("\\", "/").split("/") if p.strip()).lower()
        path_matches = [c for c in collections if c["path"].lower() == norm_target]
        if len(path_matches) == 1:
            return path_matches[0]

        # 3. Exact case-insensitive leaf name match
        name_matches = [c for c in collections if c["name"].lower() == raw_target.lower()]
        if len(name_matches) == 1:
            return name_matches[0]
        if len(name_matches) > 1:
            # Prefer a match nested inside default_collection if configured and distinct
            if (
                self.config.default_collection
                and raw_target.lower() != self.config.default_collection.lower()
            ):
                try:
                    default_col = self.resolve_collection(
                        self.config.default_collection,
                        use_default_collection=False,
                        all_collections=collections,
                    )
                    if default_col:
                        subtree = set(
                            self.get_subcollection_keys(
                                default_col["key"],
                                include_root=True,
                                all_collections=collections,
                            )
                        )
                        scoped = [c for c in name_matches if c["key"] in subtree]
                        if len(scoped) == 1:
                            return scoped[0]
                except ZoteroError:
                    pass
            options = ", ".join(f"'{c['path']}' ({c['key']})" for c in name_matches)
            raise ZoteroError(
                f"Ambiguous Zotero collection name '{raw_target}'. Matches: {options}. "
                "Specify the full 'Parent/Child' path or the 8-character collection key."
            )

        available = ", ".join(
            f"'{c['path']}' ({c['key']})" for c in collections[:15]
        )
        raise ZoteroError(
            f"Zotero collection '{raw_target}' not found. "
            f"Available collections (first 15): {available or '(none)'}"
        )

    def get_subcollection_keys(
        self,
        root_collection_key: str,
        include_root: bool = True,
        all_collections: list[dict[str, Any]] | None = None,
    ) -> list[str]:
        """Return all descendant subcollection keys (BFS) under root_collection_key."""
        collections = (
            all_collections if all_collections is not None else self._fetch_all_collections()
        )
        children_map: dict[str, list[str]] = {}
        for c in collections:
            parent = c.get("parent_collection")
            if parent:
                children_map.setdefault(parent, []).append(c["key"])

        result: list[str] = []
        visited: set[str] = {root_collection_key}
        queue: list[str] = [root_collection_key]
        if include_root:
            result.append(root_collection_key)

        while queue:
            current = queue.pop(0)
            for child_key in children_map.get(current, []):
                if child_key not in visited:
                    visited.add(child_key)
                    result.append(child_key)
                    queue.append(child_key)
        return result

    def list_collections(
        self,
        top_only: bool = False,
        root_collection: str | None = None,
        use_default_collection: bool = False,
    ) -> list[dict[str, Any]]:
        """List Zotero collections (optionally scoped to a root/default collection subtree)."""
        all_cols = self._fetch_all_collections()
        root = self.resolve_collection(
            root_collection,
            use_default_collection=use_default_collection,
            all_collections=all_cols,
        )
        if root is not None:
            allowed = set(
                self.get_subcollection_keys(
                    root["key"], include_root=True, all_collections=all_cols
                )
            )
            scoped = [c for c in all_cols if c["key"] in allowed]
            if top_only:
                return [
                    c
                    for c in scoped
                    if c["key"] == root["key"] or c["parent_collection"] == root["key"]
                ]
            return scoped
        if top_only:
            return [c for c in all_cols if not c["parent_collection"]]
        return all_cols

    # ------------------------------------------------------------------
    # Items & Search
    # ------------------------------------------------------------------

    def _summarize_item(self, raw: dict[str, Any], citekey: str | None = None) -> dict[str, Any]:
        data = raw.get("data") or {}
        meta = raw.get("meta") or {}
        extra = data.get("extra") or ""
        if not citekey:
            m = re.search(r"Citation Key:\s*([^\s]+)", extra)
            if m:
                citekey = m.group(1)
        return {
            "key": raw.get("key") or data.get("key"),
            "citation_key": citekey,
            "item_type": data.get("itemType", ""),
            "title": data.get("title", ""),
            "creators": _format_creators(data.get("creators")),
            "year": _extract_year(data.get("date")),
            "date": data.get("date", ""),
            "publication": (
                data.get("publicationTitle")
                or data.get("bookTitle")
                or data.get("proceedingsTitle")
                or data.get("publisher")
                or data.get("websiteTitle")
                or ""
            ),
            "doi": data.get("DOI", ""),
            "url": data.get("url", ""),
            "tags": [t.get("tag", "") for t in (data.get("tags") or []) if t.get("tag")],
            "collections": data.get("collections") or [],
            "abstract": data.get("abstractNote", ""),
            "num_children": meta.get("numChildren", 0),
        }

    def search_items(
        self,
        query: str = "",
        collection_key: str | None = None,
        tag: str | None = None,
        item_type: str | None = None,
        qmode: str = "titleCreatorYear",
        limit: int = 25,
        start: int = 0,
        include_subcollections: bool = True,
        use_default_collection: bool = True,
    ) -> dict[str, Any]:
        """Search items in the local Zotero library, optionally scoped to a collection and its subcollections."""
        all_cols: list[dict[str, Any]] | None = None
        needs_collection_lookup = bool(
            (collection_key and collection_key.strip().lower() not in ("*", "all"))
            or (
                not collection_key
                and use_default_collection
                and self.config.default_collection
            )
        )
        target_col: dict[str, Any] | None = None
        if needs_collection_lookup:
            all_cols = self._fetch_all_collections()
            target_col = self.resolve_collection(
                collection_key,
                use_default_collection=use_default_collection,
                all_collections=all_cols,
            )

        base_params: dict[str, Any] = {
            "sort": "dateModified",
            "direction": "desc",
        }
        if query:
            base_params["q"] = query
            base_params["qmode"] = qmode
        if tag:
            base_params["tag"] = tag
        if item_type:
            base_params["itemType"] = item_type

        safe_limit = max(1, min(limit, 100))
        safe_start = max(0, start)

        if target_col is None:
            params = {**base_params, "limit": safe_limit, "start": safe_start}
            raw_items, headers = self._http_get("/items/top", params)
            raw_list = raw_items if isinstance(raw_items, list) else []
            keys = [str(it.get("key")) for it in raw_list if it.get("key")]
            citekeys = self.get_citation_keys(keys)
            summarized = [
                self._summarize_item(it, citekeys.get(str(it.get("key")))) for it in raw_list
            ]
            return {
                "collection_scope": {
                    "mode": "entire_library",
                    "include_subcollections": include_subcollections,
                },
                "total_results": int(headers.get("total-results", len(summarized))),
                "returned": len(summarized),
                "start": safe_start,
                "items": summarized,
            }

        col_by_key = {c["key"]: c for c in (all_cols or [])}
        col_keys = (
            self.get_subcollection_keys(
                target_col["key"], include_root=True, all_collections=all_cols
            )
            if include_subcollections
            else [target_col["key"]]
        )

        # Single-collection fast path
        if len(col_keys) == 1:
            params = {**base_params, "limit": safe_limit, "start": safe_start}
            raw_items, headers = self._http_get(
                f"/collections/{urllib.parse.quote(col_keys[0])}/items/top", params
            )
            raw_list = raw_items if isinstance(raw_items, list) else []
            keys = [str(it.get("key")) for it in raw_list if it.get("key")]
            citekeys = self.get_citation_keys(keys)
            summarized = []
            for it in raw_list:
                item_summary = self._summarize_item(it, citekeys.get(str(it.get("key"))))
                item_summary["collection_paths"] = [
                    col_by_key[ck]["path"]
                    for ck in item_summary.get("collections", [])
                    if ck in col_by_key
                ]
                summarized.append(item_summary)
            return {
                "collection_scope": {
                    "mode": "collection_with_subcollections"
                    if include_subcollections
                    else "collection_only",
                    "root_collection_key": target_col["key"],
                    "root_collection_name": target_col["name"],
                    "root_collection_path": target_col["path"],
                    "searched_collections_count": 1,
                    "searched_collections": [target_col["path"]],
                    "include_subcollections": include_subcollections,
                },
                "total_results": int(headers.get("total-results", len(summarized))),
                "returned": len(summarized),
                "start": safe_start,
                "items": summarized,
            }

        # Multi-collection recursive traversal with deduplication
        deduped: dict[str, dict[str, Any]] = {}
        per_col_limit = 100
        for ck in col_keys:
            col_start = 0
            while True:
                params = {**base_params, "limit": per_col_limit, "start": col_start}
                raw_items, headers = self._http_get(
                    f"/collections/{urllib.parse.quote(ck)}/items/top", params
                )
                batch = raw_items if isinstance(raw_items, list) else []
                for it in batch:
                    ikey = str(it.get("key") or "")
                    if ikey and ikey not in deduped:
                        deduped[ikey] = it
                total_col = int(headers.get("total-results", len(batch)))
                if not batch or col_start + len(batch) >= total_col or len(batch) < per_col_limit:
                    break
                col_start += len(batch)

        merged_raw = sorted(
            deduped.values(),
            key=lambda it: str((it.get("data") or {}).get("dateModified", "")),
            reverse=True,
        )
        total_merged = len(merged_raw)
        page_slice = merged_raw[safe_start : safe_start + safe_limit]
        keys = [str(it.get("key")) for it in page_slice if it.get("key")]
        citekeys = self.get_citation_keys(keys)
        summarized = []
        for it in page_slice:
            item_summary = self._summarize_item(it, citekeys.get(str(it.get("key"))))
            item_summary["collection_paths"] = [
                col_by_key[ck]["path"]
                for ck in item_summary.get("collections", [])
                if ck in col_by_key
            ]
            summarized.append(item_summary)

        return {
            "collection_scope": {
                "mode": "collection_with_subcollections",
                "root_collection_key": target_col["key"],
                "root_collection_name": target_col["name"],
                "root_collection_path": target_col["path"],
                "searched_collections_count": len(col_keys),
                "searched_collections": [
                    col_by_key[ck]["path"] for ck in col_keys if ck in col_by_key
                ],
                "include_subcollections": True,
            },
            "total_results": total_merged,
            "returned": len(summarized),
            "start": safe_start,
            "items": summarized,
        }

    def get_item(
        self, key_or_citekey: str, include_children: bool = True
    ) -> dict[str, Any]:
        """Fetch full metadata (and optionally children summary) for a single item."""
        item_key = self.resolve_citekey_to_item_key(key_or_citekey)
        raw, _ = self._http_get(f"/items/{urllib.parse.quote(item_key)}")
        citekeys = self.get_citation_keys([item_key])
        summary = self._summarize_item(raw, citekeys.get(item_key))
        data = raw.get("data") or {}
        summary["extra"] = data.get("extra", "")
        summary["pages"] = data.get("pages", "")
        summary["volume"] = data.get("volume", "")
        summary["issue"] = data.get("issue", "")
        summary["isbn"] = data.get("ISBN", "")
        summary["issn"] = data.get("ISSN", "")
        summary["language"] = data.get("language", "")
        summary["relations"] = data.get("relations") or {}

        if include_children:
            children = self.get_item_children(item_key)
            summary["attachments"] = children["attachments"]
            summary["notes_count"] = len(children["notes"])
            summary["annotations_count"] = len(children["annotations"])
        return summary

    def get_item_children(self, key_or_citekey: str) -> dict[str, Any]:
        """Return structured attachments, notes, and PDF annotations for an item."""
        item_key = self.resolve_citekey_to_item_key(key_or_citekey)
        raw_children, _ = self._http_get(f"/items/{urllib.parse.quote(item_key)}/children")

        attachments: list[dict[str, Any]] = []
        notes: list[dict[str, Any]] = []
        annotations: list[dict[str, Any]] = []

        for ch in raw_children or []:
            d = ch.get("data") or {}
            itype = d.get("itemType", "")
            ckey = ch.get("key") or d.get("key")
            if itype == "attachment":
                att_info = {
                    "key": ckey,
                    "title": d.get("title", ""),
                    "filename": d.get("filename", ""),
                    "content_type": d.get("contentType", ""),
                    "link_mode": d.get("linkMode", ""),
                    "path": d.get("path", ""),
                }
                attachments.append(att_info)
                # Also fetch PDF annotations nested under the PDF attachment
                if d.get("contentType") == "application/pdf" and ckey:
                    try:
                        att_children, _ = self._http_get(
                            f"/items/{urllib.parse.quote(str(ckey))}/children"
                        )
                        for ann in att_children or []:
                            ad = ann.get("data") or {}
                            if ad.get("itemType") == "annotation":
                                annotations.append(
                                    {
                                        "key": ann.get("key"),
                                        "attachment_key": ckey,
                                        "type": ad.get("annotationType", ""),
                                        "text": ad.get("annotationText", ""),
                                        "comment": ad.get("annotationComment", ""),
                                        "page_label": ad.get("annotationPageLabel", ""),
                                        "color": ad.get("annotationColor", ""),
                                        "tags": [
                                            t.get("tag", "")
                                            for t in (ad.get("tags") or [])
                                            if t.get("tag")
                                        ],
                                    }
                                )
                    except ZoteroError:
                        pass
            elif itype == "note":
                notes.append(
                    {
                        "key": ckey,
                        "markdown": html_to_markdown(d.get("note", "")),
                        "tags": [t.get("tag", "") for t in (d.get("tags") or []) if t.get("tag")],
                    }
                )
            elif itype == "annotation":
                annotations.append(
                    {
                        "key": ckey,
                        "type": d.get("annotationType", ""),
                        "text": d.get("annotationText", ""),
                        "comment": d.get("annotationComment", ""),
                        "page_label": d.get("annotationPageLabel", ""),
                        "color": d.get("annotationColor", ""),
                    }
                )

        return {
            "parent_key": item_key,
            "attachments": attachments,
            "notes": notes,
            "annotations": annotations,
        }

    # ------------------------------------------------------------------
    # Full-text reading
    # ------------------------------------------------------------------

    def get_item_fulltext(
        self,
        key_or_citekey: str,
        attachment_key: str | None = None,
        offset: int = 0,
        max_chars: int = 30000,
    ) -> dict[str, Any]:
        """Fetch Zotero-indexed full text for an item (or specific attachment) with pagination."""
        item_key = self.resolve_citekey_to_item_key(key_or_citekey)

        target_att_key = attachment_key
        attachment_meta: dict[str, Any] | None = None

        if not target_att_key:
            # First check if item_key itself is an attachment
            item_raw, _ = self._http_get(f"/items/{urllib.parse.quote(item_key)}")
            if (item_raw.get("data") or {}).get("itemType") == "attachment":
                target_att_key = item_key
                attachment_meta = {
                    "key": item_key,
                    "filename": (item_raw.get("data") or {}).get("filename", ""),
                    "content_type": (item_raw.get("data") or {}).get("contentType", ""),
                }
            else:
                children = self.get_item_children(item_key)
                pdfs = [
                    a
                    for a in children["attachments"]
                    if a.get("content_type") == "application/pdf"
                    or str(a.get("filename", "")).lower().endswith(".pdf")
                ]
                candidates = pdfs or children["attachments"]
                if not candidates:
                    raise ZoteroError(
                        f"Item '{item_key}' has no attachments in Zotero. "
                        "Attach a PDF in Zotero or rely on its metadata/abstract/notes."
                    )
                attachment_meta = candidates[0]
                target_att_key = str(attachment_meta["key"])

        try:
            ft, _ = self._http_get(f"/items/{urllib.parse.quote(target_att_key)}/fulltext")
        except ZoteroError as exc:
            raise ZoteroError(
                f"Full text not indexed or unavailable for attachment '{target_att_key}'. "
                "In Zotero, right-click the item -> 'Reindex Item' to generate its text index. "
                f"Original error: {exc}"
            ) from exc

        content = (ft or {}).get("content", "") if isinstance(ft, dict) else ""
        total_chars = len(content)
        safe_offset = max(0, min(offset, total_chars))
        safe_max = max(500, min(max_chars, 100000))
        chunk = content[safe_offset : safe_offset + safe_max]
        next_offset = safe_offset + len(chunk)

        return {
            "item_key": item_key,
            "attachment_key": target_att_key,
            "attachment": attachment_meta,
            "indexed_pages": (ft or {}).get("indexedPages"),
            "total_pages": (ft or {}).get("totalPages"),
            "total_chars": total_chars,
            "offset": safe_offset,
            "returned_chars": len(chunk),
            "has_more": next_offset < total_chars,
            "next_offset": next_offset if next_offset < total_chars else None,
            "content": chunk,
        }

    # ------------------------------------------------------------------
    # BibTeX export (Better BibTeX primary, Zotero Local API fallback)
    # ------------------------------------------------------------------

    def export_bibtex(
        self,
        keys_or_citekeys: list[str] | None = None,
        collection_key: str | None = None,
        translator: str = "better-bibtex",
        include_subcollections: bool = True,
        use_default_collection: bool = False,
    ) -> dict[str, Any]:
        """Export items or a collection (and optional subcollections) to BibTeX via Better BibTeX with Local API fallback."""
        tokens = [t.strip() for t in (keys_or_citekeys or []) if t and t.strip()]
        effective_collection = collection_key or (
            self.config.default_collection
            if (not tokens and use_default_collection and self.config.default_collection)
            else None
        )

        if effective_collection and not tokens:
            # Collect all unique top-level items in the collection (+ subcollections if requested)
            all_items: list[dict[str, Any]] = []
            start = 0
            page_size = 100
            scope: dict[str, Any] = {}
            while True:
                res = self.search_items(
                    collection_key=effective_collection,
                    limit=page_size,
                    start=start,
                    include_subcollections=include_subcollections,
                    use_default_collection=use_default_collection,
                )
                scope = res.get("collection_scope", {})
                batch = res.get("items", [])
                all_items.extend(batch)
                if not batch or len(all_items) >= res.get("total_results", 0) or len(batch) < page_size:
                    break
                start += len(batch)

            item_keys = [str(it["key"]) for it in all_items if it.get("key")]
            if not item_keys:
                return {
                    "source": "none (collection empty)",
                    "collection_scope": scope,
                    "count": 0,
                    "bibtex": "",
                }

            citekeys = [it["citation_key"] for it in all_items if it.get("citation_key")]
            if citekeys and len(citekeys) == len(item_keys):
                try:
                    bib = self._bbt_call("item.export", [citekeys, translator])
                    if isinstance(bib, str) and bib.strip():
                        return {
                            "source": f"better-bibtex ({translator})",
                            "collection_scope": scope,
                            "count": len(citekeys),
                            "citation_keys": citekeys,
                            "bibtex": bib.strip() + "\n",
                        }
                except ZoteroError:
                    pass

            # Fallback to Zotero Local API per item (handles deduplicated subcollections cleanly)
            chunks: list[str] = []
            for ik in item_keys:
                bib_text, _ = self._http_get(
                    f"/items/{urllib.parse.quote(ik)}",
                    {"format": "bibtex"},
                    expect_json=False,
                )
                if str(bib_text).strip():
                    chunks.append(str(bib_text).strip())
            return {
                "source": "zotero-local-api (bibtex)",
                "collection_scope": scope,
                "count": len(chunks),
                "bibtex": "\n\n".join(chunks) + ("\n" if chunks else ""),
            }

        if not tokens:
            raise ZoteroError(
                "Provide at least one itemKey/citationKey, a collection_key/name, "
                "or configure ZOTERO_DEFAULT_COLLECTION."
            )

        # Resolve any Zotero itemKeys to citekeys for Better BibTeX export
        resolved_item_keys: list[str] = []
        bbt_citekeys: list[str] = []
        for tok in tokens:
            if _looks_like_zotero_key(tok):
                resolved_item_keys.append(tok)
            else:
                bbt_citekeys.append(tok)

        if resolved_item_keys:
            ck_map = self.get_citation_keys(resolved_item_keys)
            for ik in resolved_item_keys:
                if ik in ck_map:
                    bbt_citekeys.append(ck_map[ik])

        if len(bbt_citekeys) == len(tokens):
            try:
                bib = self._bbt_call("item.export", [bbt_citekeys, translator])
                if isinstance(bib, str) and bib.strip():
                    return {
                        "source": f"better-bibtex ({translator})",
                        "count": len(bbt_citekeys),
                        "citation_keys": bbt_citekeys,
                        "bibtex": bib.strip() + "\n",
                    }
            except ZoteroError:
                pass

        # Fallback to Zotero 7 Local API ?format=bibtex
        chunks: list[str] = []
        for tok in tokens:
            ik = self.resolve_citekey_to_item_key(tok)
            bib_text, _ = self._http_get(
                f"/items/{urllib.parse.quote(ik)}",
                {"format": "bibtex"},
                expect_json=False,
            )
            if str(bib_text).strip():
                chunks.append(str(bib_text).strip())

        return {
            "source": "zotero-local-api (bibtex)",
            "count": len(chunks),
            "bibtex": "\n\n".join(chunks) + ("\n" if chunks else ""),
        }
