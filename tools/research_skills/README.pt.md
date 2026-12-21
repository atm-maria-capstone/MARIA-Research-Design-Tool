> **Idioma**: [English (default)](README.md) | **Português**

# Curador de Skills (`tools/research_skills/`)

**CLI + Servidor MCP** (`maria-research-skills`) em Python sem dependências externas para pesquisar skills públicas no **[skills.sh](https://skills.sh)** (`npx skills` + *fallback* GitHub), colocá-las em quarentena em `.skills_staging/` (ignorado pelo Git), auditar segurança e portabilidade, compará-las com skills locais e validar skills sintetizadas ou reestruturadas em `.agents/plugins/maria-research/skills/`.

## Porquê Quarentena e Síntese em vez de Instalação Direta?
- Evita colisões de *triggers* e poluição da janela de contexto em `.agents/`.
- Audita comandos shell arriscados e assunções de outros agentes (`.claude/`, `.cursor/`, etc.) antes de reutilizar qualquer conceito.
- Funde os melhores padrões de várias skills públicas com as regras ATM/MARIA, ferramentas MCP do Zotero e *Progressive Disclosure* (`references/`), mantendo atribuição e licenças em `references/PROVENANCE.md`.

## Utilização via CLI

```powershell
# 1. Pesquisar no skills.sh
python -m tools.research_skills.cli find drawio --limit 10
python -m tools.research_skills.cli find archimate --prefer-cli

# 2. Descarregar candidato para quarentena isolada (.skills_staging/)
python -m tools.research_skills.cli stage owner/repo@skill-name

# 3. Inspecionar e auditar segurança de uma skill em quarentena
python -m tools.research_skills.cli staged
python -m tools.research_skills.cli inspect <staged_id>

# 4. Comparar com uma skill local existente em .agents/plugins/maria-research/skills/
python -m tools.research_skills.cli local
python -m tools.research_skills.cli compare <staged_id> drawio-skill

# 5. Validar uma skill local criada ou reestruturada
python -m tools.research_skills.cli validate drawio-skill

# 6. Limpar a quarentena ao terminar
python -m tools.research_skills.cli clean
```

## Ferramentas MCP (`maria-research-skills`)
Configuradas automaticamente via `python tools/zotero_bridge/setup_local.py`:
- `skills_find`, `skills_stage`, `skills_list_staged`, `skills_inspect`, `skills_list_local`, `skills_compare`, `skills_validate`, `skills_clean_staging`.
