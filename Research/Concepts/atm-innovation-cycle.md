---
type: concept-note
concept: "ATM Innovation Cycle (SESAR)"
slug: "atm-innovation-cycle"
domain: "ATM | Systems Engineering | Governance"
status: stable
sources:
  - "sesar3ju2025masterplan"
  - "bolic_sesar_2021"
related_concepts:
  - "european-atm-master-plan"
date_updated: 2026-12-21
tags:
  - maria
  - concept
  - sesar
---

# ATM Innovation Cycle (SESAR)

## Concise Definition
> The continuous four-phase governance and engineering lifecycle through which SESAR delivers European ATM modernisation: **Definition** (European ATM Master Plan) → **Development** (exploratory & industrial R&D, TRL 0–6, led by SESAR 3 JU) → **Deployment** (industrialisation, standardisation, certification, and synchronised implementation via Common Projects / Digital Sky Demonstrators, coordinated by SDM) → **Operations** (`\cite{sesar3ju2025masterplan}`, pp. 12–13, Fig. 1, p. 35 fn. 40; `\cite{bolic_sesar_2021}`, p. 450).

## Context & Mechanics
- Originally conceived in 2007 as three sequential one-off phases (2005–2008 / 2008–2013 / 2014–2020), experience proved modernisation requires a **continuous iterative cycle** (`\cite{bolic_sesar_2021}`, p. 450).
- **TRL mapping** (`\cite{sesar3ju2025masterplan}`, p. 35 fn. 40):
  - Exploratory research: TRL 0–2
  - Industrial research & validation (SESAR Solutions): TRL 3–6
  - Digital Sky Demonstrators (early movers / regulatory sandboxes): TRL 7–8
  - Deployment & Operations: industrialisation + operational roll-out (aiming to shorten TRL 0→6 from 7–10 years to ~5 years, and TRL 6→full deployment from 10–15 years to max 10 years, p. 33 Fig. 11).

## Role in MARIA
- Positions MARIA primarily at the **ANSP Deployment & Operations transition**: assessing operational risks and system dependencies before and during the local implementation of new ATM solutions and operational changes.

## Concept Relations
```mermaid
flowchart LR
    DEF["Definition<br/>(ATM Master Plan)"] --> DEV["Development<br/>(SESAR 3 JU, TRL 0–6)"]
    DEV --> DEP["Deployment<br/>(SDM, DSD TRL 7–8, CP1+)"]
    DEP --> OPS["Operations<br/>(ANSPs / NAV Portugal)"]
    OPS -->|"feedback & performance gaps"| DEF
```
