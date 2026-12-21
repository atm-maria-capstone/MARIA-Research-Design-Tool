---
name: teach
description: >-
  Pedagogical tutoring and synthesis workflow grounded in Zotero references and
  MARIA project context. Use when the user asks a conceptual question, wants to
  understand a paper or ATM/architecture/data-engineering concept, asks for a
  summary of articles, or wants a structured lesson with examples and check
  questions.
---

# Teach Skill

Executes the **Teach SKILL** defined in `Architecture/Research_workflow.drawio`: turns a user question, optional Zotero article(s), and MARIA project context into a clear **Summary** and an optional structured **Lesson\***.

## Inputs

- **`Question`** *(required)*: What the user wants to understand, clarify, or master.
- **`Article Ref*`** *(optional)*: Zotero item key, Better BibTeX citation key, collection, search keywords, or currently selected item in Zotero (`zotero_get_selected`).
- **`Context Annexes*`** *(optional)*: Existing files from `PIC_report/`, `Research/`, or `Architecture/` to anchor explanations directly in MARIA.

## Workflow

### Step 1: Ground the Explanation
1. Check `Research/_index.md` for existing Concept or Reference notes that already cover parts of `Question`.
2. If `Article Ref*` is provided (or relevant literature exists in Zotero), fetch metadata (`zotero_get_item`), user notes/highlights (`zotero_get_notes`), and relevant passages (`zotero_get_fulltext`).
3. If `Context Annexes*` are provided or the topic connects to MARIA (e.g., ATM/ANS, SES, ArchiMate, high-assurance data modeling, simulation, versioning), read the relevant `PIC_report/` section so analogies and examples mirror the user's actual capstone.

### Step 2: Deliver the Outputs

#### Output 1: Summary (Always included)
Keep this immediately scannable:
- **Core Idea (TL;DR)**: 2–4 crisp sentences answering `Question` intuitively without jargon overload.
- **Formal / Technical Definition**: Precise framing grounded in the cited reference(s) (`\cite{...}` + section/page where available).
- **Why It Matters for MARIA**: Direct connection to the user's capstone report or architecture.

#### Output 2: Lesson\* (Include when the user asks to learn deeply, requests a lesson, or asks about a multi-layered concept)
Structure the lesson progressively so it teaches rather than dumps text:
1. **Learning Objectives**: 2–4 concrete takeaways ("By the end of this lesson you can...").
2. **Mental Model (Visual)**: A clean Mermaid diagram illustrating how the pieces fit together.
3. **Step-by-Step Walkthrough**: Build from intuition → formal mechanics → concrete **ATM / MARIA example** (e.g., an airspace sector change, an ATC operational dependency, or a MARIA data object).
4. **Compare & Contrast / Common Pitfalls**: Clarify look-alike concepts (e.g., ATM vs. ANS, conceptual vs. logical data model, ArchiMate Business Function vs. Business Process) and highlight frequent mistakes.
5. **Active Recall Check**: 2–3 short self-check questions (with brief hidden/collapsible or bottom answers, or offer to quiz the user interactively).
6. **Further Reading (from your Zotero)**: Point to specific papers/sections in the user's Zotero library if relevant.

### Step 3: Optional Persistence (R/W)
- If the lesson is substantial or the user asks to save it, write it to `Research/Lessons/<YYYY-MM-DD>-<slug>.md` using `Research/templates/lesson_note.md` and register it in `Research/_index.md`.
- If a reusable concept emerged, offer to also record or update its note in `Research/Concepts/`.
