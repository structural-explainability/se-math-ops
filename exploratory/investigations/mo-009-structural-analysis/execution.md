# Execution record and disclosure

Public portability correction: the cache-location example below is normalized
to a caller-supplied location. Pre-correction bytes are retained privately outside
the repository; this is not a new execution. See the MO-010B `privacy-review`
record for the correction scope and hash provenance.

Date: 2026-12-07, America/Chicago. Local drafting and computation only.

No Git commands, staging, commits, tags, pushes, downloads, package installs,
paid computation or external model API calls were initiated.

## Context and investigator

The human requested exploratory analysis of the acquired Metamath corpus and
interactive analytical views, preserving attribution and concurrent second-corpus
work.
The pasted task is included in `BRIEF.md`.
Additional human instructions prohibited all Git use and
specified the existing local project.

Read before implementation: repository `AGENTS.md`, README, architecture,
methodology, roadmap, decisions, normalized inventory and manifest, parser,
inventory builder, existing visualization implementation, relevant tests and
MO-002 exploratory notes.
This was a context-informed investigation, not an independent or
blinded model experiment. No subagents were used.

Model disclosure, in model:provider:role form:

- `Codex (GPT-6 family; exact runtime model identifier not exposed):OpenAI:implementation,
exploratory analysis and research drafting`.

Tools, in tool:role form:

- `functions.exec:tool orchestration`.
- `exec_command:local PowerShell reads, Python/Node computation and checks`.
- `apply_patch:creation and revision of new investigation-owned source/tests/records`.
- `request_permissions:write access to the human-designated project outside the chat sandbox`.
- `mcp__codex_app__update_running_summary:progress label`.
- `mcp__node_repl__js:unsuccessful attempts to load Playwright for browser validation`.
- `mcp__cua_repl.js:unsuccessful local browser preview`.
- `write_stdin:local preview-server session cleanup attempt`.

Local programs/libraries: uv, Python 3.15.0 standard library, pytest, Ruff, ty,
Zensical, Node.js v24.22.3, and an unsuccessful headless Microsoft Edge attempt.
The computer-use skill documentation was consulted during preview recovery;
no Windows UI input automation was performed.

## Files created

No existing project source, documentation, registry or normalization files were
edited. New implementation/test files:

- `src/se_math_ops/exploration/structural.py`
- `src/se_math_ops/visualization/structural_page.py`
- `tests/unit/test_structural.py`
- `tests/structural_page_smoke.cjs`

New research record under this directory:

- `BRIEF.md`, `README.md`, `findings.md`, `methods.md`, `follow-up.md`, `execution.md`
- `reproduce.py`, `reproduction-check.json`, `file-hashes.json`
- `runs/baseline-v1/{analysis.json,observatory.html,metrics.json}`
- `runs/vocabulary-300-v1/{analysis.json,observatory.html,metrics.json}`
- `runs/final-v2/{analysis.json,observatory.html,metrics.json}`

Temporary browser/profile and isolated documentation-check files were placed in
the chat's scratch workspace, not the project source. uv/pytest/Ruff may update
their normal caches. Research runs are append-only at the directory level; the
builder refuses existing output directories.

## Commands and validation

All Python commands ran through `uv`. Because the default sandbox cache initially
reported access-denied retries, subsequent invocations used the prefix:

```powershell
uv --cache-dir <scratch-cache-directory> run --no-sync
```

The commands below show the remainder after that prefix where appropriate.
Read-only `Get-Content`, `Get-ChildItem`, `rg --files`, JSON inspection and file
hashing were used to inspect the project and actual results.

### Analysis commands

```shell
python -m se_math_ops.exploration.structural --input corpus/derived/metamath-set-mm/2026-12-07-22572c1d --manifest corpus/manifests/metamath-set-mm/2026-12-07-22572c1d.acquisition.toml --output exploratory/investigations/mo-009-structural-analysis/runs/baseline-v1
python -m se_math_ops.exploration.structural --input corpus/derived/metamath-set-mm/2026-12-07-22572c1d --manifest corpus/manifests/metamath-set-mm/2026-12-07-22572c1d.acquisition.toml --output exploratory/investigations/mo-009-structural-analysis/runs/vocabulary-300-v1 --vocabulary 300
python -m se_math_ops.exploration.structural --input corpus/derived/metamath-set-mm/2026-12-07-22572c1d --manifest corpus/manifests/metamath-set-mm/2026-12-07-22572c1d.acquisition.toml --output exploratory/investigations/mo-009-structural-analysis/runs/final-v2 --vocabulary 300
python exploratory/investigations/mo-009-structural-analysis/reproduce.py
```

An additional read-only `uv ... python -` inspection loaded the same snapshot,
printed actual comments, hypotheses, credits and closure counts for `id`, `syl`,
`syl5`, `mp2`, `addcom`, `mulcom`, `albii`, `oveq12d`, `ssdifidlprm`, `mdandyv1`
and `mdandyv10`, listed all zero-reference proofs, and checked the raw source hash.

### Automated checks

- `python -m pytest tests/unit/test_structural.py -q`: initial six tests passed;
  the final file contains seven tests after adding an even-median/absent-pair
  regression test.
