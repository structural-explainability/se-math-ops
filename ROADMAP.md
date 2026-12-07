# Roadmap

> Build the instrument, then let candidate mechanisms emerge from evidence.

The roadmap is prospective. Findings change it.
There are no artificial completion deadlines.

## Backlog

| ID     | Task                                                   | Depends on     | State                     |
| ------ | ------------------------------------------------------ | -------------- | ------------------------- |
| MO-001 | Establish repository and reconcile SE conventions      | -              | Done, for review          |
| MO-002 | Review Melis and subsequent proof-planning scholarship | -              | In progress (exploratory) |
| MO-003 | Review mathematical knowledge graph implementations    | -              | Open                      |
| MO-004 | Establish scholarly provenance requirements            | MO-003         | Started                   |
| MO-005 | Acquire and inventory mathematical corpora             | MO-001         | Metamath done             |
| MO-006 | Implement corpus normalization and validation          | MO-005         | Metamath structural done  |
| MO-007 | Build initial corpus observatory                       | MO-005         | Metamath inventory done   |
| MO-008 | Explore cancellation mechanisms                        | MO-002         | Open (exploratory)        |
| MO-009 | Investigate mechanism representations                  | MO-002, MO-006 | Open                      |
| MO-010 | Investigate structural correspondence                  | MO-009         | Open                      |
| MO-011 | Investigate compatible recomposition                   | MO-009         | Open                      |
| MO-012 | Establish formal experimental isolation and evaluation | MO-001         | Open                      |
| MO-013 | Investigate historical cross-domain discoveries        | MO-010         | Open                      |

## Next Actionable Infrastructure Tasks

1. Integrate an external Metamath proof verifier
   (`configs/verifiers.toml`) and record its result in the inventory.
2. Dependency-graph view: neighborhood explorer around a statement,
   from `statements.jsonl` (no new dependency required).
3. Provenance network view: contributors, bibliography tags, statements.
4. Submission and review validator for `investigations/`.
5. Verify license, version and acquisition route for Mathlib,
   then NaturalProofs; register pinned versions.
6. Decide durable archival for acquired CC0 bytes (e.g. Zenodo).
7. Adopt the record-integrity checker once finalized in the SE pilot.
