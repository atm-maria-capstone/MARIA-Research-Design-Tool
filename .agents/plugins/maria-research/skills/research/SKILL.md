---
name: research
description: >-
  Structured academic research workflow connected to Zotero 7 Local API, Better
  BibTeX, MARIA project context, and the persistent Research/ knowledge base.
  Use when the user asks to research a topic, analyze papers from Zotero,
  compare references, map concepts and reference relations, produce grounded
  research findings, or prepare evidence and BibTeX citations for PIC_report.
---

# Research Skill

Executes the **Research SKILL** defined in `Architecture/Research_workflow.drawio`: retrieves grounded evidence from Zotero (`localhost:23119/api` + Better BibTeX) and local MARIA project annexes, produces structured analytical outputs, and persists findings (R/W) into `Research/`.

## Inputs

Clarify or extract these inputs from the user's request:
- **`Goal`** *(required)*: Research objective, question, or PIC report section being supported.
- **`Article Ref*`** *(optional)*: One or more Zotero item keys, Better BibTeX citation keys, collection names/keys, search keywords, or `"selected"` (currently highlighted items in Zotero Desktop via `zotero_get_selected`).
- **`Context Annexes*`** *(optional)*: Local repository files providing project context (e.g., active report files under `Reports/<report-name>/Sections/*.tex`, `Research/Findings/*.md`, `Architecture/*.drawio`, or user-specified documents).

## Workflow

### Step 1: Load Context & Locate References
1. Read `Research/_index.md` to see prior findings, concepts, and reference notes that connect to `Goal`.
2. Read any specified `Context Annexes*` (and relevant sections of the active report configured in `research.config.local.json`, e.g., `Reports/<report-name>/`, if the goal maps to a report chapter).
3. Query Zotero via the `maria-research-zotero` MCP tools (or CLI `python -m tools.zotero_bridge.cli ...` if MCP is unavailable):
   - If the user points to currently selected Zotero items: call `zotero_get_selected`.
   - If the user names a collection (or subcollection): call `zotero_list_collections` (automatically scoped to `DEFAULT_ZOTERO_COLLECTION` and its subcollections when configured) and `zotero_search_items(collection_key=..., include_subcollections=True)` — `collection_key` accepts a key, exact name, or `"Parent/Child"` path.
   - If the user gives a topic/keywords: call `zotero_search_items(query=..., qmode="titleCreatorYear")` (automatically searches within `DEFAULT_ZOTERO_COLLECTION` + all subcollections) and, when needed for deeper coverage, `qmode="everything"` or `use_default_collection=False` to widen across the entire Zotero library.
   - If Zotero is unreachable, report the diagnostic from `zotero_status` clearly and ask the user to open Zotero 7+ with Local API enabled rather than guessing article contents.

### Step 2: Deep Grounded Reading
For each selected article (prioritize the most relevant 2–6 papers unless the user requests a broader survey):
1. Call `zotero_get_item(key_or_citekey)` to capture exact metadata, Better BibTeX `citation_key`, DOI, year, and abstract.
2. Call `zotero_get_notes(key_or_citekey)` to inspect the user's own Zotero notes and PDF highlights/annotations (high-signal user context!).
3. Call `zotero_get_fulltext(key_or_citekey, offset=0, max_chars=30000)` to read the actual paper text. If `has_more` is true and critical sections (methodology, architecture, evaluation) fall later in the paper, paginate with `offset=next_offset`.
4. Check `bib_list_entries` to see whether each article's citation key is already in the active report's `Bibliography.bib`.

### Step 3: Synthesize All Five Diagram Outputs
Every research run must address all 5 outputs from `Research_workflow.drawio`:
1. **Research Findings**: Direct, evidence-backed answers to `Goal`, explicitly tied to MARIA's problem statement, taxonomy, architecture, or evaluation.
2. **Citations References**: Traceable table mapping each key claim to its BBT citation key (`\cite{...}`), Zotero item key, section/page, and `Bibliography.bib` sync status (`synced` vs `pending`).
3. **Reference Relations**: How the analyzed papers relate to one another (e.g., *foundational*, *extends*, *contrasts*, *regulates*, *operationalizes*, *evaluates*) — presented as both a structured matrix and a Mermaid `flowchart LR` / `graph LR` diagram.
4. **Explain Concepts**: Clear, rigorous explanations of core domain/technical concepts extracted from the literature, highlighting terminology tensions or mappings to MARIA.
5. **Concepts Relations**: A conceptual ontology / dependency map showing how concepts link to each other and to MARIA components — rendered as a Mermaid diagram (and optionally escalated to `drawio-skill` or `archimate` when a formal view is requested).

### Step 4: Persist (R/W) into `Research/` & Sync Bibliography
1. **Write/Update Research Finding**: Save to `Research/Findings/<YYYY-MM-DD>-<slug>.md` (or update an existing finding if iterating) following `Research/templates/research_finding.md`.
2. **Write/Update Literature Notes** (for newly deep-read papers): Save to `Research/References/<citekey-or-zoteroKey>.md` following `Research/templates/reference_note.md`.
3. **Write/Update Concept Notes** (for major reusable concepts): Save to `Research/Concepts/<concept-slug>.md` following `Research/templates/concept_note.md`.
4. **Update `Research/_index.md`**: Register every newly created or updated finding, reference, and concept note.
5. **BibTeX Sync (Assisted)**:
   - For any cited paper missing from the active report's `Bibliography.bib`, run `bib_sync_from_zotero(keys_or_citekeys=[...], dry_run=True)` and present the preview to the user (or apply with `dry_run=False` if the user explicitly asked to update `Bibliography.bib`).

## Quality Checklist
- [ ] Every factual claim cites a verified source read during this session or already in `Research/`.
- [ ] All 5 outputs (`Research findings`, `Citations references`, `Reference relations`, `Explain Concepts`, `Concepts relations`) are present and concrete.
- [ ] Mermaid diagrams use quoted labels when containing special characters (`()`, `[]`, `:`).
- [ ] `Research/_index.md` is updated with clickable links.
