# Observatory

Interactive visualization is a primary research instrument.
Every mark should lead back to the evidence behind it.

## Views

| View                                             | Purpose                                                                                                                            | Status                                       |
| ------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------- | -------------------------------------------- |
| [Metamath inventory](explore/metamath/index.md)  | Sections, attribution timeline, citation within proofs, proof sizes, hypothesis counts                                             | **Implemented** (actual data)                |
| [Mathlib inventory](explore/mathlib/index.md)    | Library directories, imports between areas, modules many others depend on, import depth, authors, cited works, well-known theorems | **Implemented** (actual data)                |
| [Basel in two libraries](explore/basel/index.md) | MO-010C: shoulders over time, reach, a proof's own part and boundary, witness paths, tool pairs, set.mm and Mathlib side by side   | **Implemented** (exploratory record)         |
| Dependency graph                                 | Navigate proof references around a statement                                                                                       | Proposed (data exists in `statements.jsonl`) |
| Provenance network                               | Contributors, antecedents and statements                                                                                           | Proposed                                     |
| Semantic landscape                               | Embedding neighborhoods of statements and comments                                                                                 | Proposed                                     |
| Structural landscape                             | Candidate mechanisms and their occurrences                                                                                         | Proposed                                     |
| Composition network                              | Potentially compatible combinations                                                                                                | Proposed                                     |

## Design Rules

- Built from acquired, hashed data. No invented demonstration data.
- Self-contained pages: no external scripts or trackers.
- Each statement links to its source rendering; each Lean module and
  declaration links to its line at the pinned revision.
- Each chart has a table view or a linked table.
- Source categories (keywords, typecodes, section headers) are shown
  as the source's own, not as a classification.
- Absence in a view is never presented as absence in mathematics.

## Rebuild

```shell
uv run se-math-ops corpus acquire metamath-set-mm
uv run se-math-ops metamath inventory
uv run se-math-ops corpus acquire mathlib
uv run se-math-ops mathlib inventory
uv run se-math-ops observatory build
```
