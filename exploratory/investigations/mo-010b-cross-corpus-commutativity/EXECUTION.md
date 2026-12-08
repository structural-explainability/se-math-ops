# Execution record — MO-010B / R-5

Human-requested exploratory investigation, 2026-12-07 (America/Chicago).
All analysis uses already acquired/derived local records. Earlier investigations,
corpus records and Claude's acquisition/verification work are preserved.

## Reproduction

New implementation: `src/se_math_ops/exploration/cross_corpus.py` and
`src/se_math_ops/visualization/cross_corpus_page.py`.
Focused tests: `tests/unit/test_cross_corpus.py`.

From the project root with the existing environment:

```shell
uv run --no-sync python -m se_math_ops.exploration.cross_corpus --run review-1
```

A new run name is required; existing outputs are never overwritten. Selection
uses two sequential passes over the existing dependency export, retains 234
declarations, and does not construct a full Mathlib closure or invoke Lean.

Delivered run: `runs/snapshot-v2`. Wall time 4.016 seconds, CPU time 3.938 seconds.
Evidence is 635,357 bytes; standalone HTML is 442,495 bytes. Exact artifact
hashes are in `metrics.json`. Memory was not measured. `snapshot-v1` is retained;
v2 adds recorded-run input-hash checks and explicitly separates kernel artifact
matches from the differing hash sidecar and additional helper files.

## Checks and limits

Nineteen focused tests passed across structural/mechanisms/cross-corpus tests.
Scoped Ruff and ty checks passed. Fresh read-only recomputation produced exactly
the saved evidence and HTML bytes, including current code hashes and all four
recorded-input hash checks; see `validation.json`.

Headless installed Edge passed 72 assertions across all five candidates, every
candidate's Metamath/Lean card, both Lean edge kinds, displayed counts and source
excerpts. Rendering was inspected in a screenshot. The shared browser harness
and all four view results are retained under MO-009A as `browser-check.ps1` and
`browser-validation.json`. The copied browser-test page adds an assertion script
only in scratch; the delivered page is unmodified.

No new Lean or Metamath proof checker was run. The earlier Lean kernel replay is
reported as prior evidence, with its independent-kernel and artifact-provenance
limitations preserved. Manifest comparison checks recorded hashes, not current
compiled binaries. Full elaborated signatures, substitution mappings and a
cross-system equivalence proof remain outside this investigation's evidence.

## Model, tools and attribution

`Codex (GPT-6 family; exact runtime model identifier not exposed):OpenAI:source comparison, analysis, implementation, testing and research drafting`.

`functions.exec:orchestration`; `exec_command / PowerShell:local inspection and
execution`; `apply_patch:new scoped files`; `request_permissions:write scope`;
`mcp__codex_app__update_running_summary:progress labels`; `view_image:screenshot
inspection`; `uv:existing Python environment, --no-sync`; `Python standard
library:streaming selection, hashes, joins and HTML generation`; `pytest:focused
tests`; `Ruff:scoped lint/format checks`; `ty:scoped type checks`; `Microsoft
Edge:headless local browser checks`.

No Git commands, downloads, installations or paid services were used. No new
package dependency was added. The project corpus acquisition and prior Lean
verification records retain their own contributor/tool provenance; this work
does not claim authorship of those records or of source mathematics.
Mathlib module-header authorship is not promoted to individual theorem authorship.
Metamath contributor dates and source comments remain attributed source evidence.
