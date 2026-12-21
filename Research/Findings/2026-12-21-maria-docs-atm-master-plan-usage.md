---
type: research-finding
title: "Use of the European ATM Master Plan in MARIA Documentation"
date: 2026-12-21
status: draft
goal: "Investigate how the SESAR European ATM Master Plan is referenced or used across existing MARIA documentation"
pic_sections:
  - "Report/Sections/2-Background.tex"
  - "Report/Sections/3-RelatedWork.tex"
zotero_refs:
  - citekey: "maria_tech_doc_2020"
    zotero_key: "JPFRTJHA"
    in_bib: false
  - citekey: "santos2017"
    zotero_key: "92XEVTYH"
    in_bib: true
  - citekey: "decaires2026"
    zotero_key: "ND9DT9U4"
    in_bib: false
context_annexes:
  - "Report/Sections/2-Background.tex"
  - "Report/Sections/3-RelatedWork.tex"
  - "Research/Findings/2026-12-21-sesar-atm-master-plan.md"
concepts:
  - "work-as-imagined-vs-work-as-done-atm"
  - "european-atm-master-plan"
tags:
  - maria
  - research-finding
  - sesar
  - eatma
  - atm-master-plan
  - nav-docs
---

# Use of the European ATM Master Plan in MARIA Documentation

## 1. Goal & Scope
- **Goal**: Determine whether and how the **SESAR European ATM Master Plan** is referenced, adopted, or contrasted within the existing **MARIA** documentation stored in Zotero (`NAV Docs` and `Dissertation`).
- **Context Annexes Used**: [Report/Sections/2-Background.tex](../../Report/Sections/2-Background.tex), [Report/Sections/3-RelatedWork.tex](../../Report/Sections/3-RelatedWork.tex), and [2026-12-21-sesar-atm-master-plan.md](./2026-12-21-sesar-atm-master-plan.md).
- **Zotero MARIA Sources Read in Full (100% of indexed pages)**:
  - `JPFRTJHA` — NAV Portugal (2020), *NAV Portugal Technical Documentation MARIA* (Ref. `2000.DOC.010`, v1.00, 18 pp.; duplicate PDF `JT5V3WTI`).
  - `92XEVTYH` — Santos, Monteiro, Studic & Majumdar (2017), *A Methodology Used for the Development of an Air Traffic Management Functional System Architecture*, *Reliability Engineering & System Safety* 165:445–457 (25 pp.; synced as `santos2017`).
  - `ND9DT9U4` — de Caires (2026), *Modelling the Organizational Structure of Air Navigation Service Providers*, MSc Thesis, Instituto Superior Técnico (64 pp.).

---

## 2. Research Findings

### 2.1 Direct Finding: Zero Direct Usage of the ATM Master Plan
Across all three MARIA documents in Zotero, the **European ATM Master Plan is never directly used as a modelling input, architectural baseline, or operational taxonomy for MARIA**:
1. **NAV Portugal Technical Documentation (`JPFRTJHA`, 2020)**: Contains **zero mentions** of "ATM Master Plan", "SESAR", or "EATMA". MARIA is motivated solely by compliance with European regulation for **safety assessment of changes to the functional system** (Sec. 1, p. 4; Sec. 2.1, p. 5). External bodies such as ICAO, EUROCONTROL, and adjacent ANSPs are explicitly placed in the model's **Exterior** (Sec. 2.2, Fig. 1, pp. 5–6).
2. **Santos et al. (2017) (`92XEVTYH` / `\cite{santos2017}`)**: Does **not** cite the ATM Master Plan in prose. Its only link to `atmmasterplan.eu` appears in the bibliography as the portal hosting **EATMA** (`EUROCONTROL & SESAR Joint Undertaking, 2016, European ATM Architecture (EATMA), https://www.atmmasterplan.eu/architecture`, p. 23), alongside early SESAR ConOps documents (`SESAR JU 2007a, 2007b [D3 The ATM Target Concept], 2012`, p. 25).
3. **de Caires (2026) (`ND9DT9U4`)**: Similarly contains **zero prose mentions** of the ATM Master Plan, citing only the same 2016 EATMA entry (`https://www.atmmasterplan.eu/architecture/`, Ref. `[12]`, p. 48) in its background review of ATM models, while adopting **ISO 9001:2015** (not SESAR/EATMA) to extend MARIA's `F-10.7` Staff Management function.

