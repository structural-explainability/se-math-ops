# MO-010D — Statement or proof: a Pythagoras pilot

Human-requested follow-up to MO-010C (roadmap R-5), 2026-12-23.
Exploratory. Carried out by Claude at the user's request.
Design reviewed and approved by the user before execution, with six
refinements, which are incorporated below.

This brief was written before the script was run on the dependency
records. It is not edited afterwards. The evidence records its SHA-256.

## Question

When a formal theorem reaches another theorem in its library's recorded
references, does the reach begin in what the theorem says or in how it was
proved?

MO-010C merged the two kinds of reference. This pilot separates them for
five formulations of the Pythagorean theorem and one destination, the
Intermediate Value Theorem (IVT). It stops at these five. Extending to the
69 matched theorems of MO-010C needs a separate decision.

## Theorems

| ID  | Library | Formulation                   | Declaration                                                               |
| --- | ------- | ----------------------------- | ------------------------------------------------------------------------- |
| A1  | Mathlib | angle; listed for #4          | `EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two` |
| A2  | Mathlib | inner product, if and only if | `norm_add_sq_eq_norm_sq_add_norm_sq_iff_real_inner_eq_zero`                 |
| A2b | Mathlib | inner product, one direction  | `norm_add_sq_eq_norm_sq_add_norm_sq_of_inner_eq_zero`                       |
| B1  | set.mm  | inner product; listed for #4  | `cphpyth`                                                                 |
| B2  | set.mm  | angle                         | `pythag`                                                                  |

**A comparative case study, not a controlled experiment.** The five
differ in more than angle against inner product, so no difference in reach
can be attributed to the formulation alone:

- objects: points of a Euclidean affine space (A1), vectors (A2, A2b, B1),
  points of the complex plane (B2);
- scalars: real (A1, A2), real or complex (A2b), a subfield of the complex
  numbers (B1);
- logical form: an equivalence (A1, A2), one direction (A2b, B1, B2);
- conditions: distinct points (B2), none (the others);
- angle: unsigned (A1), signed (B2);
- proof: each was written separately, by different people, with different
  lemmas and automation;
- library: foundations, granularity, and what counts as a reference.

## Destinations

**T1, the listed IVT.** Mathlib `intermediate_value_Icc`; set.mm `ivth`.
These are the declarations each library's own list names for #79.

**T2, the IVT family.** Fixed here, before execution, from source text.

Mathlib: every declaration in `Mathlib/Topology/Order/IntermediateValue.lean`
whose own docstring contains "intermediate value theorem", ignoring case.
Ten declarations:

1. `intermediate_value_univ₂`
2. `IsPreconnected.intermediate_value₂`
3. `IsPreconnected.intermediate_value`
4. `intermediate_value_univ`
5. `mem_range_of_exists_le_of_exists_ge`
6. `intermediate_value_Icc` (T1)
7. `intermediate_value_Icc'`
8. `intermediate_value_uIcc`
9. `ContinuousOn.surjOn_Icc`
10. `ContinuousOn.surjOn_uIcc`

Left out by the rule: variants in the same module without such a docstring,
such as `intermediate_value_univ₂_eventually₁` and `intermediate_value_Ico`,
and consequences such as `Continuous.surjective`.

set.mm: every theorem whose comment contains "intermediate value theorem",
ignoring case, and which states the IVT itself for a continuous function
on an interval. Five labels: `ivth` (T1), `ivth2`, `ivthle`, `ivthle2`,
`ivthALT`. Four other labels match the phrase and are left out by reading:
`ivthlem3` (a lemma for `ivth`), `volivth` (volumes), `dvivth`
(derivatives) and `signsply0` (roots of a polynomial).

The two T2 lists follow different rules, so family results are not
compared as counts.

## Recorded edges

For a Mathlib declaration `n`, the export gives `type_refs(n)`,
`value_refs(n)` and, for an inductive type, `constructors(n)`. For a set.mm
proof it gives `proof_references(n)`.

- **Statement-origin reach** of theorem `t`: everything reached when the
  first edge is in `type_refs(t)`.
- **Proof-origin reach** of `t`: everything reached when the first edge is in
  `value_refs(t)`.

The start `t` itself is never entered again. A destination counts as
reached when it is entered, including by the first edge.

## Traversal rules after the first edge

| Rule                                   | Edges followed from a node `n`                                          |
| -------------------------------------- | ----------------------------------------------------------------------- |
| **Library** (primary)                  | `type_refs(n)` and `value_refs(n)`, for every kind, as in MO-010C         |
| **Library with constructors**          | the same, and `constructors(n)`                                         |
| **Definition expansion**               | `type_refs(n)`; `constructors(n)`; and `value_refs(n)` only if the recorded kind of `n` is `def` or `opaque` |

Definition expansion in full:

- a theorem is entered and its type is followed, but its proof is not;
  this includes the auxiliary theorems (`_proof_`) that Lean separates from
  a definition's body, and instances that Lean records as theorems;
- a definition, including an instance or abbreviation recorded as `def`, is
  followed through its type and its body;
- an inductive type or structure is followed through its type and its
  constructors, and a constructor through its type, which carries the
  fields;
- axioms, recursors and quotient constants have no value and are followed
  through their types;
- a name outside the extracted roots (Lean core, Batteries) has no record
  and ends the path.

This rule was called "Meaning" in the design. It was renamed because it
follows recorded definitions mechanically; it does not measure meaning.

## Classification

For each Mathlib theorem, destination and rule: **Statement only**,
**Proof only**, **Both** or **Neither**. A family result is the "any member"
aggregate of its members' results, which are recorded one by one first.

