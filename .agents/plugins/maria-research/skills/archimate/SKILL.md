---
name: archimate
description: >-
  Design, validate, and document ArchiMate 3.2 enterprise architecture
  viewpoints for MARIA (Air Traffic Management / Air Navigation Services) and
  export them as structured Markdown specifications, Mermaid previews, or
  editable .drawio diagrams. Use when modeling ATM/ANS layers, MARIA
  architectural views, motivation/business/application/technology mappings, or
  evaluating ArchiMate conformance.
---

# ArchiMate 3.2 View Skill (MARIA / ATM Context)

Guides the creation of conformant **ArchiMate 3.2** viewpoints tailored to **MARIA** (*Model of ATM Reality In Action* — NAV Portugal / IST).

## ArchiMate 3.2 Layer & Color Reference

| Layer | Core Elements | Standard Fill | Border |
| :--- | :--- | :--- | :--- |
| **Motivation** | Stakeholder, Driver, Assessment, Goal, Outcome, Principle, Requirement, Constraint | `#CCCCFF` | `#6666CC` |
| **Strategy** | Resource, Capability, Value Stream, Course of Action | `#F5DEAA` | `#B8943A` |
| **Business** | Business Actor, Role, Collaboration, Interface, Process, Function, Interaction, Event, Service, Object | `#FFFFB5` | `#B8B84A` |
| **Application** | Application Component, Collaboration, Interface, Function, Interaction, Process, Event, Service, Data Object | `#B5FFFF` | `#4AA3A3` |
| **Technology & Physical** | Node, Device, System Software, Technology Collaboration/Interface/Service/Function, Path, Communication Network, Artifact | `#C9E7B7` | `#5F9E4A` |
| **Implementation & Migration** | Work Package, Deliverable, Implementation Event, Plateau, Gap | `#FFE0E0` / `#E0FFE0` | `#B86B6B` |

## MARIA / ATM Mapping Cheat Sheet
Use these consistent mappings when modeling ATM/ANS and MARIA views unless a specific paper defines an alternative (always cite the source!):
- **Motivation**:
  - *Stakeholders*: NAV Portugal, ANAC, EASA, EUROCONTROL, ICAO, Airspace Users, ATCOs, Safety Managers.
  - *Drivers / Goals*: Safety, Capacity, Cost-Efficiency, Environmental Sustainability (Single European Sky / Reg. (EU) 2024/2803).
  - *Requirements / Constraints*: ICAO SARPs (Annex 10, Annex 11), EU ATM regulations, high-assurance operational risk assessment.
- **Business (ATM / ANS Operational Reality)**:
  - *Business Functions*: ATM (ATFM, ASM, ATS), CNS, MET, AIS, SAR.
  - *Business Services*: Aerodrome/Approach/Area ATC, Flight Information Service (FIS), Alerting Service, Operational Risk Assessment.
  - *Business Objects*: Flight Plan, Airspace Sector Configuration, NOTAM, Operational Change Proposal, Safety Case.
- **Application (MARIA System)**:
  - *Application Components*: MARIA Functional Model Repository, MARIA Data Model Service, Operational Flow Simulation Engine, Operations Analysis Visual Interface (OAVI / LORIVA), Model Versioning Service (ACS), GenAI View Assistant.
  - *Data Objects*: MARIA Model Instance, Object Identifier (OID), Dependency Graph, Simulation Scenario, Risk Indicator KPI.
- **Technology**:
  - *Nodes / System Software*: Relational / Graph DB, Simulation Runtime, Web Visualization Host, CNS Infrastructure (Radar, VHF, ADS-B, Datalink) when modeling operational ATM tech dependencies.

## Valid Relationship Semantics (Avoid Modeling Errors)
- **Structural**:
  - `Composition` (filled diamond): strong whole-part ownership (e.g., ATM *composed of* ATFM, ASM, ATS).
  - `Aggregation` (open diamond): loose grouping.
  - `Assignment` (filled dot → arrow): active structure performs behavior (e.g., ATCO *assigned to* Separation Control Process; Application Component *assigned to* Application Function).
  - `Realization` (dashed line, hollow triangle): concrete entity realizes abstract service/goal/object (e.g., Application Service *realizes* Business Process/Requirement; Data Object *realizes* Business Object).
- **Dependency**:
  - `Serving` (solid line, open arrow): service/component serves a higher layer or consumer (e.g., Application Service *serves* Business Process; Technology Service *serves* Application Component).
  - `Access` (dotted line): behavior reads/writes passive object (e.g., Simulation Function *accesses [read/write]* Model Instance Data Object).
  - `Influence` (dashed line, open arrow, optional `+/-`): element influences a Motivation element (Goal/Driver).
- **Dynamic**:
  - `Triggering` (solid line, filled triangle): temporal/causal sequence between behaviors or events.
  - `Flow` (dashed line, filled triangle): exchange of information, value, or data between behaviors/components.
- **Common Pitfall**: Do NOT connect a Business Actor directly to an Application Component with `Serving` — route via **Application Interface / Application Service → Business Process / Business Role**.

## Deliverables for an ArchiMate View Request
1. **Viewpoint Header**: Name, ArchiMate 3.2 Viewpoint type (e.g., *Layered*, *Application Cooperation*, *Motivation*, *Goal Realization*, *Technology Usage*), Target Stakeholders, Concerns addressed, and Grounding References (`\cite{...}` from Zotero if applicable).
2. **Element & Relationship Tables**: Explicit table of every element (Name, Layer, ArchiMate Type, MARIA Description) and every relationship (Source, Relation Type, Target, Rationale).
3. **Visual Representation**:
   - **Mermaid Preview**: Layer-grouped `flowchart TB` with ArchiMate layer colors (`classDef`) for instant Markdown/Git readability.
   - **Editable `.drawio` Diagram** *(when requested or saved to `Research/Views/`)*: Follow `drawio-skill` rules and use draw.io's native ArchiMate 3 styles (`shape=mxgraph.archimate3.application;appType=...` or clean color-coded rounded/square boxes with `«ElementType»` stereotypes) and validate the XML!
4. **Persistence**: Save viewpoints in `Research/Views/<view-slug>.md` (and optional `<view-slug>.drawio`) and update `Research/_index.md`.
