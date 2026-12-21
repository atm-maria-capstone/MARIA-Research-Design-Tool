---
type: concept-note
concept: "Service-Oriented ATM Delivery Model (SOA)"
slug: "atm-service-oriented-delivery-model"
domain: "ATM | Enterprise Architecture | Data Engineering"
status: stable
sources:
  - "sesar3ju2025masterplan"
  - "bolic_sesar_2021"
  - "muehlhausen_sesar_2006"
related_concepts:
  - "european-atm-master-plan"
date_updated: 2026-12-21
tags:
  - maria
  - concept
  - sesar
  - architecture
  - soa
---

# Service-Oriented ATM Delivery Model (SOA)

## Concise Definition
> A data-driven, cloud-based **service-oriented architecture (SOA)** model promoted by the 2025 European ATM Master Plan (SDO 8) that replaces monolithic, on-premise ANSP hardware upgrades (every 10–20 years) with composable, multi-vendor services exposed through open APIs and SWIM, structured across three enterprise layers: **Business**, **Services**, and **Infrastructure** (`\cite{sesar3ju2025masterplan}`, Sec. 3.4 pp. 22–25, Figs. 4–5; `\cite{bolic_sesar_2021}`, pp. 450–451).

## Context & Mechanics
- **Decoupling**: Separates ATM information/data provision (ATM Data Service Providers — ADSPs) from physical ATSU hardware, enabling **Virtual Centres**, remote towers, dynamic capacity scaling, and location-independent resilience (`\cite{bolic_sesar_2021}`, p. 451; `\cite{sesar3ju2025masterplan}`, pp. 23–25).
- **Three Target Enterprise Architecture Layers** (`\cite{sesar3ju2025masterplan}`, pp. 24–25, Fig. 5):
  1. **Business Layer**: Goals, processes, functions, and organisational roles across ATSPs, AUs, NM, airports, military, and U-space/IAM actors.
  2. **Services Layer**: End-user services, Core ATM/U-space services, Information Management services (flight/flow, AIM, MET, environment), and Support/Utility services (CNS, SWIM, cloud/IT).
  3. **Infrastructure Layer**: Ground/airborne systems, sensors, PENS/network infrastructure, and private/public/hybrid cloud (IaaS/PaaS/SaaS/BaaS).
- **Regulatory benefit**: Enables EASA to certify or update individual services rather than re-certifying monolithic ATM systems (`\cite{sesar3ju2025masterplan}`, p. 22).

## Role in MARIA
- Directly aligns with **ArchiMate's Business / Application (Services) / Technology (Infrastructure)** layering and reinforces MARIA's evolution toward an objectified data model where services, functions, data flows, and physical assets are explicitly separated and traceable.

## Concept Relations
```mermaid
flowchart TD
    BIZ["Business Layer<br/>(ANSPs, AUs, NM, Airports, U-space)"]
    SVC["Services Layer<br/>(End-User, Core ATM, Info Mgmt, Support/SWIM)"]
    INF["Infrastructure Layer<br/>(Cloud, On-Prem, CNS, PENS, Sensors)"]
    INF -->|"serves"| SVC
    SVC -->|"serves"| BIZ
    SVC -.->|"maps to ArchiMate & MARIA Data Model"| MARIA["MARIA Architectural Views"]
```
