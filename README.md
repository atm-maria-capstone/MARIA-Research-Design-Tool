> **Language**: **English (default)** | [Português](README.pt.md)

# ATM & MARIA Research, Architecture & Reporting Toolkit

A local-first, Zotero-connected AI research and enterprise architecture workflow built for **Air Traffic Management (ATM)** and **Air Navigation Services (ANS)** teams — incubated in the **MARIA** (*Model of ATM Reality In Action*, NAV Portugal / Instituto Superior Técnico) organization and designed to evolve into a reusable Antigravity plugin for research, architectural modeling, planning, and technical/academic reporting.

---

## 1. Research Workflow Architecture

Source diagram: [`Architecture/Research_workflow.drawio`](Architecture/Research_workflow.drawio)

```mermaid
flowchart LR
    subgraph EXT["1. Literature Discovery & Ingestion"]
        direction TB
        GS(["Google Scholar"])
        SC(["Scopus"])
        WOS(["Web of Science"])
        BON(["b-on library"])
        FLT[/"Filter"/]
        SEL["Selected Journals,<br/>Articles, Books"]
        CONN(("Zotero Connector<br/>(Browser Plugin)"))
        GS & SC & WOS & BON --> FLT --> SEL --> CONN
    end

    subgraph LOCAL["2. Personal Machine"]
        direction TB
        ZAPP["Zotero App<br/>(Research Drive)"]
        BIB[("Bib Docs<br/>(SQLite + PDFs)")]
        API["Zotero Local API<br/>localhost:23119/api"]
        DOCS["MARIA Docs & Reports<br/>(Local, gitignored)"]
        ZAPP --> BIB
        DOCS -->|"Upload Docs"| BIB
        ZAPP --> API
    end

    subgraph AGY["3. Antigravity Workspace Plugin (.agents/plugins/maria-research)"]
        direction TB
        AGENT[/"Gemini Antigravity Pro<br/>+ Zotero MCP Bridge"/]
        SKILLS["Skills:<br/>• Research SKILL<br/>• Teach SKILL<br/>• View Skills (archimate, drawio-skill)"]
        AGENT --- SKILLS
    end

    RF["Research/ Knowledge Base<br/>(Findings, Concepts, References,<br/>Lessons, Views — Markdown + Mermaid)"]

    CONN --> ZAPP
    API -->|"MCP (11 tools)"| AGENT
    DOCS -->|"Project Context"| AGENT
    AGENT <-->|"R/W"| RF
```

### How Each Stage Works

1. **Literature Discovery & Filtering**: Researchers query academic indexes (**Google Scholar**, **Scopus**, **Web of Science**, **b-on library**), filter relevant journals/articles/books, and save them into **Zotero** via the **Zotero Connector** browser extension.
2. **Local Knowledge & API Layer (Personal Machine)**:
   - **Zotero App (Research Drive)** stores citations, notes, PDF annotations, and indexed full text (**Bib Docs**). Internal/project documents (**MARIA Docs & Reports**) can also be uploaded into Zotero or kept locally in `Report/`.
   - **Zotero References API Service (`http://localhost:23119/api`)** exposes your local library over HTTP on localhost (optionally enhanced by **Better BibTeX JSON-RPC** at `http://localhost:23119/better-bibtex/json-rpc`).
   - **Project Context**: Local project documents (`Report/`, `Architecture/`, `Research/`) and workspace rules (`AGENTS.md`) ground the agent in ATM/MARIA domain context.
3. **Antigravity Agent & Skills Layer**:
   - Connects to Zotero through a zero-dependency Python **MCP Server** (`tools/zotero_bridge/mcp_server.py`) with recursive collection/subcollection search and safe LaTeX `Bibliography.bib` auditing & sync.
   - **Research SKILL** (`research`): Takes `Goal`, `Article Ref*`, and `Context Annexes*` → produces **Research findings**, **Citations references**, **Reference relations**, **Explain Concepts**, and **Concepts relations**.
   - **Teach SKILL** (`teach`): Takes `Question`, `Article Ref*`, and `Context Annexes*` → produces an executive **Summary** and an optional structured **Lesson\***.
   - **View Skills** (`archimate`, `drawio-skill`): Generates ArchiMate 3.2 viewpoints and editable `.drawio` diagrams.
4. **Persistent R/W Knowledge Base (`Research/`)**:
   - Every finding, literature note, concept note, lesson, and view is persisted in Markdown + YAML frontmatter + Mermaid diagrams and indexed in [`Research/_index.md`](Research/_index.md), avoiding duplicated effort across sessions and team members.

---

## 2. Requirements for the Workflow to Work

### Software Prerequisites
| Requirement | Minimum / Role | Notes |
| :--- | :--- | :--- |
| **Zotero Desktop** | **v7.0+** (must be running during use) | Provides the built-in Local API on `localhost:23119/api`. |
| **Zotero Connector** | Browser extension | Captures papers & PDFs from Google Scholar, Scopus, WoS, b-on. |
| **Python** | **3.10+** | **Zero external packages required** (pure Python standard library). |
| **Antigravity** | Workspace plugin + MCP support | Automatically loads `.agents/plugins/maria-research/`. |
| **Better BibTeX for Zotero** *(optional)* | Zotero plugin | Adds deterministic citation keys and live UI selection (`zotero_get_selected`). Without it, Zotero's built-in BibTeX exporter is used automatically. |
| **draw.io / Obsidian** *(optional)* | Diagram & Markdown viewers | Recommended for editing `.drawio` files and navigating `Research/` links. |

