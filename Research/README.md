> **Language**: **English (default)** | [Português](README.pt.md)

# ATM & MARIA Research Knowledge Base

A persistent, version-controlled (**R/W**) research, architecture, planning, and reporting knowledge base for **Air Traffic Management (ATM)** and **Air Navigation Services (ANS)** initiatives — incubated within the **MARIA** (*Model of ATM Reality In Action*) project organization and designed to be shared across team members and evolved into a reusable ATM engineering & research plugin.

All knowledge artifacts are stored as plain **Markdown + YAML frontmatter + Mermaid diagrams**, ensuring seamless compatibility with **Git**, **VS Code / Antigravity**, and **Obsidian**, and connected directly to each team member's local **Zotero 7+** reference library (`localhost:23119/api`).

---

## 1. Repository & Knowledge Base Structure

```text
Research/
├── README.md          # Default documentation (English)
├── README.pt.md       # Documentação em Português
├── _index.md          # Living catalog (automatically updated by the Skills)
├── Findings/          # Outputs from the Research SKILL (evidence, citations, relations)
├── Concepts/          # Domain & architectural concept definitions and ontologies
├── References/        # Literature notes mapped 1:1 to Zotero keys / citekeys
├── Lessons/           # Structured summaries & pedagogical lessons from the Teach SKILL
├── Views/             # ArchiMate 3.2 viewpoints, .drawio diagrams, and visual exports
├── templates/         # Standard YAML + Markdown templates used by agents and authors
└── Personal/          # (gitignored) Optional private scratchpad for local notes
```

### Naming Conventions
- **Findings**: `YYYY-MM-DD-<short-topic>.md`
- **References**: `<citekey>.md` (or `<zotero_key>.md` before assigning a citekey)
- **Concepts**: `<concept-in-kebab-case>.md`
- **Lessons**: `YYYY-MM-DD-<short-topic>.md`
- **Views**: `<view-in-kebab-case>.md` (+ optional `<view-in-kebab-case>.drawio`)

---

## 2. Team Onboarding & Local Configuration

Shared team defaults live in [`research.config.default.json`](../research.config.default.json) (tracked in Git). Personal settings — such as your own Zotero default collection, local report path, and machine-specific MCP path — stay strictly local and are excluded by [`.gitignore`](../.gitignore).

### Quick Setup (1 minute)
1. **Enable Zotero 7+ Local API**:
   - Open Zotero Desktop → **Settings / Preferences → Advanced** → enable **"Allow other applications on this computer to communicate with Zotero"**.
   - *(Optional)* Install **Better BibTeX** for deterministic citation keys and live selection sync (`zotero_get_selected`).
2. **Generate your local (gitignored) config & MCP file**:
   ```powershell
   python tools/zotero_bridge/setup_local.py --collection "Your Zotero Collection" --report-dir Report
   ```
   This creates:
   - `research.config.local.json` *(gitignored)* — overrides `research.config.default.json` with your Zotero collection and report/BibTeX paths.
   - `.agents/plugins/maria-research/mcp_config.json` *(gitignored)* — wires the local Antigravity MCP server to your machine's exact repository path.
3. **Verify connectivity**:
   ```powershell
   python -m tools.zotero_bridge.cli status
   ```

> See [`tools/zotero_bridge/README.md`](../tools/zotero_bridge/README.md) for full CLI, MCP, and Better BibTeX details.

---

## 3. Privacy & Shared vs. Personal Files

| Scope | Tracked in Git? | Examples |
| :--- | :---: | :--- |
| **Shared Team Plugin & Workflow** | Yes | `.agents/plugins/maria-research/` (except `mcp_config.json`), `tools/zotero_bridge/`, `Architecture/`, `research.config.default.json` |
| **Shared ATM/MARIA Knowledge Base** | Yes | `Research/_index.md`, `Research/Findings/`, `Research/Concepts/`, `Research/References/`, `Research/Views/`, `Research/templates/` |
| **Personal Config & Local Reports** | No (`.gitignore`) | `research.config.local.json`, `.agents/plugins/*/mcp_config.json`, `Report/`, `PIC_report/`, `Research/Personal/`, `*.personal.md`, `.obsidian/` |

---

## 4. Available Agent Skills

This repository ships an Antigravity workspace plugin (`.agents/plugins/maria-research/`) supporting the full ATM research → architecture → planning → reporting cycle:

1. **`research` (`Research SKILL`)** — Grounded literature analysis connected to Zotero (default collection + recursive subcollections):
   - *Inputs*: `Goal`, `Article Ref*`, `Context Annexes*`
   - *Outputs*: Research findings, verified citations (`\cite{...}` + BibTeX sync preview), reference relation graphs, concept explanations, and concept relation maps — persisted (R/W) into `Research/`.
   - *Example*: `"Skill: Research — Goal: Compare European ATM Master Plan SDOs with ICAO GANP; Context: Report/Sections/2-Background.tex."`
2. **`teach` (`Teach SKILL`)** — Pedagogical synthesis & deep conceptual explanations grounded in Zotero sources and ATM/MARIA context:
   - *Inputs*: `Question`, `Article Ref*`, `Context Annexes*`
   - *Outputs*: Concise executive `Summary` + optional structured `Lesson*` with ATM examples and self-check questions.
3. **`archimate` (`View Skill`)** — ArchiMate 3.2 enterprise architecture viewpoints tailored to ATM/ANS (Motivation, Strategy, Business, Application, Technology, Implementation) with Markdown specifications, Mermaid previews, and `.drawio` exports.
4. **`drawio-skill` (`View Skill`)** — Authoring, refactoring, and XML validation of clean, Git-diffable `.drawio` diagrams for workflows, system architectures, data models, and planning roadmaps.