**Independent proof route.** Let `S` be the declarations reached from the
statement under the same rule. For one destination `d`, an independent
route is a proof-origin path to `d` whose intermediate declarations all lie
outside `S`. The destination `d` is exempt from `S`, since otherwise no
destination classified Both could have one. Every other declaration in `S`,
including other family members, stays excluded. Each destination is
evaluated alone, and then the family is summarized.

## What a result says

- **Recorded dependency:** a direct reference in the export.
- **Inherited dependency:** reach through one or more intermediate
  declarations.
- **Invariance of statement-origin reach:** it is unchanged when the
  theorem's proof is replaced, with the statement, the environment and the
  traversal rule held fixed. That holds by definition, since the proof is not
  consulted. It says nothing about other definitions, other libraries or
  other statements of the theorem.
- **Mathematical necessity** is not measured, and no result is reported as
  one. "Neither" means that no recorded path was found.

## Comparability

- Proof-origin reach is recorded in both libraries, with different
  granularity.
- Statement-origin reach is not measurable from the set.mm record. Its
  reference tables belong to proofs, and its definitions carry none. The
  set.mm results are reported as reached or not reached by proof, with the
  statement side "not measurable", never "Neither".

## Already observed before this brief

- A1 reaches T1 (MO-010C `snapshot-v1`); its origin was not examined.
- B1 does not reach T1 (same run).
- B2 must reach T1: its proof references include `lawcos`, whose recorded
  reach includes #79.
- Mathlib's declarations for Cauchy–Schwarz (#78) reach no listed theorem.
- Read in the pinned Mathlib source: `angle` is defined by `arccos`,
  `arccos` by `arcsin`, `arcsin` by `sinOrderIso`, which uses `bijOn_sin`,
  which uses `surjOn_sin`, whose proof names `intermediate_value_Icc`;
  `Real.pi` is defined from `exists_cos_eq_zero`, whose proof names
  `intermediate_value_Icc'`; `NNReal.sqrt` is defined by `powOrderIso`, which
  uses `Continuous.surjective`, whose proof names
  `mem_range_of_exists_le_of_exists_ge`.

A correction made during design: the investigator had first explained
A1's reach to T1 through π. The source shows that π uses another member of
the family.

## Predictions

Made by Claude on 2026-12-23, in the design given to the user before
approval, after the source reading above. They are informed by that
reading and are not blind. The wording and confidence are as given then.

| ID | Prediction                                                                  | Confidence |
| -- | --------------------------------------------------------------------------- | ---------: |
| P1 | A1 to T1, library rule: Both                                                |        95% |
| P2 | A1's statement path to T1 goes through `arcsin` and `surjOn_sin`              |        85% |
| P3 | π alone reaches T2 but not T1                                               |        75% |
| P4 | A1 reaches neither target under the meaning rule                            |        85% |
| P5 | A2 to T1: Neither                                                           |        80% |
| P6 | A2 does reach T2 through its proof, probably by square roots                |        65% |
| P7 | B1 does not reach T2                                                        |        80% |
| P8 | No "Statement only" result appears                                          |        90% |

No prediction was made about whether A2's statement reaches T2.

### Clarifications, recorded before execution

These fix how each prediction is scored. They change no prediction and no
confidence.

- **P2** predicts the **shortest path**: the one shortest statement-origin
  path to T1 that the script reports, under the library rule, contains both
  `Real.arcsin` and `Real.surjOn_sin`. It does not predict that every path does.
  Existence of some path through both follows if P2 holds and is reported
  separately. Whether every path does is tested by blocking and carries no
  prediction.
- **P3** starts at `Real.pi` and follows its type and value under the library
  rule.
- **P4** refers to the rule now named definition expansion, for both
  origins and both T1 and T2.
- **P5** refers to the library rule.
- **P6** is scored in two parts. The confidence belongs to the first: A2
  reaches at least one T2 member by proof under the library rule. "Probably
  by square roots" had no confidence of its own; it is reported as whether the
  shortest such path contains `Real.sqrt` or `NNReal.sqrt`.
- **P8** covers A1, A2 and A2b, both targets, under all three rules.
- **A2b** and **B2** were added with the design and have no predictions of
  their own.

## Search for routes that undermine the explanation

For each Mathlib theorem and origin, under the library rule, reach to T1 and
T2 is recomputed with these declarations removed, alone and in every
combination: arcsine (`Real.arcsin`), π (`Real.pi`), square root
(`Real.sqrt` and `NNReal.sqrt`).

| Result                              | Reading                                                                |
| ----------------------------------- | ---------------------------------------------------------------------- |
| P5 and P6 both hold                 | The other formulation avoids the listed theorem, not the family        |
| A2 reaches neither                  | Consistent with the formulation explanation, in this case              |
| A2 reaches T1                       | The formulation explanation fails in this case                         |
| A1 reaches T1 with arcsine removed  | The arcsine explanation is incomplete                                  |

## Checks

- `Real.surjOn_sin` has a direct value reference to T1.
- With both origins merged, the listed theorems reached from #4 equal those
  recorded in MO-010C: 44, 79, 91 in Mathlib; 25, 63 in set.mm.
- Every edge of every reported path is looked up again in the records.
- Two runs in separate processes give identical evidence.

## Inputs

- Mathlib snapshot `2026-12-07-6ab08a03`, dependency run `20261208T002203Z`.
- set.mm snapshot `2026-12-07-22572c1d`.
- MO-010C `runs/snapshot-v1/evidence.json`, read only.
- Python standard library and MO-010C's `two_libraries.py`, unchanged.

No Lean run, no new corpus, and no change to earlier investigations,
theories or pages. No claim of novelty is made.

Model and tool disclosure: `claude-opus-5-6:Anthropic:design, source
reading, implementation, analysis and drafting`; `Claude Code:local file
access and execution`.
