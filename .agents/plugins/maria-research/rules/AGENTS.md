# ATM & MARIA Organization — Project Context & Research Rules

## 1. Domain & Organization Context
- **Domain**: Air Traffic Management (ATM) and Air Navigation Services (ANS) — research, enterprise architecture, system design, planning, and technical/academic reporting.
- **Primary Initiative**: **MARIA** (*Model of ATM Reality In Action*, NAV Portugal / Instituto Superior Técnico), originally created to analyze operational risks of changes in ATC/ATM operations and evolving into a decision-support management system (data model, operational flow simulation engine, visual indicators, taxonomy harmonization, model versioning, and prototype demonstrations).
- **Key Repository Locations**:
  - `research.config.default.json` (shared team defaults) & `research.config.local.json` (gitignored personal overrides for local report path, `.bib` path, and Zotero default collection).
  - `Research/`: Persistent R/W shared knowledge base (`_index.md`, `Findings/`, `Concepts/`, `References/`, `Lessons/`, `Views/`, `templates/`; `Personal/` is gitignored).
  - `Architecture/`: System, workflow, and enterprise architecture diagrams (`Research_workflow.drawio`).
  - `tools/zotero_bridge/`: Python Zotero 7 Local API + Better BibTeX JSON-RPC bridge (MCP server, CLI, layered config, and `setup_local.py`).
  - Local Report directory (default `Report/`, gitignored and configurable via `research.config.local.json`): LaTeX manuscripts and `Bibliography.bib`.

## 2. Zotero & Citation Integrity Rules
1. **Never fabricate bibliographic metadata.** Never invent citation keys, authors, years, DOIs, quotes, or page numbers.
2. **Prefer MCP tools first.** Use the `maria-research-zotero` MCP tools (`zotero_search_items`, `zotero_get_item`, `zotero_get_notes`, `zotero_get_fulltext`, `zotero_get_selected`, `zotero_export_bibtex`, `bib_list_entries`, `bib_audit_latex`, `bib_sync_from_zotero`) to access Zotero and the configured `Bibliography.bib`. If the MCP server is unavailable, fall back to the CLI (`python -m tools.zotero_bridge.cli ...`).
3. **Ground every claim in read evidence.** Always distinguish clearly between:
   - Evidence directly read from Zotero PDFs/notes/abstracts (with citekey + section/page when available),
   - Local project/report context, and
   - Analytical synthesis or open hypotheses.
4. **Keep `Bibliography.bib` clean and synchronized.**
   - Before adding `\cite{key}` to any `.tex` file, verify `key` exists via `bib_list_entries` or preview a sync via `bib_sync_from_zotero(dry_run=True)`.
   - Never overwrite existing curated entries in `Bibliography.bib` without explicit user confirmation; only append verified non-duplicate entries.

## 3. Persistent Research Base (`Research/`) & Privacy Conventions
- Before starting a new research or teaching task, check `Research/_index.md` to avoid duplicating existing findings, concept notes, or reference summaries.
- Use the templates in `Research/templates/` with valid YAML frontmatter and Obsidian/Git-friendly Markdown links (`[[...]]` or relative links) plus Mermaid diagrams for concept and reference relationships.
- Whenever you create or substantially update a shared file in `Research/Findings/`, `Research/Concepts/`, `Research/References/`, `Research/Lessons/`, or `Research/Views/`, update `Research/_index.md` in the same turn.
- Respect privacy boundaries: never commit personal configs (`research.config.local.json`, `.agents/plugins/*/mcp_config.json`), personal reports (`Report/`), or private scratch notes (`Research/Personal/`).
- Respect the user's language: respond in the language the user writes in (Portuguese or English), keep shared default docs in English with optional `.pt.md` translations, and match the target language of any LaTeX report (`\selectlanguage{...}`). 
- Respect the the aricles/refs language: Write the Findings, Concepts and References documents with the language relative to the article reference that is being researched.
