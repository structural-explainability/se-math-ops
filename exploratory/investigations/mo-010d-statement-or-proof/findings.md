# Findings: statement or proof, a Pythagoras pilot

Mathlib snapshot `2026-12-07-6ab08a03` with dependency run
`20261208T002203Z`; set.mm snapshot `2026-12-07-22572c1d`. Script
`origins.py`, evidence `runs/pilot-v1/evidence.json`, which records the
SHA-256 of every input, of the code and of `BRIEF.md`. Definitions,
destinations and predictions are in the brief, written before the run.
Revised after review on 2026-12-23; see "Revision". The brief, script and
evidence are unchanged.

The formalizations are the work of the libraries' contributors. A1:
`Angle/Unoriented/RightAngle`, by Joseph Myers and Daniel Liao. A2 and A2b:
`InnerProductSpace/Basic`, by Zhouhang Zhou, Sébastien Gouëzel and Frédéric
Dupuis (module headers). B1, `cphpyth`: NM, 2008-04-17, revised by SN,
2024-09-22. B2, `pythag`: David A. Wheeler, 2015-06-13.

## Results

T1 is the listed Intermediate Value Theorem (IVT). T2 is the family of its
forms fixed in the brief.

| Theorem            | T1, library rule | T2, library rule | T1 and T2, definition expansion | Independent proof route |
| ------------------ | ---------------- | ---------------- | ------------------------------- | ----------------------- |
| A1, angle          | Both             | Both             | Neither                         | none                    |
| A2, inner product  | Neither          | Proof only       | Neither                         | to 3 T2 members         |
| A2b, inner product | Neither          | Proof only       | Neither                         | to the same 3           |

Following constructors as well changes no classification.

| Theorem           | T1 by proof | T2 by proof | Statement side |
| ----------------- | ----------- | ----------- | -------------- |
| B1, inner product | no          | no          | not measurable |
| B2, angle         | yes         | yes         | not measurable |

"No" and "Neither" mean that no recorded path was found. All four classes of
the brief are kept, with the independent-route result beside them. The
evidence records both for each family member, under each rule.

## Witness paths

One shortest path for each; every edge was looked up in the records.

**A1 to T1, from the statement.** `EuclideanGeometry.angle` →
`InnerProductGeometry.angle` → `Real.arccos` → `Real.arcsin` →
`Real.sinOrderIso` → `Real.sinOrderIso._proof_1` → `Real.bijOn_sin` →
`Real.surjOn_sin` → `intermediate_value_Icc`.

**A1 to T2, from the statement.** `Real.pi` → `Real.exists_cos_eq_zero` →
`intermediate_value_Icc'`.

**A2 and A2b to T2, from the proof.** `norm_add_mul_self` → `norm_add_sq` →
`inner_self_eq_norm_mul_norm` → `Real.sqrt` → `NNReal.sqrt` →
`NNReal.powOrderIso` → `NNReal.powOrderIso._proof_3` →
`Continuous.surjective` → `mem_range_of_exists_le_of_exists_ge`.

**B2 to T1, from the proof.** `coshalfpi` → `sinhalfpilem` → `pire` →
`pilem3` → `ivth2` → `ivth`.

## Predictions scored

| ID | Prediction, as clarified                          | Result | Observation                                                        |
| -- | ------------------------------------------------- | ------ | ------------------------------------------------------------------ |
| P1 | A1 to T1: Both                                    | held   |                                                                    |
| P2 | Shortest statement path has arcsine, `surjOn_sin` | held   | Each lies on every statement path to T1, not only the shortest     |
| P3 | π alone reaches T2, not T1                        | held   | It reaches six T2 members                                          |
| P4 | A1 reaches neither under definition expansion     | held   |                                                                    |
| P5 | A2 to T1: Neither                                 | held   |                                                                    |
| P6 | A2 reaches T2 by proof                            | held   | The shortest path contains `Real.sqrt`; without square roots, none |
| P7 | B1 does not reach T2                              | held   |                                                                    |
| P8 | No "Statement only"                               | held   | No case observed; see "Containment of statement reach"             |

The predictions were informed by reading the same source, so eight out of
eight is a check of that reading more than a test of a theory.

## Routes that undermine the explanation

- **A1, from the statement.** Removing arcsine ends the reach to T1. The
  family is still reached through π. Removing both ends all reach to T2.
- **A1, from the proof.** Removing arcsine does **not** end the reach to T1.
  The proof cites lemmas about arcsine, such as `Real.arcsin_mem_Icc`, which
  reach `Real.sinOrderIso` without passing through the definition of arcsine.
  By the brief's reading rule, the arcsine explanation is incomplete for the
  proof. These lemmas' route is not independent: it runs through
  declarations the statement also reaches.
- **A2 and A2b.** Removing `Real.sqrt` and `NNReal.sqrt` ends all reach to
  T2. Removing arcsine or π changes nothing.

## Reading

This section interprets the results above.

- **In Mathlib, the angle statement inherits the listed IVT from its
  definitions.** The reach is unchanged if A1's proof is replaced, with the
  statement, environment and library rule held fixed.
- **Moving to the inner product removes the listed theorem, not the
  family.** A2's statement reaches no T2 member, but its recorded proof
  does, through square roots. "The IVT disappears" would be true for one
  declaration name and false for the family.
