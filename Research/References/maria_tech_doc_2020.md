---
type: reference-note
citekey: "mariaTechDoc2020"
zotero_key: "JPFRTJHA"
title: "NAV Portugal Technical Documentation MARIA"
authors:
  - "Santos, Paula"
  - "Navegação Aérea de Portugal – NAV Portugal, E.P.E."
year: 2020
venue: "NAV Portugal Technical Documentation, Ref. 2000.DOC.010, Version 1.00"
doi: ""
in_bibliography_bib: false
read_depth: fulltext
date_added: 2026-12-21
tags:
  - maria
  - reference
  - nav-docs
---

# NAV Portugal Technical Documentation MARIA (`JPFRTJHA`)

## Bibliographic Snapshot
- **Organization / Author**: Navegação Aérea de Portugal – NAV Portugal, E.P.E. (Author in revision history: Paula Santos, with comments from PM)
- **Reference / Version / Date**: `Ref. 2000.DOC.010`, Version `1.00`, Date `2020-07-13` (18 pp., English)
- **Zotero Key**: `JPFRTJHA` *(standalone PDF attachment in `Dissertation` and `NAV Docs`; `JT5V3WTI` is an exact duplicate)*

## Core Problem & Contribution
- Provides official technical documentation for the MARIA generic model, its purpose, modelling scope, HTML browser navigation tools, YAML source encoding, and practical safety-assessment applications at NAV Portugal.

## Key Claims & Evidence (with Page/Section Anchors)
- [Sec. 1, p. 4; Sec. 2.1, p. 5] Developed since 2012 to enable NAV Portugal to comply with European regulation on **safety assessment of changes to the functional system** by describing the ATM system and interdependencies between functions.
- [Sec. 1.3, p. 4] Core modelling ethos: *"MARIA is always assumed to be wrong and needing improvement."*
- [Sec. 2, p. 5] First presented at EUROCONTROL's Safety Human Performance System workshop (*From Theory to Practice*, Sept 2014); portability demonstrated at DFS Hamburg Tower (Sept 2017).
- [Sec. 2.2, Fig. 1, pp. 5–6] External actors (ICAO, EUROCONTROL, adjacent ANSPs, flight crew) belong to the model's **Exterior**; only boundary interactions (e.g., applicable regulation, clearances) are captured.
- [Sec. 5, p. 16] Coded and maintained in **YAML** files generating static HTML views (`fsa_index.html`); ongoing development since 2017 toward a decentralized HMI backed by **ArangoDB** (non-relational DB) with YAML import/export and version control.
- [Sec. 6, p. 17] Supports automated architecture documentation, direct/indirect change-impact scoping via flow tracing, systematic hazard identification, reduced assessment time, and reproducible results.
- **ATM Master Plan / SESAR coverage**: **None (0 mentions)**.

## Relevance to MARIA
- Essential primary source for `Report/Sections/3-RelatedWork.tex` and `4-Solution.tex` (especially YAML → ArangoDB background, decentralized maintenance, version control, and Exterior boundary definition).

## Relations to Other References
- Cites [[santos2017]] as Ref. `[1]`
- Extended in [[decaires2026]]
