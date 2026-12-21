---
name: drawio-skill
description: >-
  Create, inspect, refactor, and validate draw.io (.drawio mxGraph XML)
  diagrams for workflows, architectures, concept maps, reference graphs, and
  data models. Use when the user asks to build, update, clean up, or export a
  .drawio diagram in Architecture/ or Research/Views/.
---

# draw.io View Skill

Creates and maintains clean, well-laid-out `.drawio` (`mxGraphModel` XML) diagrams compatible with diagrams.net / draw.io Desktop and the VS Code Draw.io extension.

## When to Use
- Creating or editing workflow, system architecture, data model, concept relation, or reference relation diagrams in `.drawio` format.
- Updating `Architecture/Research_workflow.drawio` or generating visual artifacts under `Research/Views/`.
- Rendering ArchiMate viewpoints created with the `archimate` skill into editable `.drawio` files.

## Authoring Standards

### 1. Valid XML Structure
Every `.drawio` file must use uncompressed, human-diffable XML (friendly to Git):
```xml
<mxfile host="Electron">
  <diagram name="View-Name" id="unique-diagram-id">
    <mxGraphModel dx="1200" dy="800" grid="1" gridSize="10" guides="1" tooltips="1" connect="1" arrows="1" fold="1" page="1" pageScale="1" pageWidth="1169" pageHeight="827" math="0" shadow="0">
      <root>
        <mxCell id="0" />
        <mxCell id="1" parent="0" />
        <!-- vertices and edges here -->
      </root>
    </mxGraphModel>
  </diagram>
</mxfile>
```

### 2. Layout & Geometry Discipline
- **Grid alignment**: Snap all `x`, `y`, `width`, `height` values to multiples of `10` (`gridSize="10"`).
- **No overlapping boxes**: Leave at least `40px` horizontal and `40px` vertical margin between sibling shapes; size containers (`swimlane` / `group`) with at least `30px` internal padding around children (using coordinates relative to the parent container!).
- **Readable labels**: Enable `whiteSpace=wrap;html=1;` on every text-bearing vertex; size boxes generously (`width >= 140`, `height >= 60` for multi-word labels) and escape XML entities properly (`&amp;`, `&lt;`, `&gt;`, `&quot;`).
- **Clean routing**: Use `edgeStyle=orthogonalEdgeStyle;rounded=1;orthogonalLoop=1;jettySize=auto;html=1;` and explicit `source` / `target` IDs. Add `<Array as="points">` waypoints only when needed to prevent crossings.
- **Deterministic IDs**: Use semantic IDs (e.g., `node-zotero-api`, `edge-api-to-agent`, `lane-personal-machine`) rather than random hashes so Git diffs stay readable.

### 3. Color & Visual Hierarchy
- Maintain strong contrast that remains legible in both light and dark draw.io themes (explicit `fillColor`, `strokeColor`, `fontColor`).
- Group related subsystems in `swimlane` containers with clear headers.
- Include a compact **Legend** box when using more than 3 shape/color types or edge semantics.

## Validation Step (Mandatory)
After writing or editing any `.drawio` file, validate XML well-formedness and structural integrity using Python:
1. Parse with `xml.etree.ElementTree.parse(path)` (catches unescaped `&` or broken tags).
2. Verify root cells `id="0"` and `id="1"` exist and all cell IDs are unique.
3. Verify every `parent`, `source`, and `target` attribute references an existing cell `id`.
4. Check for duplicate/zero-area vertices or unintended overlapping sibling bounding boxes.
5. If saved under `Research/Views/`, register the diagram in `Research/_index.md`.