### 2.2 Indirect Relationship: Why MARIA Deliberately Diverges from SESAR / EATMA
Although the Master Plan itself is absent, **Santos et al. (2017)** and **de Caires (2026)** explicitly evaluate its architectural counterpart — **EATMA (developed within SESAR)** — and explain **why MARIA had to be built differently**:
1. **"Work-as-Imagined" vs. "Work-as-Done"**:
   - EATMA (based on NATO Architecture Framework, NAF, in four layers: *Capability, Operational, Service, System*) is designed as a decision-aid for deploying the **future SESAR Concept of Operations** — describing an **"as imagined"** future ATM system (`santos2017`, p. 5, p. 20; `decaires2026`, pp. 14–15).
   - By contrast, MARIA captures an ANSP's actual day-to-day **"work as done"** operations via interviews, Template Analysis, SADT, and normal-operations surveys to satisfy safety-assessment requirements under EU Regulation 1035/2011 (`santos2017`, pp. 5–6, 8–9, 20).
2. **Fragmented Layering vs. Holistic Cross-Layer Dependencies**:
   - Santos et al. note that *"EATMA does not provide a holistic view of all system functions and their dependencies across all four layers. Consequently, the lack of this harmonised view of the human and technical functions erodes integrated analysis such as the hazard identification and causal analysis"* (`santos2017`, p. 5).
   - de Caires (2026, Table in Sec. 3.2, p. 15) formalizes this gap: EATMA covers *Technological functions*, *Information functions*, and *Functional interaction*, but lacks a unified *Systemic functional description*, *Human functions*, *Organisational functions*, *Performance variability*, *Functional dynamics*, and *"Work as done"* — all targeted by MARIA.
3. **Institutional Validation Link with SESAR JU**:
   - Despite not adopting EATMA's structure, MARIA's methodology and documentation were **externally validated by 4 Subject Matter Experts (SMEs) from the SESAR Joint Undertaking (SJU) and 2 SMEs from EUROCONTROL** (`santos2017`, Sec. 3.3 / Table 4, p. 16).

### 2.3 Strategic Gap & Research Opportunity for the MARIA Capstone
- **Confirmed gap in MARIA literature**: Existing MARIA documents (2017–2026) treat European modernization frameworks (SESAR / EATMA) purely as contrasting "work-as-imagined" background models (referencing only the 2016 EATMA portal), with **no explicit bridge** linking the **2025 European ATM Master Plan** (10 SDOs, 3-layer SOA Target Enterprise Architecture, virtual centers) to MARIA's local functional and data model.
- **Opportunity for the current Capstone (`Report/Sections/2-Background.tex`, `3-RelatedWork.tex`, `4-Solution.tex`)**:
  - In `2-Background.tex` and `3-RelatedWork.tex`: explicitly position **European ATM Master Plan + EATMA** (pan-European strategic & future "as-imagined" roadmap) as **complementary** to **MARIA** (ANSP-level operational "as-done" model), rather than competing approaches.
  - In `4-Solution.tex`: MARIA's evolution into a versioned, objectified decision-support and simulation system can help NAV Portugal translate incoming Master Plan deployment waves (e.g., SDOs 1–10 and SDO 8 SOA transition) into concrete local change-impact and hazard analyses.

---

## 3. Citations & References
| Claim / Evidence | LaTeX Citation | Zotero Key | Section / Page | `Bibliography.bib` Status |
| :--- | :--- | :--- | :--- | :--- |
| MARIA technical scope, Exterior boundary (ICAO/EUROCONTROL), YAML/ArangoDB implementation, zero mention of ATM Master Plan/SESAR | `\cite{mariaTechDoc2020}` *(suggested)* | `JPFRTJHA` *(duplicate: `JT5V3WTI`)* | Sec. 1–2 pp. 4–6; Sec. 5–6 pp. 16–17 | `pending` *(standalone PDF in Zotero)* |
| Critique of OATA, EATMA ("as imagined" future SESAR ConOps; lacks holistic human+technical view across 4 layers) and NASEA; MARIA "as done" rationale; external validation by 4 SJU + 2 EUROCONTROL SMEs | `\cite{santos2017}` | `92XEVTYH` | Sec. 2 pp. 5–6; Sec. 3.3 Table 4 p. 16; Conclusions p. 20; Refs pp. 23, 25 | `synced` |
| Comparative systemic matrix (IRP, AIM, OATA, EATMA, NASEA vs. MARIA); EATMA missing organisational functions & "work as done"; ISO 9001 used for F-10.7 extension | `\cite{decaires2026}` *(suggested)* | `ND9DT9U4` | Sec. 3.2–3.4 pp. 14–17; Ref. `[12]` p. 48 | `pending` |
| 2025 European ATM Master Plan (10 SDOs, 3-layer SOA Target EA) | `\cite{sesar3ju2025masterplan}` | `FFEZ9DS4` | Sec. 2–5 | `synced` |

---

