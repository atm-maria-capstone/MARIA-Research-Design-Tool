> **Idioma**: [English (default)](README.md) | **Português**

# Base de Conhecimento de Investigação ATM & MARIA

Base de conhecimento persistente e versionada (**R/W**) para investigação, arquitetura, desenho, planeamento e construção de relatórios na área de **Gestão de Tráfego Aéreo (ATM)** e **Serviços de Navegação Aérea (ANS)** — incubada na organização do projeto **MARIA** (*Model of ATM Reality In Action*) e preparada para utilização por toda a equipa e futura evolução para um plugin reutilizável de engenharia e investigação ATM.

Todos os artefactos são armazenados em **Markdown + frontmatter YAML + diagramas Mermaid**, garantindo compatibilidade direta com **Git**, **VS Code / Antigravity** e **Obsidian**, ligados à biblioteca local **Zotero 7+** de cada membro da equipa (`localhost:23119/api`).

---

## 1. Estrutura da Base de Conhecimento

```text
Research/
├── README.md          # Documentação default (Inglês)
├── README.pt.md       # Documentação em Português
├── _index.md          # Catálogo vivo (atualizado automaticamente pelas Skills)
├── Findings/          # Saídas da Research SKILL (achados, citações, relações)
├── Concepts/          # Definições de conceitos de domínio/arquitetura e ontologias
├── References/        # Notas de literatura ligadas 1:1 a chaves Zotero / citekeys
├── Lessons/           # Resumos e lições pedagógicas da Teach SKILL
├── Views/             # Vistas ArchiMate 3.2, diagramas .drawio e exportações visuais
├── templates/         # Modelos YAML + Markdown usados pelos agentes e autores
└── Personal/          # (gitignored) Rascunhos pessoais locais opcionais
```

### Convenções de Nomenclatura
- **Findings**: `YYYY-MM-DD-<topico-curto>.md`
- **References**: `<citekey>.md` (ou `<zotero_key>.md` antes de atribuir citekey)
- **Concepts**: `<conceito-em-kebab-case>.md`
- **Lessons**: `YYYY-MM-DD-<topico-curto>.md`
- **Views**: `<vista-em-kebab-case>.md` (+ `<vista-em-kebab-case>.drawio` opcional)

---

## 2. Configuração para Membros da Equipa

As definições partilhadas da organização ficam em [`research.config.default.json`](../research.config.default.json) (versionado no Git). As configurações pessoais — como a tua coleção default no Zotero, a pasta do teu relatório pessoal e o caminho local do MCP — permanecem locais e são ignoradas pelo [`.gitignore`](../.gitignore).

### Arranque Rápido (1 minuto)
1. **Ativar a Local API do Zotero 7+**:
   - Abrir Zotero Desktop → **Settings / Preferences → Advanced** → ativar **"Allow other applications on this computer to communicate with Zotero"**.
   - *(Opcional)* Instalar o plugin **Better BibTeX** para *citation keys* determinísticas e leitura dos itens selecionados no Zotero (`zotero_get_selected`).
2. **Gerar a tua configuração local (ignorada pelo Git)**:
   ```powershell
   python tools/zotero_bridge/setup_local.py --collection "Nome da Tua Coleção" --report-dir Report
   ```
   Este comando cria:
   - `research.config.local.json` *(gitignored)* — sobrepõe `research.config.default.json` com a tua coleção default do Zotero e caminhos do relatório/BibTeX.
   - `.agents/plugins/maria-research/mcp_config.json` *(gitignored)* — configura o servidor MCP do Antigravity com o caminho exato do repositório na tua máquina.
3. **Verificar ligação**:
   ```powershell
   python -m tools.zotero_bridge.cli status
   ```

> Consulta [`tools/zotero_bridge/README.pt.md`](../tools/zotero_bridge/README.pt.md) para detalhes completos de CLI, MCP e Better BibTeX.

---

## 3. Ficheiros Partilhados vs. Ficheiros Pessoais

| Âmbito | Versionado no Git? | Exemplos |
| :--- | :---: | :--- |
| **Plugin & Workflow da Equipa** | Sim | `.agents/plugins/maria-research/` (exceto `mcp_config.json`), `tools/zotero_bridge/`, `Architecture/`, `research.config.default.json` |
| **Base de Conhecimento Partilhada** | Sim | `Research/_index.md`, `Research/Findings/`, `Research/Concepts/`, `Research/References/`, `Research/Views/`, `Research/templates/` |
| **Configuração Local & Relatórios Pessoais** | Não (`.gitignore`) | `research.config.local.json`, `.agents/plugins/*/mcp_config.json`, `Report/`, `PIC_report/`, `Research/Personal/`, `*.personal.md`, `.obsidian/` |

---

## 4. Skills Disponíveis

Este repositório inclui um plugin de workspace Antigravity (`.agents/plugins/maria-research/`) que suporta o ciclo completo de investigação → arquitetura → planeamento → relatório em ATM:

1. **`research` (`Research SKILL`)** — Análise bibliográfica fundamentada ligada ao Zotero (coleção default + sub-coleções recursivas):
   - *Inputs*: `Goal`, `Article Ref*`, `Context Annexes*`
   - *Outputs*: *Research findings*, citações verificadas (`\cite{...}` + pré-visualização de sincronização BibTeX), grafos de relações entre referências, explicações de conceitos e mapas de relações entre conceitos — persistidos (R/W) em `Research/`.
   - *Exemplo*: `"Skill: Research — Goal: Comparar os SDOs do European ATM Master Plan com o ICAO GANP; Context: Report/Sections/2-Background.tex."`
2. **`teach` (`Teach SKILL`)** — Síntese pedagógica e explicações concetuais apoiadas no Zotero e no contexto ATM/MARIA:
   - *Inputs*: `Question`, `Article Ref*`, `Context Annexes*`
   - *Outputs*: `Summary` conciso + `Lesson*` estruturada com exemplos ATM e questões de autoavaliação.
3. **`archimate` (`View Skill`)** — Vistas de arquitetura empresarial ArchiMate 3.2 adaptadas a ATM/ANS (Motivation, Strategy, Business, Application, Technology, Implementation) com especificações Markdown, pré-visualizações Mermaid e exportação `.drawio`.
4. **`drawio-skill` (`View Skill`)** — Criação, refatoração e validação XML de diagramas `.drawio` limpos e compatíveis com Git para workflows, arquiteturas, modelos de dados e roadmaps de planeamento.
