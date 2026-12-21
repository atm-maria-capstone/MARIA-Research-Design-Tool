> **Idioma**: [English (default)](README.md) | **Português**

# Toolkit de Investigação, Arquitetura e Relatórios ATM & MARIA

Workflow local de investigação académica e arquitetura empresarial ligado ao **Zotero**, construído para equipas de **Gestão de Tráfego Aéreo (ATM)** e **Serviços de Navegação Aérea (ANS)** — incubado na organização do projeto **MARIA** (*Model of ATM Reality In Action*, NAV Portugal / Instituto Superior Técnico) e preparado para evoluir para um plugin reutilizável do Antigravity para investigação, desenho, arquitetura, planeamento e construção de relatórios.

---

## 1. Arquitetura do Workflow de Investigação

Diagrama fonte: [`Architecture/Research_workflow.drawio`](Architecture/Research_workflow.drawio)

```mermaid
flowchart LR
    subgraph EXT["1. Descoberta e Recolha Bibliográfica"]
        direction TB
        GS(["Google Scholar"])
        SC(["Scopus"])
        WOS(["Web of Science"])
        BON(["b-on library"])
        FLT[/"Filter"/]
        SEL["Revistas, Artigos e<br/>Livros Selecionados"]
        CONN(("Zotero Connector<br/>(Plugin do Browser)"))
        GS & SC & WOS & BON --> FLT --> SEL --> CONN
    end

    subgraph LOCAL["2. Máquina Pessoal"]
        direction TB
        ZAPP["Zotero App<br/>(Research Drive)"]
        BIB[("Bib Docs<br/>(SQLite + PDFs)")]
        API["Zotero Local API<br/>localhost:23119/api"]
        DOCS["Reports/&lt;report&gt;/<br/>(Repo Git Overleaf Aninhado,<br/>gitignored)"]
        ZAPP --> BIB
        DOCS -->|"Upload Docs"| BIB
        ZAPP --> API
    end

    OVL(("Overleaf Cloud<br/>git.overleaf.com"))

    subgraph AGY["3. Plugin de Workspace Antigravity (.agents/plugins/maria-research)"]
        direction TB
        AGENT[/"Gemini Antigravity Pro<br/>+ Zotero &amp; Skills MCP Bridges"/]
        SKILLS["Skills:<br/>• Research SKILL (research)<br/>• Teach SKILL (teach)<br/>• Write SKILL (report-writing)<br/>• View &amp; Meta Skills (archimate, drawio-skill, research-skills)"]
        AGENT --- SKILLS
    end

    RF["Base de Conhecimento Research/<br/>(Findings, Concepts, References,<br/>Lessons, Views — Markdown + Mermaid)"]

    CONN --> ZAPP
    OVL <-->|"git pull / push<br/>(overleaf_sync.py)"| DOCS
    API -->|"MCP (11 ferramentas)"| AGENT
    DOCS <-->|"Contexto do Projeto &amp;<br/>Fase de Escrita R/W"| AGENT
    AGENT <-->|"R/W"| RF
```

### Como Funciona Cada Etapa

1. **Pesquisa e Filtragem Bibliográfica**: Pesquisa nas bases académicas (**Google Scholar**, **Scopus**, **Web of Science**, **b-on library**), filtragem dos artigos/livros relevantes e importação direta para o **Zotero** através do **Zotero Connector** no browser.
2. **Camada Local de Conhecimento e API (Máquina Pessoal)**:
   - **Zotero App (Research Drive)** armazena metadados, notas, anotações em PDF e texto completo indexado (**Bib Docs**). Documentos internos do projeto (**MARIA Docs & Reports**) podem também ser carregados no Zotero ou mantidos localmente em `Report/`.
   - **Zotero References API Service (`http://localhost:23119/api`)** expõe a biblioteca local por HTTP em `localhost` (opcionalmente complementada pelo **Better BibTeX JSON-RPC** em `http://localhost:23119/better-bibtex/json-rpc`).
   - **Project Context**: Documentos locais (`Report/`, `Architecture/`, `Research/`) e regras de workspace (`AGENTS.md`) fornecem contexto de domínio ATM/MARIA ao agente.