### Mandatory Zotero Settings
1. Open **Zotero 7+ Desktop** (keep it running whenever agents query references).
2. Go to **Settings / Preferences → Advanced** and check:
   > **"Allow other applications on this computer to communicate with Zotero"**
   *(Without this, `localhost:23119/api` returns `403 Forbidden`.)*
3. Ensure PDF attachments are text-indexed so `zotero_get_fulltext` can read them (if a PDF returns no full text, right-click the item in Zotero → **Reindex Item**).
4. *(Tip)* Avoid standalone PDF attachments without parent metadata: right-click standalone PDFs in Zotero → **Create Parent Item** so BibTeX export produces complete entries.

---

## 3. Quick Setup (Team Member Onboarding)

This repository separates **shared team files** (committed in Git) from **personal/local files** (excluded via [`.gitignore`](.gitignore)).

### Step 1 — Run the one-command local setup
From the repository root, run:
```powershell
python tools/zotero_bridge/setup_local.py --collection "Your Zotero Collection" --report-dir Report
```
This automatically generates two **gitignored** files tailored to your machine:
- `research.config.local.json` — overrides [`research.config.default.json`](research.config.default.json) with your default Zotero collection (recursive across subcollections) and local report/BibTeX paths.
- `.agents/plugins/maria-research/mcp_config.json` — configures the Antigravity MCP server using your machine's exact repository path (template: [`.agents/plugins/maria-research/mcp_config.example.json`](.agents/plugins/maria-research/mcp_config.example.json)).

### Step 2 — Verify connectivity
```powershell
python -m tools.zotero_bridge.cli status
```
Expected output confirms `"connected": true` for `zotero_local_api`, shows your loaded config files (`research.config.default.json`, `research.config.local.json`), and resolves your default collection and subcollection count.

### Step 3 — Start using the Skills in Antigravity
Open the repository in Antigravity (reload MCP servers if needed after running `setup_local.py`) and try:
- **Research**: `"Skill: Research — Goal: What is the European ATM Master Plan and how is it intended to be used?"`
- **Teach**: `"Skill: Teach — Question: Explain the difference between EATMA and the ATM Master Plan with a MARIA example."`
- **Architecture Views**: `"Use the archimate and drawio-skill to create a Layered View of MARIA aligned with SESAR's SOA model."`
- **Citation Audit**: `"Run bib_audit_latex on my report and preview BibTeX sync from Zotero for missing keys."`

---

## 4. Repository Structure

```text
.
├── README.md                          # Project & workflow guide (English — default)
├── README.pt.md                       # Guia do projeto e workflow (Português)
├── .gitignore                         # Excludes personal reports, local configs, and caches
├── research.config.default.json       # Shared team defaults (tracked in Git)
├── research.config.local.json         # (gitignored) Personal Zotero & report overrides
├── Architecture/
│   ├── Research_workflow.drawio       # Editable workflow diagram
│   └── research_workflow.png          # Exported preview image
├── .agents/plugins/maria-research/    # Antigravity Workspace Plugin
│   ├── plugin.json                    # Plugin manifest
│   ├── mcp_config.example.json        # Portable MCP template (tracked)
│   ├── mcp_config.json                # (gitignored) Local machine MCP config
│   ├── rules/AGENTS.md                # ATM/MARIA domain context & citation integrity rules
│   └── skills/                        # research, teach, report-writing, archimate, drawio-skill, research-skills
├── tools/
│   ├── zotero_bridge/                 # Pure-Python Zotero 7 + BBT + BibTeX MCP server & CLI
│   └── research_skills/               # skills.sh curator (quarantine, audit, compare, validate) MCP & CLI
├── Research/                          # Shared R/W knowledge base (Markdown + YAML + Mermaid)
│   ├── README.md / README.pt.md       # Knowledge base conventions
│   ├── _index.md                      # Living index of findings, refs, concepts, lessons, views
│   ├── Findings/ Concepts/ References/ Lessons/ Views/ templates/
│   └── Personal/                      # (gitignored) Private scratchpad
└── Report/                            # (gitignored) Personal LaTeX report & Bibliography.bib
```

---

## 5. Further Documentation
- **Research Knowledge Base**: [`Research/README.md`](Research/README.md) | [`Research/README.pt.md`](Research/README.pt.md)
- **Zotero Bridge, MCP & CLI**: [`tools/zotero_bridge/README.md`](tools/zotero_bridge/README.md) | [`tools/zotero_bridge/README.pt.md`](tools/zotero_bridge/README.pt.md)
- **Research Skills Curator (`skills.sh`)**: [`tools/research_skills/README.md`](tools/research_skills/README.md) | [`tools/research_skills/README.pt.md`](tools/research_skills/README.pt.md)
