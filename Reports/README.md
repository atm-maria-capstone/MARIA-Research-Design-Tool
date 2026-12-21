> **Language**: **English (default)** | [Português](README.pt.md)

# Reports Workspace (Nested Overleaf Git Repositories)

This directory (`Reports/`) is tracked in the outer repository as the standard home for LaTeX reports, dissertations, and papers, while **every subfolder and file inside `Reports/` is ignored by [`.gitignore`](../.gitignore)** (except `README.md` and `README.pt.md`).

This lets each team member clone one or more **Overleaf projects as independent nested Git repositories** inside `Reports/<report-name>/` without any Git submodule conflicts or interference with the outer `MARIA-Research-Design-Tool` repository.

---

## 1. Prerequisites (Overleaf Git Integration)
1. An Overleaf account with **Git Integration** enabled on your project.
2. In Overleaf, open your project → **Menu → Sync → Git**:
   - Copy the **Git clone URL** (e.g., `https://git.overleaf.com/<PROJECT_ID>`).
   - Generate or copy your **Overleaf Git authentication token** (`olp_...`) from Overleaf Account Settings → Git Integration.

---

## 2. Configure Your Local Credentials (Gitignored)

Never put real Overleaf URLs or tokens in `research.config.default.json`. Store them strictly in your personal gitignored [`research.config.local.json`](../research.config.local.json):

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

> **Security**: `research.config.local.json` is excluded by `.gitignore`. The helper script `tools/overleaf_sync.py` passes your token ephemerally via `GIT_ASKPASS` and **never** writes the token into `Reports/<name>/.git/config`.

---

## 3. Using the Overleaf Sync Helper (`tools/overleaf_sync.py`)

Run from the root of `MARIA-Research-Design-Tool`:

```powershell
# 1. Clone your Overleaf project into Reports/<folder>/ and set it as the active report
python tools/overleaf_sync.py clone --name PIC_report

# 2. Check status of all nested report repositories in Reports/
python tools/overleaf_sync.py status

# 3. Pull latest edits from Overleaf before starting a writing session
python tools/overleaf_sync.py pull --name PIC_report

# 4. Push your local LaTeX & Bibliography.bib changes back to Overleaf
python tools/overleaf_sync.py push --name PIC_report -m "Draft European ATM Master Plan subsection"
```

### Cloning Additional Reports
You can maintain multiple independent Overleaf reports side-by-side inside `Reports/`:

```powershell
python tools/overleaf_sync.py clone --name NAV_Tech_Report --url https://git.overleaf.com/<ANOTHER_ID>
```

Switch which report the Antigravity **`report-writing`** skill and **Zotero BibTeX sync** target at any time by updating `paths.report_dir` and `paths.bib_path` in `research.config.local.json` (or passing `--set-active` during `clone`).

### Manual Git Alternative
If you prefer plain Git without the helper script:
```powershell
git clone https://git.overleaf.com/<PROJECT_ID> Reports/<report-name>
# Username: git | Password: <your Overleaf Git token>
```
Because `Reports/*` is gitignored by the outer repository, all `git status`, `git pull`, `git commit`, and `git push` commands run inside `Reports/<report-name>/` operate strictly on the Overleaf repository.

---

## 4. Writing Phase Workflow with Antigravity
1. **Sync from Overleaf**: `python tools/overleaf_sync.py pull`
2. **Research**: Use the **`research`** skill (`Zotero` → `Research/Findings/`, `Concepts/`, `References/`).
3. **Write & Polish**: Use the **`report-writing`** (*Write SKILL*) to draft or revise `.tex` sections inside `Reports/<active-report>/`, verify citations via `bib_audit_latex` / `bib_sync_from_zotero`, and check prose quality with `slop_check.py`.
4. **Sync back to Overleaf**: `python tools/overleaf_sync.py push -m "Update section ..."`