- **Reaching the family is not dependence on the idea.** T2 is a list of
  named declarations. Reaching a member shows that this library's record
  leads there. It does not show that the theorem depends mathematically on
  the intermediate value property, which another construction of square
  roots might not use. Reaching no member does not show independence of the
  idea either, since a proof can use it under another name or inline.
- **The IVT comes in with the theorems that justify definitions.** Under
  definition expansion, A1 reaches neither target: every path passes through
  the proof of a theorem, such as "sine is onto" or "cosine has a zero".
- **B1 and B2 differ in the same direction as A1 and A2 for T1.** They
  agree for T2 only partly: B1 reaches no family member by proof, while A2
  does.

None of this is a causal effect of the formulation. The brief lists the
other differences among the five.

## Square roots: a post-run observation

This was noticed after the results were known. It was not predicted, and no
rule for it was fixed in advance.

- P6 predicted that A2 reaches T2 by proof, "probably by square roots". That
  part concerns Mathlib and is scored above. The comparison with set.mm below
  is the unexpected part.
- B1 also passes through square roots: `cphpyth` → `nmsq` → `sqsqrtd` →
  `sqrtth` → `sqrtthlem` → `sqreu` → `resqrtcl` → `resqrex` ("Existence of a
  square root for positive reals", Mario Carneiro). From there the recorded
  path goes to `01sqrex` → `01sqrexlem4` → `suprcl` → `sup3` → `sup2` → `axsup`,
  the supremum property. No path from B1 to a T2 member was found.
- Mathlib builds square roots from an order isomorphism whose surjectivity
  uses a form of the IVT.

So the same notion is justified by different theorems in the two records.
The paths were found by a separate search of the set.mm proof references,
which is not part of `pilot-v1`. This is one case. A claim about how libraries
justify shared notions would need its own design and predictions.

## Containment of statement reach

**Observed.** In all nine Mathlib cases (three theorems, three rules),
everything reached from the statement is also reached from the proof. The
evidence records this as `reached_by_statement_not_proof` = 0. No "Statement
only" result appears.

**Not claimed.** This is not a general impossibility. A small Lean example,
checked outside this record with Lean 4.37.0-rc2, shows why: with
`def MyTrue : Prop := True`, the theorem `MyTrue` proved by `True.intro` has
`MyTrue` among its type references, and only `True.intro` among its value
references. A statement can name a definition that its proof term does not.
How often this happens in Mathlib was not measured.

**Consequence.** In these cases, "Both" adds little beyond "reached from the
statement", and the independent-route result carries more information. All four
classes are kept, because another theorem could be "Statement only".

## What the pilot shows about the method

- **Statement reach depends on generality.** A2's statement reaches 8,532
  declarations and A2b's 2,571. A2 fixes the real numbers and so names the
  instance `Real.instRCLike`, which alone reaches 8,527; A2b leaves the
  scalars general.
- **Constructors matter for counts.** Following them raises A2b's
  statement reach from 2,571 to 8,203, with no change in classification.
- **One destination name is not enough.** T1 alone and T2 give different
  answers for A2 and A2b.

## Comparability

The export supports proof-origin comparison across the two libraries, with
different granularity. It does not support statement-origin comparison:
set.mm's reference tables belong to proofs. B2's angle hypothesis names `_pi`,
but whether the statement or the proof brings in the IVT cannot be
separated from this record.

## Checks

- `Real.surjOn_sin` refers directly to T1.
- Merged reach for #4 equals MO-010C's: 44, 79, 91 in Mathlib and 25, 63 in
  set.mm.
- Two runs in separate processes gave byte-identical evidence.
- A separate recomputation, sharing no code with `origins.py`, agreed on all
  132 Mathlib class, independence and removal comparisons. That script was
  not kept in the repository.

## Limits

- Five theorems and one destination. Nothing here extends to the 69.
- Statement-origin invariance holds for one environment. It says nothing
  about other definitions, and mathematical necessity was not measured.
- T2 follows docstrings and comments, with a reading step for set.mm.
  Unlisted variants of the IVT are not counted.
- The two listed declarations are different forms, noticed after the run.
  `ivth` has strict inequalities and an open interval;
  `intermediate_value_Icc` has weak inequalities and a closed one. The
  Mathlib form closest to `ivth` is `intermediate_value_Ioo`, which has no
  docstring and so is outside T2. Reach to it was not examined.
- References include what automation inserted.
- Shortest paths are one of possibly several of equal length.
- The original explanation through π was wrong for T1 and was corrected
  before the brief; the correction is recorded there.
- No search for earlier work was completed. No claim of novelty is made.

## Next

For discussion before any extension:

1. Keep the four classes, and report the independent proof route with them.
2. Decide how destinations are chosen when a theorem has several forms.
   This is the subject of a separate design.
3. Decide whether a set.mm statement side is worth building, by mapping
   syntax to definitions.

## Revision

2026-12-23, after the user's review:

- containment of statement reach is stated as an observation, replacing
  "could not occur";
- the four classes are kept, replacing a suggestion to drop them;
- the square-root comparison is marked as a post-run observation, with its
  path;
- reach to the family is separated from dependence on the idea;
- the difference between the two listed forms of the IVT is added.

No result, prediction or score changed.
