# Provenance & Attribution (`report-writing`)

This skill was curated and synthesized on **2026-12-21** using `tools/research_skills/` (quarantine → security & portability audit → concept extraction → ATM/MARIA synthesis).

## Adapted Public Sources

| Source Repository | Skill Name | License | Audit Status | Concepts Adapted |
| :--- | :--- | :--- | :--- | :--- |
| [`kalarislabs/research-agent-skills`](https://github.com/kalarislabs/research-agent-skills) | `unslop-academic-writing` | **MIT** | Clean (0 security flags, 0 portability flags) | Top-down editing hierarchy (Claim → Evidence → Structure → Rhythm → Words), 10 rewrite rules, author-voice calibration, academic slop pattern catalog (`references/style-and-unslop.md`), and zero-dependency `scripts/slop_check.py` (included under MIT License). |
| [`bahayonghang/academic-writing-skills`](https://github.com/bahayonghang/academic-writing-skills) | `latex-paper-en` | Repository license (`NOASSERTION` on GitHub API — conceptual patterns synthesized cleanly in original prose) | Reviewed (stripped Claude-specific `allowed-tools` and external `uv` script assumptions) | Coarse-to-fine module routing order, protected-token safety boundaries (`\cite`, `\ref`, `\label`, macros, math), Claim-Evidence Contract strength ladder, over-claim/under-claim (`claim-forward`) balance, and `booktabs` three-line table conventions. |
| [`imbad0202/academic-research-skills`](https://github.com/imbad0202/academic-research-skills) | `academic-paper` | Repository license (`NOASSERTION` on GitHub API — high-level mode taxonomy only) | Reviewed (rejected 722-line 12-agent Claude harness bloat) | Explicit boundary between literature research (`research` skill) vs. manuscript writing (`report-writing` skill) and modular task modes (`plan`, `draft`, `lit-review`, `revise`, `citation-audit`, `abstract`). |

## Project-Specific Adaptations (ATM / MARIA)
- Integrated natively with the workspace's `maria-research-zotero` MCP server (`bib_list_entries`, `bib_audit_latex`, `bib_sync_from_zotero`, `zotero_get_fulltext`) and `Research/` R/W knowledge base.
- Added IST/MARIA LaTeX template conventions (`babel` EN/PT, `natbib` + `IEEEtranN`, `acronym` heading/caption rule, `booktabs`, and ATM/ICAO/EU identifier preservation).

## Third-Party Script License Notice
`scripts/slop_check.py` originates from `kalarislabs/research-agent-skills` (`unslop-academic-writing`, author: Sayan Chowdhury / Kalaris Labs) and is distributed under the **MIT License**.
