# Lean

Runners and Lean scripts for checking the pinned Mathlib snapshot with
Mathlib's own tooling. Design, tiers, commands and estimates:
[docs/en/verification.md](../docs/en/verification.md).

Tiers A and B ran on 2026-12-07 (run `20261207T214500Z`), and the
dependency runner on the same artifacts (run `20261208T002203Z`); tiers C
and D are prepared.

| File                             | Purpose                                                 |
| -------------------------------- | ------------------------------------------------------- |
| `Invoke-MathlibVerification.ps1` | Tiers A to D; plan mode unless `-Execute`               |
| `Invoke-MathlibDependencies.ps1` | Declaration references; independent of verification     |
| `MathOpsLean.psm1`               | Shared preflight, step execution and evidence functions |
| `MathOpsAxiomAudit.lean`         | Axioms of every declaration, recorded and recomputed    |
| `MathOpsDependencies.lean`       | Constants each declaration's type and value refer to    |

Lean runs under elan in a workspace outside this repository. Python
reads the evidence only: `uv run se-math-ops mathlib evidence`.