3. **Agente Antigravity e Camada de Skills**:
   - Liga-se ao Zotero através de um **MCP Server** em Python sem dependências externas (`tools/zotero_bridge/mcp_server.py`), com pesquisa recursiva por coleção/sub-coleções e auditoria/sincronização segura de `Bibliography.bib`.
   - **Research SKILL** (`research`): Recebe `Goal`, `Article Ref*` e `Context Annexes*` → produz **Research findings**, **Citations references**, **Reference relations**, **Explain Concepts** e **Concepts relations**.
   - **Teach SKILL** (`teach`): Recebe `Question`, `Article Ref*` e `Context Annexes*` → produz um **Summary** executivo e uma **Lesson\*** estruturada opcional.
   - **Write SKILL** (`report-writing`): Recebe `Report Section`, `Finding Ref*`, `Concept Ref*`, `Article Ref*` e `Context Annexes*` → redige/revê prosa LaTeX (quebras semânticas, anti-slop, contrato claim-evidence) e sincroniza citações verificadas no repositório Overleaf ativo em `Reports/<report-name>/`.
   - **View & Meta Skills** (`archimate`, `drawio-skill`, `research-skills`): Cria vistas ArchiMate 3.2, diagramas `.drawio` editáveis e skills curadas a partir do `skills.sh`.
4. **Repositórios Overleaf Aninhados (`Reports/`)**:
   - A pasta `Reports/` é versionada (com [`Reports/README.pt.md`](Reports/README.pt.md)), enquanto `Reports/*` está no `.gitignore` para que cada projeto Overleaf clonado em `Reports/<report-name>/` funcione como um repositório Git completamente independente sincronizado via `tools/overleaf_sync.py`.
5. **Base de Conhecimento Persistente R/W (`Research/`)**:
   - Cada achado, nota de literatura, conceito, lição e vista é guardado em Markdown + frontmatter YAML + diagramas Mermaid e catalogado em [`Research/_index.md`](Research/_index.md), evitando trabalho duplicado entre sessões e membros da equipa.

---

## 2. Requisitos para o Workflow Funcionar

### Pré-requisitos de Software
| Requisito | Versão / Papel | Notas |
| :--- | :--- | :--- |
| **Zotero Desktop** | **v7.0+** (tem de estar aberto durante o uso) | Disponibiliza a Local API nativa em `localhost:23119/api`. |
| **Zotero Connector** | Extensão de browser | Captura artigos e PDFs do Google Scholar, Scopus, WoS e b-on. |
| **Python** | **3.10+** | **Sem dependências externas** (apenas biblioteca standard do Python). |
| **Antigravity** | Suporte a Plugins de Workspace + MCP | Descobre automaticamente `.agents/plugins/maria-research/`. |
| **Better BibTeX for Zotero** *(opcional)* | Plugin Zotero | Garante *citation keys* determinísticas e leitura dos itens selecionados (`zotero_get_selected`). Sem ele, usa automaticamente o exportador BibTeX nativo do Zotero. |
| **draw.io / Obsidian** *(opcional)* | Editores de diagramas e notas | Recomendados para editar `.drawio` e navegar o grafo `Research/`. |

### Configuração Obrigatória no Zotero
1. Abrir o **Zotero 7+ Desktop** (mantê-lo aberto sempre que os agentes consultarem referências).
2. Ir a **Settings / Preferences → Advanced** e ativar:
   > **"Allow other applications on this computer to communicate with Zotero"**
   *(Sem esta opção, `localhost:23119/api` devolve `403 Forbidden`.)*
3. Garantir que os PDFs estão indexados para permitir leitura via `zotero_get_fulltext` (se um PDF não devolver texto, clicar com o botão direito no item no Zotero → **Reindex Item**).
4. *(Dica)* Evitar PDFs soltos sem item-pai no Zotero: clicar com o botão direito no PDF → **Create Parent Item** para que a exportação BibTeX inclua autores, ano, título e DOI completos.

---

## 3. Arranque Rápido (Onboarding de Membros da Equipa)

O repositório separa **ficheiros partilhados da equipa** (versionados no Git) de **ficheiros pessoais/locais** (excluídos no [`.gitignore`](.gitignore)).

### Passo 1 — Executar a configuração local e clonar o relatório Overleaf
A partir da raiz do repositório:
```powershell
python tools/zotero_bridge/setup_local.py --collection "Nome da Tua Coleção" --report-dir Reports/PIC_report
```
Isto gera automaticamente dois ficheiros **ignorados pelo Git**, adaptados à tua máquina:
- `research.config.local.json` — sobrepõe [`research.config.default.json`](research.config.default.json) com a tua coleção default do Zotero (recursiva nas sub-coleções), pasta do relatório ativo e credenciais/URL do Overleaf Git.
- `.agents/plugins/maria-research/mcp_config.json` — configura os servidores MCP do Antigravity com o caminho exato do repositório na tua máquina (modelo em [`.agents/plugins/maria-research/mcp_config.example.json`](.agents/plugins/maria-research/mcp_config.example.json)).

