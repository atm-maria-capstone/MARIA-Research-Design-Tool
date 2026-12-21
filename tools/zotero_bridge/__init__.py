"""MARIA Research Zotero Bridge.

Zero-dependency Python bridge connecting Zotero 7 Local API (localhost:23119/api),
Better BibTeX JSON-RPC (localhost:23119/better-bibtex/json-rpc), and the MARIA
PIC LaTeX bibliography (PIC_report/Bibliography.bib), exposed as both a CLI
and an Antigravity MCP server.
"""

from .config import BridgeConfig, load_config
from .zotero_api import ZoteroClient, ZoteroConfig, ZoteroError
from .bib_sync import (
    DEFAULT_ZOTERO_COLLECTION,
    audit_latex_citations,
    make_default_client,
    parse_bib_file,
    sync_items_to_bib,
)

__all__ = [
    "BridgeConfig",
    "DEFAULT_ZOTERO_COLLECTION",
    "ZoteroClient",
    "ZoteroConfig",
    "ZoteroError",
    "audit_latex_citations",
    "load_config",
    "make_default_client",
    "parse_bib_file",
    "sync_items_to_bib",
]
