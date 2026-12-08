# MO-009: Exploratory structural analysis

Date: 2026-12-07. Status: exploratory findings and local instrument, for review.
This is not a registered confirmatory experiment or proof-verification result.

Open **[the structural observatory](runs/final-v2/observatory.html)** in a browser.
It is self-contained and works without a server. The 41.8 MB file contains all
122,001 statements, their recorded dependency edges, expressions, comments,
source-local credits and bibliography tags. Network access is used only if a
reader follows a source link. Pinned source links identify the acquired revision;
the separate current Metamath rendering may differ.

The observatory provides label/expression search, kind/section filters, paginated
direct references and reverse users, bounded transitive traversal in either
direction, on-demand co-occurrence, dependency-count distribution, frequent and
rare pairs, exact repeated dependency sets and cross-section references. The
diagram shows at most 20 relationships; tables expose the larger selection.

**Validation limitation:** generated JavaScript passed a runtime smoke test using
a minimal DOM test double. Actual browser layout and accessibility were not
validated: the browser tool stalled and a headless Edge attempt produced no
screenshot. This limitation does not affect the separately tested Python counts.

## Research record

- [Human brief](BRIEF.md), preserved verbatim.
- [Observations and interpretations](findings.md).
- [Methods, parameters and evidence limitations](methods.md).
- [Follow-up questions and proposed interface needs](follow-up.md).
- [Execution, checks, resources and disclosure](execution.md).
- [Final analytical output](runs/final-v2/analysis.json).
- [Run timings](runs/final-v2/metrics.json) and [reproduction check](reproduction-check.json).

The initial 100-label run and subsequent 300-label run remain under `runs/`.
`final-v2` adds explicit counts of absent and rare pairs and uses the conventional
median for even-size inputs. The acquired corpus has an odd number of proofs,
so this median correction does not change its observed median.

## Reproduce locally

From the repository root, using the existing environment:

```shell
uv run --no-sync python -m se_math_ops.exploration.structural --input corpus/derived/metamath-set-mm/2026-12-07-22572c1d --manifest corpus/manifests/metamath-set-mm/2026-12-07-22572c1d.acquisition.toml --output exploratory/investigations/mo-009-structural-analysis/runs/my-new-run --vocabulary 300
uv run --no-sync python -m se_math_ops.exploration.structural --input corpus/derived/metamath-set-mm/2026-12-07-22572c1d --label addcom --limit 10000
uv run --no-sync python -m se_math_ops.exploration.structural --input corpus/derived/metamath-set-mm/2026-12-07-22572c1d --label syl --reverse --limit 10000
uv run --no-sync python exploratory/investigations/mo-009-structural-analysis/reproduce.py
node tests/structural_page_smoke.cjs exploratory/investigations/mo-009-structural-analysis/runs/final-v2/observatory.html
```

Choose a new output directory: the builder refuses to replace existing runs.
No acquisition, normalization, registry change, package install or Git command is
required. `--no-sync` also avoids invoking the project's VCS-based build hook.

The independently executable analysis lives in
`src/se_math_ops/exploration/structural.py`; the page generator is
`src/se_math_ops/visualization/structural_page.py`. The shared CLI and existing
observatory pages were not modified.
