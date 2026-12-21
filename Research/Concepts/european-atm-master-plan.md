---
type: concept-note
concept: "European ATM Master Plan"
slug: "european-atm-master-plan"
domain: "ATM | Enterprise Architecture | Regulatory & Strategic Planning"
status: stable
sources:
  - "sesar3ju2025masterplan"
  - "bolic_sesar_2021"
  - "muehlhausen_sesar_2006"
  - "eatm_portal"
related_concepts:
  - "atm-innovation-cycle"
  - "atm-service-oriented-delivery-model"
date_updated: 2026-12-21
tags:
  - maria
  - concept
  - sesar
---

# European ATM Master Plan

## Concise Definition
> The commonly agreed **strategic planning tool and modernisation roadmap** for European Air Traffic Management under the Single European Sky (SES), maintained by the **SESAR 3 Joint Undertaking** across the ECAC area to define the **Digital European Sky** vision (2045), deployment priorities (**10 SDOs** by 2035), and development priorities (**12 Phase D DPs**) (`\cite{sesar3ju2025masterplan}`, pp. 7, 14–16; `\cite{bolic_sesar_2021}`, pp. 449–450).

## Context & Mechanics
- **Multi-view digital artefact**: Published on the **eATM Portal** (`atmmasterplan.eu`) across three linked layers — *Executive Overview*, *R&D View* (linked to EATMA Data Objects), and *Implementation View* (`\cite{eatm_portal}`).
- **Intended operational uses**:
  1. Executive steering ("why act now", "what", "by when") for public and private ATM decision-makers.
  2. Directing Horizon Europe R&D calls managed by SESAR 3 JU.
  3. Selecting mature SESAR Solutions (TRL 6+) for synchronised deployment via **Common Projects** (SESAR Deployment Manager + CEF funding).
  4. Aligning ANSP investment plans with the SES Performance and Charging Scheme (RP4+).
  5. Feeding regulatory and safety planning (EASA EPAS, EUROCONTROL Network Strategy Plan, EUROCAE standardisation, ICAO GANP mapping).
  6. Annual progress monitoring to the SESAR 3 JU Governing Board.

## Terminology & Disambiguation
- **Master Plan vs. EATMA**: The *Master Plan* is the strategic roadmap and prioritisation/governance instrument (vision, SDOs, DPs, timelines, business cases); *EATMA* (European ATM Architecture) is the underlying enterprise architecture model describing operational, service, and system artefacts that the Master Plan changes (`\cite{eatm_portal}`, `\cite{sesarSolutionsCatalogue}`).
- **Master Plan vs. Common Projects (e.g., CP1)**: The *Master Plan* sets the broad, agreed modernisation roadmap; *Common Projects* (e.g., Reg. (EU) 2021/116) are legally binding EU implementing regulations mandating synchronised deployment of selected Essential Operational Changes (EOCs) from the Master Plan (`\cite{bolic_sesar_2021}`, p. 450; `\cite{sesar3ju2025masterplan}`, p. 34).

## Role in MARIA
- Sets the European modernisation context in `PIC_report/Sections/2-Background.tex` (`\subsubsection{European ATM Master Plan}`).
- Motivates why NAV Portugal needs MARIA: translating high-level European SDOs and SOA shifts into local operational impact and risk analysis across ATC functions, procedures, and infrastructure.

## Concept Relations
```mermaid
flowchart LR
    MP["European ATM Master Plan"] -->|"drives"| IC["ATM Innovation Cycle"]
    MP -->|"defines Target EA"| SOA["Service-Oriented ATM Delivery Model"]
    MP -->|"linked digitally to"| EATMA["EATMA (eATM Portal)"]
    MP -->|"contextualises ANSP change risk in"| MARIA["MARIA (NAV Portugal)"]
```
