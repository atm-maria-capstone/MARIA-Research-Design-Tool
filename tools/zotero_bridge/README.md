> **Language**: **English (default)** | [Português](README.pt.md)

# Zotero Bridge (Local API + Better BibTeX + BibTeX Sync)

Zero-dependency Python bridge connecting **Zotero 7+ Desktop**, optional **Better BibTeX**, and a configurable LaTeX bibliography (e.g. `Report/Bibliography.bib`) to Antigravity via an **MCP Server** and **CLI**.

---

## 1. Prerequisites in Zotero
1. Keep **Zotero 7+ Desktop** open on your machine.
2. Enable the Local API:
   - **Settings / Preferences → Advanced** → check **"Allow other applications on this computer to communicate with Zotero"**.
   - Endpoint: `http://localhost:23119/api/users/0/...`.
3. *(Optional)* Install **Better BibTeX for Zotero**:
   - Exposes `http://localhost:23119/better-bibtex/json-rpc`.
   - Adds deterministic citation keys, live UI selection (`zotero_get_selected`), and BBT export.
   - If not installed, the bridge falls back automatically to Zotero's built-in Local API BibTeX exporter.

---

## 2. Layered Configuration (Team Default vs. Personal Local)

Configuration is resolved in this order (highest priority first):
1. **Environment variables** (`ZOTERO_DEFAULT_COLLECTION`, `ZOTERO_API_BASE`, `MARIA_REPORT_DIR`, `MARIA_BIB_PATH`, etc.)
2. **`research.config.local.json`** *(gitignored)* — your personal settings (default Zotero collection, local report directory)
3. **`research.config.default.json`** *(tracked in Git)* — shared team/organization defaults

### One-Command Local Setup
Run once after cloning the repository:

```powershell
python tools/zotero_bridge/setup_local.py --collection "Dissertation" --report-dir Report
```

This creates your gitignored `research.config.local.json` and `.agents/plugins/maria-research/mcp_config.json` using your machine's exact repository path (template in `.agents/plugins/maria-research/mcp_config.example.json`).

---

## 3. Default Zotero Collection & Recursive Subcollections

Setting `zotero.default_collection` in `research.config.local.json` (or `ZOTERO_DEFAULT_COLLECTION`) scopes searches, collection listings, and collection BibTeX syncs to that collection **and all of its descendant subcollections recursively**.

Accepted formats:
- **8-character collection key** (e.g., `"9F2AW73A"`)
- **Exact collection name** (e.g., `"Dissertation"`)
- **Hierarchical path** (e.g., `"Dissertation/Regulators & Frameworks"`)

To search across the entire Zotero library instead, pass `use_default_collection=false` or `collection_key="*"` via MCP, or `--all-library` via CLI.

---

## 4. CLI Usage

Run from the repository root:

```powershell
# Check Zotero Local API, Better BibTeX, loaded config files, and resolved default collection
python -m tools.zotero_bridge.cli status

# List collections (scoped to default collection; use --all-library for entire library)
python -m tools.zotero_bridge.cli collections
python -m tools.zotero_bridge.cli collections --all-library

# Search items (default collection + subcollections, or specific subcollection by name/path/key)
python -m tools.zotero_bridge.cli search "SESAR" --qmode everything --limit 10
python -m tools.zotero_bridge.cli search "archimate" --collection "Dissertation/SI Design & Architecture"
python -m tools.zotero_bridge.cli search "ICAO" --all-library

# Read metadata, notes/annotations, and indexed PDF full text
python -m tools.zotero_bridge.cli item QT2AB2IR
python -m tools.zotero_bridge.cli notes QT2AB2IR
python -m tools.zotero_bridge.cli fulltext FFEZ9DS4 --offset 0 --max-chars 25000

# Audit LaTeX citations in your configured report directory vs Bibliography.bib
python -m tools.zotero_bridge.cli bib-audit

# Preview (dry-run) or append BibTeX entries from Zotero into Bibliography.bib
python -m tools.zotero_bridge.cli bib-sync
python -m tools.zotero_bridge.cli bib-sync QT2AB2IR --apply
```
