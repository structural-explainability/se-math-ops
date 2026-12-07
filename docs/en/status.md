# Status

As of 2026-12-07. Mirrors `uv run se-math-ops status`.

## Implemented

Code with automated tests, run on acquired data.

| Capability | Command |
| --- | --- |
| Versioned corpus registry | `se-math-ops corpus list` |
| Dry-run acquisition plan (no network) | `se-math-ops corpus plan <id>` |
| Pinned acquisition with size, Git blob and SHA-256 checks; budget; manifest | `se-math-ops corpus acquire <id>` |
| Verification of local bytes | `se-math-ops corpus verify <id>` |
| Metamath structural parsing | `se-math-ops metamath inventory` |
| Metamath structural validation (not proof checking) | same |
| Source-local attribution extraction (credits, bibliography tags, cross-references) | same |
| Interactive Metamath inventory page | `se-math-ops observatory build` |

## Proposed

| Capability | Where it will live |
| --- | --- |
| Proof checking with an external Metamath verifier | `configs/verifiers.toml` |
| NaturalProofs, Mathlib, LeanDojo, Mizar, AFP | `configs/corpora.toml` |
| Dependency graph and provenance network views | `visualization` |
| Candidate mechanism extraction and representation | `extraction`, `representation` |
| Correspondence, decomposition, composition | matching packages |
| Embeddings and projections | `configs/embeddings.toml` |
| Investigator adapters | `configs/models.toml`, `investigators` |
| Submission and review validation | `schemas/` |
| PROV-O and nanopublication export | `provenance` |
| Formal record tooling | `contracts/RECORD_PRESERVATION.md` |

## Verified Findings

None.
