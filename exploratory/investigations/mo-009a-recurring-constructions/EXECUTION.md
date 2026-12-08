# Execution record — MO-009A, MO-009B and MO-009C

Requested 2026-12-07, America/Chicago. These separately identified exploratory
investigations preserve MO-009 and the concurrent acquisition/verification work.
No Git commands, downloads, installations, paid services or proof verifiers were
invoked for the analyses. No existing corpus records were modified.

## Implementation and reproduction

New implementation: `src/se_math_ops/exploration/mechanisms.py` and
`src/se_math_ops/visualization/mechanisms_page.py`.
Focused tests: `tests/unit/test_mechanisms.py`.

From the project root, using the already installed environment:

```shell
uv run --no-sync python -m se_math_ops.exploration.mechanisms --run review-1
```

Choose a new run name; the builder refuses to overwrite any existing destination.
The run checks identity against MO-009's `final-v2` inputs and hashes the raw
source. It reads one normalized record map, computes selected postings and only
three full reachability queries. No full all-pairs closure is computed.

The delivered analysis/view run is `snapshot-v3`. Its wall time was 3.976 seconds,
CPU time 3.953 seconds; memory was not measured. Sizes and SHA-256 hashes of all
six evidence/view artifacts are in its `run-metrics.json`. Earlier runs remain
as an execution trail: v2 added family-wide Boolean-check coverage; v3 corrected
hidden-filter styling and stale comparison text when independently browsing cards.

## Validation

- Nineteen focused tests passed across the original structural tests and the two
  new mechanisms/cross-corpus test files; 0.15 seconds in the recorded final run.
- Scoped Ruff and ty checks passed for the four new analysis/view modules and
  Ruff for both new test files. No broad concurrent-repository formatting or
  automated fixing was performed.
- Fresh recomputation reproduced all three selected payloads, their baseline
  input identity, implementation hashes and exact generated HTML bytes.
  See `validation.json`.
- Installed Microsoft Edge, headless against local files, passed 224 assertions
  for recurring constructions, 504 for compatibility and eight for identity.
  Coverage includes all families/pairs/comparisons, all 48 parameter settings,
  support filters, empty search and clearing stale identity criteria. The same
  session checked the R-5 view separately (72 assertions).
- Screenshots were inspected for rendering. Browser instrumentation used copies
  in the chat scratch directory, not edits to saved research artifacts.

The browser result is in `browser-validation.json`. `browser-check.ps1` preserves
the test harness, subsequently sanitized and parameterized for public use.
It requires PowerShell 7 and an installed Chromium-based browser; repository
location is resolved from the script, scratch defaults to system temp, and
external locations can be supplied as parameters. Original local script bytes
are retained privately outside the repository. The MO-010B `privacy-review`
record distinguishes that script from its public revision and new validation.
The Python builders themselves use portable paths. The first headless-test
attempt hit a locked redirected-output file; the harness was corrected to
read shared output and await its result marker. The completed retry passed.
An earlier interactive browser-preview attempt stalled and supplied no
validation evidence. Scope of validation is extraction logic, determinism
and UI behavior, not formal mathematical proof checking.

## Attribution and tools

- `Codex (GPT-6 family; exact runtime model identifier not exposed):OpenAI:analysis,
  implementation, source comparison and research drafting`.
- `functions.exec:tool orchestration and result inspection`.
- `exec_command / PowerShell:local read-only inspection, scoped execution and artifact copying`.
- `apply_patch:new scoped code, tests and research records`.
- `request_permissions:session-scoped writes to the human-authorized new paths`.
- `mcp__codex_app__update_running_summary:progress labeling`.
- `view_image:local screenshot inspection`.
- `mcp__cua_repl:earlier unsuccessful interactive preview attempt; no validation result`.
- `uv:use of the existing Python environment with --no-sync and a writable scratch cache`.
- `Python standard library:streaming, hashing, propositional evaluation and deterministic analysis`.
- `pytest:focused tests`; `Ruff:scoped lint/format checks`; `ty:scoped type checks`.
- `Microsoft Edge:headless local HTML execution and screenshots`.

No new third-party package was introduced. Corpus contributors retain the
source-local attribution embedded in evidence and views. Melis is attributed
through the existing project notes; SE identity documents provide conceptual
context, not independent mathematical evidence. Source comments and their
historical assertions remain explicitly separate from new observations.
