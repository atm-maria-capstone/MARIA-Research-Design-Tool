> **Language**: **English (default)** | [Português](README.pt.md)

# Research Skills Curator (`tools/research_skills/`)

A zero-dependency Python **CLI + MCP Server** (`maria-research-skills`) for safely discovering public agent skills on **[skills.sh](https://skills.sh)** (`npx skills` + GitHub fallback), quarantining them in `.skills_staging/` (gitignored), auditing them for security and portability, comparing them against local skills, and validating newly synthesized or restructured skills in `.agents/plugins/maria-research/skills/`.

## Why Quarantine & Synthesize Instead of Direct Install?
- Prevents trigger collisions and context bloat in `.agents/`.
- Audits third-party skills for unsafe shell commands and non-Antigravity assumptions (`.claude/`, `.cursor/`, etc.) before any concept is reused.
- Merges the best patterns from multiple public skills with ATM/MARIA domain rules, Zotero MCP tools, and Progressive Disclosure (`references/`), while tracking attribution in `references/PROVENANCE.md`.

## CLI Usage

```powershell
# 1. Search skills.sh
python -m tools.research_skills.cli find drawio --limit 10
python -m tools.research_skills.cli find archimate --prefer-cli

# 2. Download candidate into isolated quarantine (.skills_staging/)
python -m tools.research_skills.cli stage owner/repo@skill-name

# 3. Inspect & security-audit a quarantined skill
python -m tools.research_skills.cli staged
python -m tools.research_skills.cli inspect <staged_id>

# 4. Compare against an existing local skill in .agents/plugins/maria-research/skills/
python -m tools.research_skills.cli local
python -m tools.research_skills.cli compare <staged_id> drawio-skill

# 5. Validate a newly created or restructured local skill
python -m tools.research_skills.cli validate drawio-skill

# 6. Clean quarantine when finished
python -m tools.research_skills.cli clean
```

## MCP Tools (`maria-research-skills`)
Automatically wired by `python tools/zotero_bridge/setup_local.py`:
- `skills_find`, `skills_stage`, `skills_list_staged`, `skills_inspect`, `skills_list_local`, `skills_compare`, `skills_validate`, `skills_clean_staging`.
