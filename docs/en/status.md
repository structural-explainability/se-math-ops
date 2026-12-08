# Status

As of 2026-12-07. Mirrors `uv run se-math-ops status`.

## Implemented

Code with automated tests, run on acquired data.

| Capability                                                                          | Command                                              |
| ----------------------------------------------------------------------------------- | ---------------------------------------------------- |
| Versioned corpus registry                                                           | `se-math-ops corpus list`                            |
| Dry-run acquisition plan (no network)                                               | `se-math-ops corpus plan <id>`                       |
| Pinned acquisition with size, Git blob and SHA-256 checks; budget; manifest         | `se-math-ops corpus acquire <id>`                    |
| Verification of local bytes                                                         | `se-math-ops corpus verify <id>`                     |
| Metamath structural parsing                                                         | `se-math-ops metamath inventory`                     |
| Metamath structural validation (not proof checking)                                 | same                                                 |
| Source-local attribution extraction (credits, bibliography tags, cross-references)  | same                                                 |
| Interactive Metamath inventory page                                                 | `se-math-ops observatory build`                      |
| Archive acquisition with per-file pins (size, Git blob id) and checksum file        | `se-math-ops corpus pin <id>`, `corpus acquire <id>` |
| Lean 4 source scanning: modules, imports, scopes, declarations (not elaboration)    | `se-math-ops mathlib inventory`                      |
| Lean structural validation: imports resolve, acyclic, reachable from roots, headers | same                                                 |
| Mathlib attribution: header authors and years, cited works, theorem lists           | same                                                 |
| Interactive Mathlib inventory page                                                  | `se-math-ops observatory build`                      |
| Reading and checking Lean verification evidence (runs no Lean)                      | `se-math-ops mathlib evidence`                       |
| Mathlib verification, tiers A and B ([Lean Verification](verification.md))          | `lean/Invoke-MathlibVerification.ps1`                |
| Mathlib declaration references ([Lean Verification](verification.md))               | `lean/Invoke-MathlibDependencies.ps1`                |

## Proposed

| Capability                                                                                                             | Where it will live                     |
| ---------------------------------------------------------------------------------------------------------------------- | -------------------------------------- |
| Proof checking with an external Metamath verifier                                                                      | `configs/verifiers.toml`               |
| Mathlib tiers C and D (prepared; see [Lean Verification](verification.md))                                             | `lean/`                                |
| NaturalProofs, LeanDojo, Mizar, AFP                                                                                    | `configs/corpora.toml`                 |
| Dependency graph and provenance network views                                                                          | `visualization`                        |
| Candidate mechanism extraction and representation                                                                      | `extraction`, `representation`         |
| Correspondence, decomposition, composition                                                                             | matching packages                      |
| Embeddings and projections                                                                                             | `configs/embeddings.toml`              |
| Investigator adapters                                                                                                  | `configs/models.toml`, `investigators` |
| Submission and review validation                                                                                       | `schemas/`                             |
| PROV-O and nanopublication export                                                                                      | `provenance`                           |
| Formal record tooling                                                                                                  | `contracts/RECORD_PRESERVATION.md`     |

## Verified Findings

None.