De seguida, clona o teu projeto Overleaf como repositório Git aninhado independente em `Reports/` (ver [`Reports/README.pt.md`](Reports/README.pt.md)):
```powershell
python tools/overleaf_sync.py clone --name PIC_report
```

### Passo 2 — Verificar a ligação
```powershell
python -m tools.zotero_bridge.cli status
```
A saída confirma `"connected": true` em `zotero_local_api`, lista os ficheiros de configuração carregados (`research.config.default.json`, `research.config.local.json`) e mostra a coleção default resolvida e o número de sub-coleções.

### Passo 3 — Usar as Skills no Antigravity
Abre o repositório no Antigravity (recarrega os servidores MCP se necessário após correr `setup_local.py`) e experimenta:
- **Research**: `"Skill: Research — Goal: O que é o European ATM Master Plan e como deve ser usado?"`
- **Teach**: `"Skill: Teach — Question: Explica a diferença entre o EATMA e o ATM Master Plan com um exemplo do MARIA."`
- **Vistas de Arquitetura**: `"Usa archimate e drawio-skill para criar uma Layered View do MARIA alinhada com o modelo SOA do SESAR."`
- **Auditoria de Citações**: `"Corre bib_audit_latex no meu relatório e mostra o preview de sincronização BibTeX a partir do Zotero."`

---

## 4. Estrutura do Repositório

```text
.
├── README.md                          # Guia do projeto e workflow (Inglês — default)
├── README.pt.md                       # Guia do projeto e workflow (Português)
├── .gitignore                         # Exclui relatórios pessoais, configs locais e caches
├── research.config.default.json       # Defaults partilhados da equipa (no Git)
├── research.config.local.json         # (gitignored) Overrides pessoais de Zotero e relatório
├── Architecture/
│   ├── Research_workflow.drawio       # Diagrama editável do workflow
│   └── research_workflow.png          # Pré-visualização exportada
├── .agents/plugins/maria-research/    # Plugin de Workspace Antigravity
│   ├── plugin.json                    # Manifesto do plugin
│   ├── mcp_config.example.json        # Modelo portável do MCP (no Git)
│   ├── mcp_config.json                # (gitignored) Config MCP da máquina local
│   ├── rules/AGENTS.md                # Contexto ATM/MARIA e regras de integridade bibliográfica
│   └── skills/                        # research, teach, report-writing, archimate, drawio-skill, research-skills
├── tools/
│   ├── zotero_bridge/                 # MCP Server e CLI em Python puro (Zotero 7 + BBT + BibTeX)
│   ├── research_skills/               # Curador skills.sh (quarentena, auditoria, comparação, validação) MCP & CLI
│   └── overleaf_sync.py               # Gestor seguro de repos Git Overleaf aninhados em Reports/
├── Research/                          # Base de conhecimento partilhada R/W (Markdown + YAML + Mermaid)
│   ├── README.md / README.pt.md       # Convenções da base de conhecimento
│   ├── _index.md                      # Índice vivo de findings, refs, conceitos, lições e vistas
│   ├── Findings/ Concepts/ References/ Lessons/ Views/ templates/
│   └── Personal/                      # (gitignored) Notas pessoais privadas
└── Reports/                           # Pasta versionada (apenas READMEs); repos de relatórios ignorados
    ├── README.md / README.pt.md       # Guia de repositórios Git Overleaf aninhados
    └── <report-name>/                 # (gitignored) Repositório Git Overleaf independente
```

---

## 5. Documentação Adicional
- **Relatórios e Overleaf Git**: [`Reports/README.md`](Reports/README.md) | [`Reports/README.pt.md`](Reports/README.pt.md)
- **Base de Conhecimento (`Research/`)**: [`Research/README.md`](Research/README.md) | [`Research/README.pt.md`](Research/README.pt.md)
- **Zotero Bridge, MCP e CLI**: [`tools/zotero_bridge/README.md`](tools/zotero_bridge/README.md) | [`tools/zotero_bridge/README.pt.md`](tools/zotero_bridge/README.pt.md)
- **Curador de Skills (`skills.sh`)**: [`tools/research_skills/README.md`](tools/research_skills/README.md) | [`tools/research_skills/README.pt.md`](tools/research_skills/README.pt.md)
