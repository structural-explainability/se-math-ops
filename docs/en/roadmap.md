# Roadmap

The roadmap is prospective and changes with evidence.
The repository [ROADMAP.md](https://github.com/structural-explainability/se-math-ops/blob/main/ROADMAP.md)
holds the backlog; this page summarizes it.

## Backlog

| ID     | Task                                                   | State                                                  |
| ------ | ------------------------------------------------------ | ------------------------------------------------------ |
| MO-001 | Establish repository and reconcile SE conventions      | Done, for review                                       |
| MO-002 | Review Melis and subsequent proof-planning scholarship | In progress (exploratory)                              |
| MO-003 | Review mathematical knowledge graph implementations    | Open                                                   |
| MO-004 | Establish scholarly provenance requirements            | Started: three-relation model; source-local extraction |
| MO-005 | Acquire and inventory mathematical corpora             | Metamath done; others open                             |
| MO-006 | Implement corpus normalization and validation          | Metamath structural done; proof checking open          |
| MO-007 | Build initial corpus observatory                       | Metamath inventory done                                |
| MO-008 | Explore cancellation mechanisms                        | Open (exploratory)                                     |
| MO-009 | Investigate mechanism representations                  | Open                                                   |
| MO-010 | Investigate structural correspondence                  | Open                                                   |
| MO-011 | Investigate compatible recomposition                   | Open                                                   |
| MO-012 | Establish formal experimental isolation and evaluation | Open                                                   |
| MO-013 | Investigate historical cross-domain discoveries        | Open                                                   |

## Proposed Research Tasks

Proposed 2026-12-07 after MO-009 and its follow-ups
([recoveries of documented results](https://github.com/structural-explainability/se-math-ops/blob/main/exploratory/investigations/mo-009-structural-analysis/recoveries.md)).

| ID  | Task                                                                  |
| --- | --------------------------------------------------------------------- |
| R-1 | Benchmark of results each library documents about itself, with credit |
| R-2 | `$d` conditions and statement interfaces in the Metamath records      |
| R-3 | Usage-weighted references for co-occurrence and family analyses       |
| R-4 | Mathlib axiom audit and declaration dependency extraction             |
| R-5 | The same theorem in set.mm and Mathlib, compared structurally         |
| R-6 | An earlier set.mm revision: the `addcom` axiom-to-theorem change      |
| R-7 | Revision series: identity and attribution under real transformations  |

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

There are no completion deadlines.