- `python -m pytest -q`: latest run **80 passed in 0.62 s**.
- `ty check`: latest repository-wide run passed.
- `ruff check .`: latest repository-wide run passed.
- `ruff format --check` on the two new source modules, new Python tests and
  `reproduce.py`: all four already formatted. Formatting was applied only to
  these new files, not concurrent work.
- `node tests/structural_page_smoke.cjs exploratory/investigations/mo-009-structural-analysis/runs/final-v2/observatory.html`:
  passed startup, search, kind/section filters, all five neighborhood modes,
  all six pattern views, an empty-result filter and the known `addcom` transitive
  count. This executes the actual generated script against a minimal DOM test
  double; it does not validate browser layout or accessibility.
- Reproduction: analytical JSON and HTML text matched a fresh computation
  exactly after newline normalization; raw source SHA-256 matched. See
  `reproduction-check.json` for hashes and measurements.
- Documentation: `python -m zensical build -f <scratch>/mo009-docs-isolated/zensical.toml`
  passed, “No issues found,” in 0.43 s. This used a copy of the current docs and
  config, with the Python source path made absolute, and generated output only
  in scratch. The project's existing `site/` was not touched.

Tests cover distinct-proof counting despite duplicate references, pairs and
exact-star grouping, crossings, zero/empty graphs, unresolved and duplicate
labels, BFS cycles/diamonds/reverse traversal/truncation, even median and absent
pairs, deterministic ordering, script-embedding escaping, manifest mismatch,
unsupported adapters, CLI queries, input hashes and refusal to overwrite outputs.

### Failures and recovery retained

- Initial `uv run --no-sync python --version` hit sandbox-cache access retries.
  Switching to the explicit writable cache succeeded.
- First lint run found a missing constructor docstring in the new module; fixed.
- Initial full checks during active concurrent changes: 54 passed / one registry
  test failed because Mathlib was no longer “planned”; ty also reported an
  acquisition `BinaryIO` mismatch. Those files were not changed by this work.
  Later repository-wide lint and type checks passed.
- A subsequent full test run had 78 passed / one archive-acquisition test failed
  because two generated tarballs had different hashes. Its helper uses a gzip
  writer without a fixed timestamp; timestamp sensitivity is a plausible cause,
  not a confirmed diagnosis. The isolated test passed, and the final complete
  run passed all 80 tests. No acquisition/test-registry fixes were made here.
- The first JavaScript smoke assertion expected one substring-search result for
  `ssdifidlprm`; the actual eight correctly included its seven hypothesis labels.
  The test expectation was corrected and it also asserts the theorem is present.
- Playwright loading failed in the Node tool session. The browser preview call
  returned `unknown or expired node_repl continuation` after a reported
  1,853.27 seconds. A separate headless Edge process exited without producing a
  screenshot. **Visual browser validation remains incomplete.**
- Zensical rejected `--site-dir`; an absolute output-path config attempt was also
  rejected by its project-root constraint. An isolated copied docs/config tree
  with relative `docs` and `site` paths built successfully.

## Time and resources

| Run                  | Wall seconds | CPU seconds |           HTML bytes |           JSON bytes |
| -------------------- | -----------: | ----------: | -------------------: | -------------------: |
| Baseline, 100 labels |        3.918 |       3.828 |           41,749,672 |              396,015 |
| Expanded, 300 labels |        5.478 |       5.359 |           41,766,687 |              425,044 |
| Final v2, 300 labels |        5.296 |       5.250 |           41,766,759 |              425,130 |
| Reproduction check   |        5.425 |       5.375 | recomputed in memory | recomputed in memory |

The reproduction process peaked at **876,122,112 resident working-set bytes**
(about 835.5 MiB), measured with Windows `GetProcessMemoryInfo`. It held both
existing and recomputed representations; this is not an estimate of browser
memory or the minimum needed for analysis. Original build runs did not measure
memory. The three retained run directories use approximately 126.5 MB combined.
No all-pairs transitive closure or unbounded subgraph enumeration was performed.

These timings describe computation, not total elapsed assistant work. In
particular, the failed browser call consumed about 31 minutes of tool wait time.

## Correction (2026-12-07): `file-hashes.json`

`file-hashes.json` now records each file's SHA-256 and size with LF line
endings, as Git stores it, so the values hold on every checkout. Ten
earlier entries no longer matched:

- seven run and check files (`analysis.json`, `metrics.json`,
  `reproduction-check.json`) had been hashed from CRLF copies; their
  content is unchanged. The JSON byte counts in the table above are
  those CRLF sizes;
- `BRIEF.md`, `findings.md` and `follow-up.md` were revised after the
  first record.

The three `observatory.html` files (not tracked by Git) contain CRLF line
endings. Their content is unchanged, and their values now follow the
same LF rule. `execution.md` changed with this note.

Regenerated by Claude at the maintainer's request.

## Remaining review work

Actual browser rendering/accessibility validation remains outstanding. Scientific
limitations and proposed shared interfaces are explicit in `methods.md` and
`follow-up.md`; none have been silently resolved by a taxonomy, new extraction
claim, or cross-corpus assumption.
