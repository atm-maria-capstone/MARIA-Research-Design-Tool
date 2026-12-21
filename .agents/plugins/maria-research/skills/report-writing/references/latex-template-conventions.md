# IST / MARIA LaTeX & Technical Report Conventions

Grounded in the repository's local report preamble (`Report/Preamble_commands.tex` and `Report/main.tex`). When working on another report in the MARIA organization, inspect its `main.tex` / preamble first to confirm package differences.

## 1. Source Line Wrapping (Semantic Line Breaks)
Keep `.tex` source files comfortable to read in text editors and clean in Git diffs (single newlines do not affect compiled LaTeX output; blank lines separate paragraphs):
- **One sentence per line**: insert a line break after every sentence-ending period (`.`).
- **Break long sentences at clause boundaries**: when a sentence exceeds comfortable A4 `article` / editor line width (~85–100 characters), break after commas (`,`), colons (`:`), semicolons (`;`), or natural clause boundaries (e.g., before `and`, `while`, `to`, or `\cite{...}`).
- Never break inside a LaTeX command, citation key (`\cite{...}`), or non-breaking reference (`Figure~\ref{...}`).

## 2. Language & Bilingual Discipline
- Respect the active `\selectlanguage{english}` or `\selectlanguage{portuguese}` in `main.tex` (loaded via `\usepackage[english,portuguese]{babel}`).
- Keep terminology consistent across the manuscript (e.g., *Air Traffic Management (ATM)*, *Air Navigation Services (ANS)*, *Air Navigation Service Provider (ANSP)*, *Single European Sky (SES)*).
- Do not mix British and American spelling within the same report unless quoting verbatim (check neighboring sections first — e.g., *modernization/organization* vs. *modernisation/organisation*).

## 3. Citations & Bibliography (`natbib` + `IEEEtranN`)
- The template loads `\usepackage[numbers,sort&compress]{natbib}` with `\bibliographystyle{IEEEtranN}`.
- Use:
  - `\cite{key}` for parenthetical/numeric citations (`[1]`)
  - `\cite[Art.~44]{key}` for pinpoint legal/section/page citations
  - `\citeauthor{key}` when naming the author inline (e.g., `According to \citeauthor{efthymiou2023}, ...`)
- **Mandatory check**: Verify every key with `bib_list_entries` before inserting `\cite{...}`. Never leave empty `\cite{}` placeholders without a `% TODO` comment.

## 4. Acronyms (`acronym` package)
- Loaded with `\usepackage[printonlyused]{acronym}`.
- **CRITICAL**: Never put `\ac{...}` inside `\section{}`, `\subsection{}`, `\subsubsection{}`, or `\caption{}` — otherwise the full expansion leaks into the Table of Contents / List of Figures. Spell out or use plain acronyms in headings and captions.

## 5. Tables (`booktabs` Three-Line Standard)
- Prefer clean `booktabs` three-line tables (`\toprule`, `\midrule`, `\bottomrule`) with **no vertical rules (`|`)**.
- Place `\caption{...}` and `\label{tab:...}` **above** tables (academic standard) and reference them in prose with `Table~\ref{tab:...}` (non-breaking space `~`).

```latex
\begin{table}[htbp]
  \centering
  \caption{Comparison of ATM architectural frameworks.}
  \label{tab:atm_architectures}
  \begin{tabular}{@{}lll@{}}
    \toprule
    Framework & Scope & Primary Purpose \\
    \midrule
    EATMA (SESAR) & European (ECAC) & Operational/service/system alignment \\
    MARIA (NAV Portugal) & ANSP operational & Functional dependencies \& risk analysis \\
    \bottomrule
  \end{tabular}
\end{table}
```

## 6. Figures & Captions
- Store vector figures as `.pdf` (preferred for diagrams exported from draw.io / ArchiMate) or high-DPI `.png` under `Report/Images/`.
- Place `\caption{...}` and `\label{fig:...}` **below** figures and cite them in prose using `Figure~\ref{fig:...}` before or adjacent to placement.
- Keep captions **evidence-bounded**: state what the figure shows and its source/adaptation (`(adapted from ...)`), without adding unsupported interpretations.

## 7. Abstract Structure (5 Elements)
When drafting or revising an abstract, cover in 150–250 words:
1. **Context**: ATM/ANS operational reality and complexity.
2. **Problem / Gap**: Why existing static or macro-level models fall short for operational risk & decision support.
3. **Approach / Solution**: MARIA's architectural, data-model, simulation, and visual contributions.
4. **Validation / Scope**: What is evaluated or planned in the current phase (PIC / Dissertation / Technical Report).
5. **Impact**: Concrete value for NAV Portugal / ATM stakeholders.
