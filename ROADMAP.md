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
| MO-005 | Acquire and inventory mathematical corpora             | MO-001         | Metamath, Mathlib done    |
| MO-006 | Implement corpus normalization and validation          | MO-005         | Done for Metamath, Lean   |
| MO-007 | Build initial corpus observatory                       | MO-005         | MM, Mathlib views done    |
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
5. Verify license, version and acquisition route for NaturalProofs;
   register a pinned version (Mathlib done 2026-12-07).
6. Check the Mathlib snapshot with its pinned Lean toolchain
   (`lake exe cache get` then `lake build`), locally and unpaid,
   and record the result beside the source-scan inventory.
7. Cross-corpus correspondence seed: Mathlib's `docs/1000.yaml` keys
   theorems by Wikidata id; look for the same identifiers or names
   in set.mm and NaturalProofs.
8. Decide durable archival for acquired bytes (e.g. Zenodo).
9. Adopt the record-integrity checker once finalized in the SE pilot.

## Proposed Research Tasks

Proposed 2026-12-07 after MO-009 and its follow-ups. Each task deepens
the excavation of what the libraries already hold and gives the
instrument a measurement others can reuse.

| ID  | Task                                                                                                                                                                                                                                                      | Provides                                                                                      | Builds on             |
| --- | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------------- | --------------------- |
| R-1 | Documented-results benchmark: collect results each library documents about itself (set.mm axiom justifications, redundancy proofs, former axioms, `ALT` proofs, aliases; Mathlib deprecated aliases and stated special cases), each with credit and quote | A calibration set; recall for every structural method                                         | MO-009D               |
| R-2 | Add `$d` conditions and the hypothesis/conclusion interface to the Metamath derived records                                                                                                                                                               | Recovery of derivations from `$d`-weakened axioms (`ax13`)                                    | MO-009D misses        |
| R-3 | Weight references by how widely they are used, and repeat the MO-009 co-occurrence and family analyses with weights                                                                                                                                       | Views where mathematical content stands out from shared logical infrastructure                | MO-009                |
| R-4 | Finish the Mathlib axiom audit; run declaration dependency extraction (type and value references)                                                                                                                                                         | Per-declaration axioms and references for Mathlib, kernel-replayed snapshot                   | D-016                 |
| R-5 | Same theorem, two libraries: match set.mm and Mathlib statements through Mathlib's `docs/1000.yaml` and set.mm's theorem lists; compare their dependency structure                                                                                        | Correspondences with ground truth; a measure of what structure persists across formalizations | Infrastructure item 7 |
| R-6 | Acquire an earlier set.mm revision (before 2013-01-03) and compare with the current one                                                                                                                                                                   | The `addcom` axiom-to-theorem change observed directly; attribution across the change         | MO-009C, MO-009D      |
| R-7 | Revision series for both libraries: renames, generalizations, axiom reductions, with attribution carried through each                                                                                                                                     | Identity and attribution under real transformations                                           | R-6                   |

Progress:

- R-1: in progress. MO-009D covers set.mm's documented axiom results.
  MO-010A covers Mathlib's deprecations: all 4,761 aliases that name a
  replacement are recovered, and 1,030 of 1,032 replacements named in the
  attribute resolve, read against Lean's `+typeChanged` marker.
- R-2: `$d` conditions are in the derived records (`disjoint.jsonl`).
  MO-009D snapshot-v2 uses them to recover `ax13`.
- R-4: done. Axiom audit in run `20261207T214500Z`; declaration
  references in run `20261208T002203Z`.
- R-5: started. MO-010C matches 69 theorems through both libraries'
  100-theorems lists and compares their routes: Basel (two proofs),
  Leibniz's series for π (one proof, formalized twice) and e is
  transcendental (a shared step under different labels). It also records
  which steps the sources name, each proof's own part and boundary, other
  forms of the listed facts, whose work each closure stands on and
  when it entered, and four tool pairs, with pages that draw them.

Guiding question for R-5 to R-7: when a theorem is formalized twice or
revised, what in its structure persists, and what changes?
