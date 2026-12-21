---
type: research-finding
title: "<Concise Finding Title>"
date: YYYY-MM-DD
status: draft # draft | reviewed | integrated-in-report
goal: "<Research Goal>"
pic_sections:
  - "PIC_report/Sections/..."
zotero_refs:
  - citekey: "<bbt_citekey>"
    zotero_key: "<ZOTERO8K>"
    in_bib: false
context_annexes:
  - "<relative path to local context file>"
concepts:
  - "<concept-slug>"
tags:
  - maria
  - research-finding
---

# <Concise Finding Title>

## 1. Goal & Scope
- **Goal**: <What this research run set out to answer>
- **Context Annexes Used**: <MARIA report sections / local docs>
- **Zotero Sources Read**: <List of citekeys read in fulltext/notes/metadata>

## 2. Research Findings
> Synthesize key evidence-backed findings directly linked to MARIA.

- **Finding 1**: ... (`\cite{...}`, p. X)
- **Finding 2**: ... (`\cite{...}`, Sec. Y)

### Implications for MARIA / PIC Report
- Concrete takeaway for MARIA taxonomy, data model, simulation, or report prose.

## 3. Citations & References
| Claim / Evidence | LaTeX Citation | Zotero Key | Section / Page | `Bibliography.bib` Status |
| :--- | :--- | :--- | :--- | :--- |
| ... | `\cite{key}` | `XXXXXXXX` | p. X | `synced` / `pending` |

## 4. Reference Relations
| Source Ref | Relation | Target Ref | Explanation |
| :--- | :--- | :--- | :--- |
| `refA` | extends / supports / contrasts / regulates | `refB` | ... |

```mermaid
flowchart LR
    refA["Ref A (Year)"] -->|extends| refB["Ref B (Year)"]
```

## 5. Explain Concepts
### <Concept Name>
- **Definition**: ... (`\cite{...}`)
- **ATM / IS Relevance**: ...
- **Mapping to MARIA**: ...

## 6. Concepts Relations
```mermaid
flowchart TD
    C1["Concept 1"] -->|enables| C2["Concept 2"]
    C2 -->|informs| M["MARIA Component"]
```

## 7. Open Questions & Next Steps
- [ ] Unresolved gap or follow-up Zotero query
- [ ] Sync pending BibTeX entries into `PIC_report/Bibliography.bib`
