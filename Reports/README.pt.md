> **Idioma**: [English (default)](README.md) | **Português**

# Espaço de Relatórios (Repositórios Git Overleaf Aninhados)

Esta pasta (`Reports/`) faz parte do repositório principal como local padrão para relatórios, dissertações e artigos em LaTeX, mas **todas as subpastas e ficheiros dentro de `Reports/` são ignorados pelo [`.gitignore`](../.gitignore)** (exceto `README.md` e `README.pt.md`).

Assim, cada membro da equipa pode clonar um ou mais **projetos do Overleaf como repositórios Git aninhados independentes** em `Reports/<nome-do-relatorio>/`, sem conflitos de *submodules* e sem interferir com o repositório principal `MARIA-Research-Design-Tool`.

---

## 1. Pré-requisitos (Integração Git do Overleaf)
1. Conta Overleaf com **Git Integration** ativa no projeto.
2. No Overleaf, abrir o projeto → **Menu → Sync → Git**:
   - Copiar o **URL de clone Git** (ex.: `https://git.overleaf.com/<PROJECT_ID>`).
   - Gerar ou copiar o **Overleaf Git authentication token** (`olp_...`) nas definições da conta Overleaf → Git Integration.

---

## 2. Configurar Credenciais Locais (Ignoradas pelo Git)

Nunca coloques URLs reais ou tokens do Overleaf em `research.config.default.json`. Guarda-os apenas no teu ficheiro pessoal [`research.config.local.json`](../research.config.local.json) (ignorado pelo Git):

```json
{
  "paths": {
    "reports_root": "Reports",
    "report_dir": "Reports/PIC_report",
    "bib_path": "Reports/PIC_report/Bibliography.bib"
  },
  "zotero": {
    "default_collection": "Dissertation",
    "include_subcollections": true
  },
  "overleaf": {
    "project_repo_url": "https://git.overleaf.com/<YOUR_PROJECT_ID>",
    "git_auth_token": "<YOUR_OVERLEAF_GIT_TOKEN>",
    "local_folder": "PIC_report"
  }
}
```

> **Segurança**: `research.config.local.json` está excluído no `.gitignore`. O utilitário `tools/overleaf_sync.py` fornece o token de forma efémera via `GIT_ASKPASS` e **nunca** grava o token em texto simples dentro de `Reports/<nome>/.git/config`.

---

## 3. Utilização da Ferramenta Overleaf Sync (`tools/overleaf_sync.py`)

Executar a partir da raiz do repositório `MARIA-Research-Design-Tool`:

```powershell
# 1. Clonar o projeto Overleaf para Reports/<pasta>/ e defini-lo como relatório ativo
python tools/overleaf_sync.py clone --name PIC_report

# 2. Ver o estado de todos os repositórios de relatórios em Reports/
python tools/overleaf_sync.py status

# 3. Atualizar alterações do Overleaf antes de começar a escrever
python tools/overleaf_sync.py pull --name PIC_report

# 4. Enviar alterações locais (.tex e Bibliography.bib) de volta para o Overleaf
python tools/overleaf_sync.py push --name PIC_report -m "Redigir subsecção European ATM Master Plan"
```

### Clonar Múltiplos Relatórios
Podes manter vários relatórios Overleaf independentes lado a lado em `Reports/`:

```powershell
python tools/overleaf_sync.py clone --name NAV_Tech_Report --url https://git.overleaf.com/<OUTRO_ID>
```

Para mudar o relatório alvo da skill **`report-writing`** e da sincronização BibTeX do Zotero, basta atualizar `paths.report_dir` e `paths.bib_path` em `research.config.local.json` (ou usar `--set-active` durante o `clone`).

### Alternativa com Git Manual
Se preferires usar Git diretamente:
```powershell
git clone https://git.overleaf.com/<PROJECT_ID> Reports/<nome-do-relatorio>
# Username: git | Password: <o teu token Overleaf Git>
```
Como `Reports/*` é ignorado pelo repositório principal, todos os comandos `git status`, `git pull`, `git commit` e `git push` executados dentro de `Reports/<nome-do-relatorio>/` afetam apenas o repositório Overleaf.

---

## 4. Ciclo da Fase de Escrita com o Antigravity
1. **Sincronizar do Overleaf**: `python tools/overleaf_sync.py pull`
2. **Investigar**: Usar a skill **`research`** (`Zotero` → `Research/Findings/`, `Concepts/`, `References/`).
3. **Escrever e Rever**: Usar a skill **`report-writing`** (*Write SKILL*) para redigir/rever secções `.tex` em `Reports/<relatorio-ativo>/`, validar citações via `bib_audit_latex` / `bib_sync_from_zotero` e verificar qualidade de prosa com `slop_check.py`.
4. **Enviar para o Overleaf**: `python tools/overleaf_sync.py push -m "Atualizar secção ..."`
