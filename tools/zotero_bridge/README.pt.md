> **Idioma**: [English (default)](README.md) | **Português**

# Zotero Bridge (Local API + Better BibTeX + BibTeX Sync)

Ponte em Python puro (zero dependências externas) que liga o **Zotero 7+ Desktop**, o plugin opcional **Better BibTeX** e uma bibliografia LaTeX configurável (ex.: `Report/Bibliography.bib`) ao Antigravity via **MCP Server** e **CLI**.

---

## 1. Pré-requisitos no Zotero
1. Manter o **Zotero 7+ Desktop** aberto na tua máquina.
2. Ativar a Local API:
   - **Settings / Preferences → Advanced** → marcar **"Allow other applications on this computer to communicate with Zotero"**.
   - Endpoint: `http://localhost:23119/api/users/0/...`.
3. *(Opcional)* Instalar **Better BibTeX for Zotero**:
   - Expõe `http://localhost:23119/better-bibtex/json-rpc`.
   - Adiciona *citation keys* determinísticas, leitura dos itens selecionados na interface (`zotero_get_selected`) e exportação BBT.
   - Sem o Better BibTeX, o bridge faz *fallback* automático para o exportador BibTeX nativo da Local API do Zotero.

---

## 2. Configuração em Camadas (Default da Equipa vs. Local Pessoal)

A configuração é resolvida por esta ordem de prioridade:
1. **Variáveis de ambiente** (`ZOTERO_DEFAULT_COLLECTION`, `ZOTERO_API_BASE`, `MARIA_REPORT_DIR`, `MARIA_BIB_PATH`, etc.)
2. **`research.config.local.json`** *(ignorado pelo Git)* — definições pessoais (coleção default do Zotero, pasta do relatório local)
3. **`research.config.default.json`** *(versionado no Git)* — valores default partilhados pela equipa/organização

### Configuração Local num Único Comando
Executa uma vez após clonar o repositório:

```powershell
python tools/zotero_bridge/setup_local.py --collection "Dissertation" --report-dir Report
```

Isto gera os teus ficheiros locais ignorados pelo Git (`research.config.local.json` e `.agents/plugins/maria-research/mcp_config.json`) com o caminho exato da tua máquina (modelo em `.agents/plugins/maria-research/mcp_config.example.json`).

---

## 3. Coleção Default do Zotero e Sub-coleções Recursivas

Definir `zotero.default_collection` em `research.config.local.json` (ou `ZOTERO_DEFAULT_COLLECTION`) limita automaticamente pesquisas, listagens de coleções e sincronizações BibTeX a essa coleção **e a todas as suas sub-coleções de forma recursiva**.

Formatos suportados:
- **Chave de 8 caracteres** (ex.: `"9F2AW73A"`)
- **Nome exato da coleção** (ex.: `"Dissertation"`)
- **Caminho hierárquico** (ex.: `"Dissertation/Regulators & Frameworks"`)

Para pesquisar em toda a biblioteca do Zotero, passa `use_default_collection=false` ou `collection_key="*"` no MCP, ou `--all-library` na CLI.

---

## 4. Utilização via CLI

Executa a partir da raiz do repositório:

```powershell
# Verificar ligação ao Zotero, Better BibTeX, ficheiros de configuração carregados e coleção default
python -m tools.zotero_bridge.cli status

# Listar coleções (respeita a coleção default; usa --all-library para ver toda a biblioteca)
python -m tools.zotero_bridge.cli collections
python -m tools.zotero_bridge.cli collections --all-library

# Pesquisar artigos (coleção default + sub-coleções, ou sub-coleção específica por nome/caminho/chave)
python -m tools.zotero_bridge.cli search "SESAR" --qmode everything --limit 10
python -m tools.zotero_bridge.cli search "archimate" --collection "Dissertation/SI Design & Architecture"
python -m tools.zotero_bridge.cli search "ICAO" --all-library

# Ler metadados, notas/anotações e texto completo de PDFs indexados
python -m tools.zotero_bridge.cli item QT2AB2IR
python -m tools.zotero_bridge.cli notes QT2AB2IR
python -m tools.zotero_bridge.cli fulltext FFEZ9DS4 --offset 0 --max-chars 25000

# Auditar citações LaTeX na pasta do relatório configurada vs Bibliography.bib
python -m tools.zotero_bridge.cli bib-audit

# Pré-visualizar (dry-run) ou adicionar referências BibTeX do Zotero para Bibliography.bib
python -m tools.zotero_bridge.cli bib-sync
python -m tools.zotero_bridge.cli bib-sync QT2AB2IR --apply
```
