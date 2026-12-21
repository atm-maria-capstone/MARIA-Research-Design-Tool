# Claim-Evidence Contract & Synthesis Rules

Advisory rigor framework ensuring every claim in an ATM / MARIA report is grounded in verifiable evidence and worded at the exact strength the evidence supports.

## 1. Claim Strength Ladder

| Level | Meaning | Allowed Wording | Avoid |
| :--- | :--- | :--- | :--- |
| `unsupported` | No visible citation, metric, figure, table, or artifact anchor | Soften, cut, or mark `% TODO [citation/evidence needed]` | Presenting as established fact |
| `observed` | Local observation, design artifact, or single-case metric without baseline | "In the observed MARIA model...", "Initial inspection indicates..." | "Proves", "universally demonstrates" |
| `supported` | Anchored to verified Zotero source(s) or regulatory text read in full | "According to \citeauthor{...}, ...", "Regulation (EU) 2024/2803 establishes..." | Extending beyond the cited source's scope |
| `strong` | Triangulated across multiple sources or validated with explicit metric + baseline | "Reduces X by Y% under Z conditions (Table~\ref{...})" | Dropping experimental/operational boundaries |

## 2. Evidence Anchor Rules
- **A citation key is not enough**: Never cite a key merely because it exists in `Bibliography.bib`; verify the cited passage actually supports the exact claim (via `Research/References/` or Zotero `zotero_get_fulltext`).
- **Figures vs. Tables**: Figures support trends, architecture, and structural relationships; tables support exact values and systematic comparisons.
- **Regulatory & ATM Precision**: Preserve exact legal/technical identifiers (e.g., `Regulation (EU) 2018/1139`, `ICAO Annex 11`, `SDO 8`, `TRL 6`) verbatim.

## 3. Over-Claim vs. Under-Claim (`claim-forward`) Guard
- **Over-claiming**: Flag claims stronger than their anchor (e.g., calling a descriptive prototype "validated in live ATC operations" or saying "significantly" without a statistical test). Calibrate down to the evidence rung.
- **Under-claiming / Defensive writing**: Do not bury the main claim behind pre-emptive caveats ("Although our work has many limitations, it might potentially help..."). State the supported contribution directly first, then state concrete scope boundaries in a dedicated clause or sentence.
- **Never delete genuine limitations**: Reorder for clarity, never hide real constraints or risks.

## 4. Related Work Synthesis (Avoid the Laundry List)
Replace sequential *"Author A did X. Author B did Y."* paragraphs with **dimension-driven synthesis**:
1. Group works by an explicit analytical axis (e.g., *regulatory scope*, *architectural level: European macro vs. ANSP operational*, *modelling formalism*, *simulation vs. static documentation*).
2. Contrast what each family achieves and where it stops short.
3. Close each cluster with an explicit **research gap** linking directly to MARIA's requirements or solution chapter.
