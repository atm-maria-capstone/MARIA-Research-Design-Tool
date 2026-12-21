---
name: research-skills
description: >-
  Discover, quarantine, audit, and synthesize reusable concepts from public
  skills on skills.sh (via `npx skills` and GitHub fallback) to create richer
  new Antigravity skills or restructure existing plugin skills for ATM/MARIA.
  Use when the user asks to find public skills, improve or refactor an existing
  skill, or compose a detailed domain skill from community patterns.
---

# Research Skills (Curate, Synthesize & Restructure Agent Skills)

Uses the `maria-research-skills` MCP tools (or CLI `python -m tools.research_skills.cli ...`) to discover public skills on **skills.sh**, stage them safely into quarantine (`.skills_staging/`), audit security/portability, extract high-value patterns, and compose or refactor skills inside `.agents/plugins/maria-research/skills/`.

## Core Safety & Design Principles
1. **Never install external skills directly into `.agents/`.** Always stage them in `.skills_staging/` first via `skills_stage` so third-party instructions are never auto-loaded unvetted.
2. **Audit before reusing.** Always run `skills_inspect` to check `security_flags` (unsafe shell commands, sensitive path access) and `portability_flags` (`.claude/`, `.cursor/`, non-Antigravity tool names).
3. **Synthesize, don't copy-paste.** Combine the best workflows, checklists, taxonomies, and validation gates from 2–4 strong public skills, then adapt them to **ATM / MARIA rules** (Zotero MCP tools, `Research/` R/W conventions, configurable `Report/`).
4. **Apply Progressive Disclosure.** Keep `SKILL.md` concise (~60–180 lines) and move heavy reference tables, templates, or manuals into `references/` linked via relative Markdown links.
5. **Track Provenance & Licenses.** Whenever concepts are adapted from public skills, record source repo, skill name, license, date, and what was adapted in `<skill_dir>/references/PROVENANCE.md`.

## Workflow

### Step 1: Clarify Mode & Inspect Existing Local Skills
1. Call `skills_list_local` to see what skills already exist in `.agents/plugins/maria-research/skills/` and prevent trigger collisions.
2. Determine whether the task is:
   - **Mode A (Create New Skill)**: Synthesizing a brand-new capability (e.g., `latex-report`, `atm-planning`, `data-modeling`).
   - **Mode B (Upgrade / Restructure Existing Skill)**: Enriching an existing skill (e.g., `drawio-skill`, `archimate`, `research`, `teach`).

### Step 2: Discover Candidates on `skills.sh`
1. Run `skills_find(query=..., limit=15)` across 1–3 targeted keyword variants (e.g., `"drawio"`, `"diagram"`, `"archimate"`).
2. Select the top 2–4 complementary candidates based on relevance, specificity, and community adoption (`installs`).

### Step 3: Stage into Quarantine & Audit
1. For each chosen candidate, call `skills_stage(source="owner/repo", skill_name="...")`.
2. Call `skills_inspect(staged_id_or_path=...)` on each staged skill (and `skills_compare(staged_id_or_path=..., local_skill_name=...)` in Mode B).
3. Review:
   - **Security**: Reject or strip any flagged risky commands/instructions.
   - **Portability**: Replace Claude/Cursor/Codex-specific paths or tool names with Antigravity equivalents (`.agents/plugins/maria-research/`, `maria-research-zotero` MCP, PowerShell/cross-platform commands).
   - **Concept Extraction**: List the distinct reusable building blocks from each candidate (trigger rules, procedural steps, checklists, reference specs, validation scripts).

### Step 4: Synthesize or Restructure the Target Skill
1. Present a concise **Synthesis Plan** (or write directly when the user asked to proceed) showing which concepts come from which staged skills and how they map to ATM/MARIA.
2. Write or refactor `.agents/plugins/maria-research/skills/<target-skill>/SKILL.md` (plus any `references/*.md` or `scripts/*` needed).
3. Write or update `.agents/plugins/maria-research/skills/<target-skill>/references/PROVENANCE.md` listing all adapted sources, URLs, SPDX licenses, and summaries of adapted concepts.

### Step 5: Validate & Clean Quarantine
1. Run `skills_validate(skill_name_or_path="<target-skill>")` and resolve every error and relevant warning.
2. Offer or run `skills_clean_staging()` to remove temporary quarantined files once synthesis is complete.
