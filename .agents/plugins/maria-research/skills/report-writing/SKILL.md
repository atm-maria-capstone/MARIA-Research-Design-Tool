---
name: report-writing
description: >-
  Draft, structure, revise, polish, and citation-audit LaTeX and Markdown
  academic or technical reports for ATM and MARIA (dissertations, PIC reports,
  architecture specs, planning documents). Combines coarse-to-fine module
  routing, claim-evidence verification, anti-slop prose polishing, author-voice
  calibration, and Zotero/Bibliography.bib integration. Use when drafting or
  rewriting report sections, synthesizing Related Work, formatting tables or
  figures, checking citations, or removing AI phrasing from a manuscript.
---

# Report Writing Skill (ATM / MARIA Academic & Technical Reports)

Drafts, restructures, and polishes LaTeX (`.tex`) and Markdown (`.md`) reports grounded in `Research/` findings and Zotero references, without fabricating citations, metrics, or unverified claims.

## Distinction from Other Skills
- Use **`research`** when you need to discover, deep-read, and synthesize Zotero papers into `Research/Findings/` first.
- Use **`report-writing`** when turning verified `Research/` notes or Zotero evidence into report prose, outlines, Related Work syntheses, tables/captions, abstracts, or revisions in the configured report directory (default `Report/`, configurable via `research.config.local.json`).

## Operational Modes & Coarse-to-Fine Routing

Infer the smallest matching mode from the user's request. When combining checks, always work **coarse-to-fine** (never polish word choice before fixing claims, evidence, and structure):

| Order | Mode | Use When | Reference / Tool |
| :---: | :--- | :--- | :--- |
| 1 | `citation-audit` | Verify `\cite*` keys, empty `\cite{}`, duplicates, and Zotero sync | MCP `bib_audit_latex`, `bib_list_entries`, `bib_sync_from_zotero` |
| 2 | `plan` | Outline a chapter/section, paragraph roles, or claim-evidence map | [references/claim-evidence-contract.md](./references/claim-evidence-contract.md) |
| 3 | `draft` | Write a new section/subsection grounded in `Research/` + Zotero | [references/latex-template-conventions.md](./references/latex-template-conventions.md) |
| 4 | `lit-review` | Restructure Related Work from paper-by-paper list into thematic synthesis + gap | [references/claim-evidence-contract.md](./references/claim-evidence-contract.md) |
| 5 | `tables-figures` | Design `booktabs` three-line tables, figure captions, and `\ref{}` links | [references/latex-template-conventions.md](./references/latex-template-conventions.md) |
| 6 | `revise` / `unslop` | Improve clarity, rhythm, claim strength, and remove AI slop | [references/style-and-unslop.md](./references/style-and-unslop.md) + [scripts/slop_check.py](./scripts/slop_check.py) |
| 7 | `abstract` | Draft or tighten Abstract (context, gap, approach, results/plan, impact) | [references/latex-template-conventions.md](./references/latex-template-conventions.md) |

## Workflow

### Step 1: Load Report Context & Calibrate Voice
1. Inspect the target section (e.g., `Report/Sections/*.tex`) and read 1–2 neighboring pages written by the author to calibrate **language** (`\selectlanguage{english}` vs. `portuguese`), sentence rhythm, register, and terminology.
2. Check `Research/_index.md` for existing `Findings/`, `References/`, and `Concepts/` notes relevant to the target section.
3. Run `bib_list_entries` (or `bib_audit_latex` when auditing) via the `maria-research-zotero` MCP server so every citation key used is verified.

### Step 2: Enforce the Claim-Evidence Contract
Before drafting or revising prose, read [references/claim-evidence-contract.md](./references/claim-evidence-contract.md):
- Every substantive paragraph must make a **checkable claim** anchored to a verified citation (`\cite{...}`), metric, figure/table, or explicit architectural/regulatory artifact.
- Never invent citations, numbers, regulatory article numbers, baselines, or experimental results. If evidence is missing, mark a clear LaTeX/Markdown placeholder (`% TODO [missing evidence: ...]`) and ask the author.
- Calibrate claim strength strictly to the evidence ladder (no over-claiming, and no defensive self-weakening / stacked hedges).

### Step 3: Draft or Revise (Top-Down)
- **For `draft` / `lit-review`**:
  - Organize Related Work and Background around **analytical dimensions** (e.g., governance level, architectural layer, scope, limitations) rather than sequential "Author X did Y" summaries, ending with an explicit gap connecting to MARIA.
  - Follow [references/latex-template-conventions.md](./references/latex-template-conventions.md) (semantic line breaks: one sentence per line with long sentences wrapped at commas/clauses; `natbib` + `IEEEtranN`; `booktabs`; no `\ac{}` in titles/captions; proper `\label{}` / `\ref{}` naming).
- **For `revise` / `unslop`**:
  - Run the zero-dependency linter first:
    ```powershell
    python .agents/plugins/maria-research/skills/report-writing/scripts/slop_check.py <target_file> --claims
    python .agents/plugins/maria-research/skills/report-writing/scripts/slop_check.py <target_file>
    ```
  - Apply the top-down hierarchy in [references/style-and-unslop.md](./references/style-and-unslop.md): **Claim → Evidence → Structure → Rhythm → Words**.
  - Target a slop index `< 5` for Abstracts/Introductions and `< 10` for technical/methods sections.

### Step 4: Verify Safety Boundaries & Hand Back
1. **Protected tokens & markup**: Never silently alter or drop `\cite{}`, `\ref{}`, `\label{}`, custom macros, math environments, numeric values, units, regulation numbers (e.g., `Regulation (EU) 2024/2803`), or ATM/ICAO/SESAR acronyms unless explicitly asked.
2. **Bibliography integrity**: If a new Zotero source is cited, preview sync with `bib_sync_from_zotero(dry_run=True)` and confirm before appending to `Bibliography.bib`.
3. **Transparent diff summary**: Summarize key edits, any remaining missing-evidence placeholders, and post-edit `slop_check.py` / `bib_audit_latex` results.

## References & Attribution
- [references/claim-evidence-contract.md](./references/claim-evidence-contract.md) — Claim strength ladder, over-claim/under-claim guard, and Related Work synthesis rules.
- [references/style-and-unslop.md](./references/style-and-unslop.md) — Top-down editing hierarchy, 10 rewrite rules, and academic slop pattern catalog.
- [references/latex-template-conventions.md](./references/latex-template-conventions.md) — IST/MARIA LaTeX preamble, `natbib`, `booktabs`, figures, captions, and bilingual conventions.
- [references/PROVENANCE.md](./references/PROVENANCE.md) — Adapted public skills, licenses, and audit trail.
