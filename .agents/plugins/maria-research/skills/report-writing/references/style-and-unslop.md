# Style Calibration & Anti-Slop Editing Guide

Adapted from `kalarislabs/research-agent-skills@unslop-academic-writing` (MIT License) for ATM / Information Systems academic and technical reporting.

## 1. Top-Down Revision Hierarchy (Apply in Order)

Never polish vocabulary inside a paragraph that makes no clear claim.

| Level | Diagnostic Question | Typical Fix |
| :--- | :--- | :--- |
| **1. Claim** | Does each paragraph make one checkable claim a specialist would find non-obvious? | Cut filler paragraphs that only restate the field; merge duplicates |
| **2. Evidence** | Is every claim tied to a citation, regulation, metric, figure, or named system? | Replace vague praise ("significantly improves") with concrete facts or `% TODO` |
| **3. Structure** | Does logical progression carry the argument, or do signposts fake it? | Reorder sentences so each builds on the previous one; cut empty connectives |
| **4. Rhythm** | Do sentence lengths vary naturally with content? | Use short sentences for core takeaways; longer ones for mechanisms and caveats |
| **5. Words** | Any stock AI phrasing, hype adjectives, or stacked hedges? | Apply the 10 rewrite rules below and verify with `scripts/slop_check.py` |

## 2. Ten Concrete Rewrite Rules
1. **Delete the frame, keep the point**: *"It is important to note that X"* → *"X"*.
2. **Replace abstraction with specifics**: *"a wide range of stakeholders"* → *"ANSPs, airspace users, airport operators, and military authorities"*.
3. **Replace evaluation with evidence**: *"a crucial improvement"* → *"a projected 6% reduction in ATM-related CO2 emissions"*.
4. **Name the mechanism, not the role**: *"plays a pivotal role in"* → *"coordinates"*, *"regulates"*, *"enforces"*.
5. **One hedge, sized to evidence**: *"may potentially suggest"* → *"suggests"* (supported) or *"is consistent with"* (exploratory).
6. **State contrasts plainly**: *"not only X, but also Y"* → *"X and Y"*, or state the sharper point directly.
7. **Prefer active verbs over nominalisations**: *"perform an analysis of"* → *"analyse"*; *"provide a description of"* → *"describe"*.
8. **Let structure replace signposts**: Cut sentence-initial *"Moreover / Furthermore / Additionally"* when more than ~1 in 5 sentences open with transition adverbs.
9. **Punctuate cleanly**: Replace repetitive em-dash pileups (>6 per 1,000 words) with commas, colons, parentheses, or full stops.
10. **Vary sentence rhythm**: Follow two dense explanatory sentences with a crisp takeaway sentence.

## 3. Common Slop Patterns to Flag
- **Chat residue** *(always delete)*: *"Certainly!"*, *"Here is a revised version"*, *"As an AI..."*.
- **Decorative stock vocabulary**: *delve into*, *intricate tapestry*, *ever-evolving landscape*, *realm of*, *underscores the importance of*, *paves the way for*, *sheds light on*, *holistic*, *seamless*, *multifaceted*, *leverage/harness/unlock/empower*, *myriad/plethora*. *(Keep domain-literal terms — e.g., "ecosystem" when quoting SESAR's "aviation ecosystem", or "landscape" in geography.)*
- **Promotional adjectives**: *groundbreaking*, *revolutionary*, *unprecedented*, *cutting-edge*, *paradigm shift*, *remarkably*, *truly*.
- **Unsupported "significant"**: Reserve *"significant(ly)"* for statistical tests; otherwise use *"substantial(ly)"*, *"marked(ly)"*, or the actual magnitude.
- **Reflexive rule-of-three triplets**: Avoid unverified *"robust, scalable, and efficient"* lists unless all three properties are explicitly supported.

## 4. Running the Zero-Dependency Linter
```powershell
# Content pre-pass: flag 40+ word paragraphs lacking visible evidence anchors
python .agents/plugins/maria-research/skills/report-writing/scripts/slop_check.py Report/Sections/2-Background.tex --claims

# Full prose slop & rhythm audit (ignores LaTeX math, citations, comments, markup)
python .agents/plugins/maria-research/skills/report-writing/scripts/slop_check.py Report/Sections/2-Background.tex
```
Index bands: `< 5` clean · `5–15` some slop · `15–30` heavy · `> 30` severe.
