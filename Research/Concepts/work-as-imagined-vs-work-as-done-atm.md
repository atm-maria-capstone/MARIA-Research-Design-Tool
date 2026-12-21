---
type: concept-note
concept: "Work-as-Imagined vs. Work-as-Done in ATM Modelling"
slug: "work-as-imagined-vs-work-as-done-atm"
domain: "ATM | Safety Engineering | Enterprise Architecture"
status: stable
sources:
  - "santos2017"
  - "decaires2026"
  - "sesar3ju2025masterplan"
related_concepts:
  - "european-atm-master-plan"
  - "atm-service-oriented-delivery-model"
date_updated: 2026-12-21
tags:
  - maria
  - concept
  - safety
  - eatma
---

# Work-as-Imagined vs. Work-as-Done in ATM Modelling

## Concise Definition
> The analytical distinction (originating from Resilience Engineering, Hollnagel 2012, applied to ATM by `\cite{santos2017}`) between **Work-as-Imagined** — normative, target, or procedural descriptions of how ATM is supposed or projected to operate (e.g., OATA, SESAR EATMA, ATM Master Plan, NASEA) — and **Work-as-Done** — the empirical, everyday operational practices, information exchanges, and human-technical couplings actually performed by front-line ANSP staff (captured by **MARIA**) (`\cite{santos2017}`, pp. 5–6, 20; `\cite{decaires2026}`, pp. 14–16).

## Context & Mechanics
- **Work-as-Imagined models (SESAR Master Plan / EATMA / OATA / NASEA)** excel at pan-European or national strategic planning, R&D coordination, interoperability standards, and target capability roadmaps.
- **Work-as-Done models (MARIA)** capture implicit operational dependencies discovered through specialist interviews, Template Analysis, SADT modelling, and normal-operations observations — revealing links missing from formal procedures (such as centralized services unknown to local ATC towers, `\cite{santos2017}`, p. 18).
- Safety assessments of operational changes under EU ATM regulations require knowing the actual baseline system (*work as done*) before predicting change impacts.

## Role in MARIA
- Explains why MARIA did not copy EATMA or derive directly from the ATM Master Plan, and why MARIA and the European ATM Master Plan are **complementary layers** rather than substitutes: the Master Plan defines *what Europe plans to deploy*, while MARIA models *how an ANSP actually operates today* so proposed changes can be risk-assessed safely.

## Concept Relations
```mermaid
flowchart LR
    WAI["Work-as-Imagined<br/>(ATM Master Plan & EATMA)"] -.->|"defines target changes for"| WAD["Work-as-Done<br/>(MARIA Functional Model)"]
    WAD -->|"enables local hazard &<br/>change-impact analysis"| ANSP["ANSP Safety Assessment<br/>(NAV Portugal)"]
```