## 4. Reference Relations
| Source Ref | Relation | Target Ref | Explanation |
| :--- | :--- | :--- | :--- |
| `santos2017` | contrasts & critiques | `eatmPortal` / EATMA (SESAR) | Evaluates EATMA (`atmmasterplan.eu/architecture`, 2016) and SESAR ConOps (2007–2012) as "as-imagined" future models lacking holistic cross-layer human/technical dependencies for ANSP safety assessment. |
| `mariaTechDoc2020` | operationalises | `santos2017` | Cites `santos2017` as Ref. `[1]` and documents NAV Portugal's practical deployment of MARIA (YAML/HTML/ArangoDB) with zero mention of the ATM Master Plan. |
| `decaires2026` | extends & synthesises | `santos2017` | Formalizes the comparative matrix contrasting EATMA/OATA/NASEA against MARIA and extends `F-10.7` using ISO 9001 rather than SESAR/EATMA. |
| `sesar3ju2025masterplan` | defines macro-change context missing in | `santos2017`, `mariaTechDoc2020`, `decaires2026` | Introduces 2025 SDOs and 3-layer SOA architecture that post-date the 2016 EATMA snapshot cited across MARIA literature. |

```mermaid
flowchart LR
    MP2025["SESAR 3 JU (2025)<br/>ATM Master Plan 2025"] -->|"evolves European EA via"| EATMA["EATMA / eATM Portal<br/>(2016 snapshot cited in MARIA)"]
    S2017["Santos et al. (2017)<br/>MARIA Methodology"] -->|"contrasts 'as-done' vs 'as-imagined'"| EATMA
    S2017 -->|"externally validated by 4 SJU SMEs"| MP2025
    MT2020["NAV Portugal (2020)<br/>MARIA Tech Doc (2000.DOC.010)"] -->|"operationalises (0 Master Plan refs)"| S2017
    DC2026["de Caires (2026)<br/>MARIA F-10.7 Thesis"] -->|"formalises model matrix & extends"| S2017
    DC2026 -->|"contrasts EATMA vs MARIA"| EATMA
```

---

## 5. Explain Concepts
- **Work-as-Imagined vs. Work-as-Done in ATM Modelling**: See [work-as-imagined-vs-work-as-done-atm.md](../Concepts/work-as-imagined-vs-work-as-done-atm.md) — The foundational conceptual distinction explaining why SESAR's ATM Master Plan / EATMA (normative, future-state target architecture) cannot replace MARIA (descriptive, current-state operational architecture), and why both are complementary.
- **ANSP Exterior Boundary (MARIA Scope)**: In `mariaTechDoc2020` (pp. 5–6, Fig. 1), external institutions (ICAO, EUROCONTROL, adjacent ANSPs, flight crew) lie outside the ANSP functional system ("Exterior"), interacting with internal functions only through explicit boundary flows (e.g., applicable regulations, clearances).

---

## 6. Concepts Relations
```mermaid
flowchart TD
    WAI["Work-as-Imagined<br/>(Future Target / Normative)"] -->|"embodied by"| MP["European ATM Master Plan (2025)<br/>& EATMA (4 NAF Layers / 3 SOA Layers)"]
    WAD["Work-as-Done<br/>(Current Operational Reality)"] -->|"embodied by"| MARIA["MARIA Functional Architecture<br/>(526 Functions, 1672 Flows, SADT)"]
    MP -->|"generates modernization changes<br/>(SDOs 1–10, CP1, SOA)"| EXT["MARIA Exterior Boundary<br/>(Regulation & External Changes)"]
    EXT -->|"change proposals evaluated via"| MARIA
    MARIA -->|"supports hazard identification &<br/>safety assessment (EU Reg. 1035/2011)"| SAFE["ANSP Operational Risk Analysis<br/>(NAV Portugal)"]
```

---

## 7. Open Questions & Next Steps
- [ ] In Zotero, `JPFRTJHA` (*MARIA Technical Documentation*) is a standalone PDF and `JT5V3WTI` (*MARIA-DOC*) is an identical duplicate — consider creating a parent Report item for `JPFRTJHA` (`Ref. 2000.DOC.010`, NAV Portugal, 2020) and removing the duplicate `JT5V3WTI`.
- [ ] Check whether `jointMonteiroFMM` (cited in `Report/Sections/3-RelatedWork.tex` but missing from `Bibliography.bib`) is an additional NAV Portugal document not yet uploaded to Zotero, and if so, inspect whether FMM mentions the ATM Master Plan or EATMA.
- [ ] Use this finding to add a comparative `booktabs` table or bridging paragraph in `Report/Sections/2-Background.tex` or `3-RelatedWork.tex` contrasting **ATM Master Plan / EATMA** vs. **NASEA** vs. **MARIA**.
