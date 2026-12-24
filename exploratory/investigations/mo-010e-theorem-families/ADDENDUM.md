# MO-010E — Addendum: treatments of rules D and C

2026-12-23. Written after the comparison of the two assessments and **before
any dependency reach was computed**. The user approved these decisions on
2026-12-23. The brief and both classifications are unchanged; this file adds
to them.

Prepared by Claude, who is Reader 1.

## Decisions

1. Both original assessments stay as they are.
2. The registered analysis uses each reader's original answers. For 15
   declarations this conflicts with the direction the brief requires in I3.
   The conflict is stated wherever those results appear.
3. A separate sensitivity analysis leaves out links supported only by rule D.
4. A separate record accepts the clipping rule (rule C) for 12 declarations.
5. The analysis with same-object links only is reported on its own.
6. Both readings of direction are written out below.
7. The conditions on a change of object may admit artificial encodings. That
   observation is kept, and refining the conditions is left open.
8. Original agreement, later adjudication, and the resulting changes in
   settlement are reported as three separate things.

## Direction

Φ and Ψ are statements about an object, and T is a change of object. "Φ gives
Ψ by T" was read in two ways:

| Reading            | Expression                  | Used by                                     |
| ------------------ | --------------------------- | ------------------------------------------- |
| **Pulled back**    | for every X, Φ(T(X)) ⇒ Ψ(X) | The brief's definition                      |
| **Pushed forward** | for every X, Φ(X) ⇒ Ψ(T(X)) | Reader 2, for `changed_from_reference` by D |

If T undoes itself, so that T(T(X)) = X, the two are equivalent: put T(X) for
X. The instructions' example was the transpose, which undoes itself, so it did
not separate them.

For rule D, let D(S) = {m : m > 0, and m ≤ s for some s in S}, and let Φ(S)
say that S is infinite.

- **Pulled back**: (for every S, Φ(D(S)) ⇒ Ψ(S)) holds exactly when (for every
  S, Φ(S) ⇒ Ψ(S)), because D(S) is infinite exactly when S is. So D adds
  nothing to the same-object link.
- **Pushed forward**: (for every S, Φ(S) ⇒ Ψ(D(S))) holds for every Ψ that is
  true of the positive integers, because D(S) is then all of them.

Both are proved in `changed_objects.lean`.

## Treatments

| Name                  | Reader 1                 | Reader 2                 | Largest family |
| --------------------- | ------------------------ | ------------------------ | -------------- |
| **Registered**        | original answers         | original answers         | I3             |
| **Rule D excluded**   | original answers         | without links by D alone | I3             |
| **Clipping accepted** | with the clipping record | original answers         | I3             |
| **Both adjustments**  | with the clipping record | without links by D alone | I3             |
| **Same object only**  | original answers         | original answers         | I3-same        |

Only the first is the registered result. Predictions are scored on it alone,
as the brief says. The third is included so that the effect of each adjustment
can be seen separately.

**Excluding rule D.** In the 17 rows whose change of object is D, the answer
to `changed_from_reference` is replaced by `no` for this analysis. No other
answer in those rows rests on D. Of the 17, 16 were `yes` and one (`PS07`) was
`unsure`. The exclusion takes 15 declarations out of Reader 2's I3. The other
two are `PS02`, which is in no family, and `PS07`, which leaves the wide
family only.

**Each treatment** covers the eight conclusions, over I1 to I3 (primary) and
over I2 and I3 (secondary), under shared and varying rules, with the narrow
and wide bounds and I4 as in the brief.

## Clipping record

`reconsideration-clipping.csv` is Reader 1's reconsidered view of one question,
`changed_to_reference`, for 12 forms of the intermediate value theorem. The
original answers were `no`. The other direction was already `yes` for both
readers, so each declaration would enter I3.

It was written with Reader 2's answers in view. It is an adjudication, not a
second independent opinion, and does not count as agreement.

| Support                | Declarations                                                    |
| ---------------------- | --------------------------------------------------------------- |
| Formally checked core  | `Continuous.surjective`                                         |
| Mathematical reasoning | the other 11: the primed form, the two on a set, and eight rays |

**What Lean checked.** For the increasing form: the clipped function has both
limits; if it is surjective, the original function takes every value between
its endpoints; and clipping keeps continuity. The proofs do not apply
`Continuous.surjective` itself to the clipped function.

**What rests on reasoning.** For the other 11, the argument in each row: which
end supplies the limit, whether the order of values is reversed, and, for the
open rays, that the omitted value is taken at the endpoint. For all 12, that
[a, b] and the closed span of the end values are spaces of the kind Mathlib's
statements require. A closed interval in a dense, conditionally complete order
is again one, with the order topology.

**Vacuous case.** The rule is applied when f(a) ≤ f(b). Otherwise the
reference asks for values in an empty interval and holds without an argument.
Comparing two given values does not test whether either theorem's conclusion
holds.

## Artificial encodings

For any statement "for every number m, ψ(m, S)" about a set S, let
E(S) = {n : ψ(m, S) for every m ≤ n}. Then E(S) is infinite exactly when the
statement is true of S. This holds in the **pulled back** reading, so
correcting the direction does not remove it.

The brief's second condition, that a change not depend on whether either
statement holds, may or may not exclude it. No answer in either assessment
uses such a rule. **What the conditions should be is an open question of
method.** This study does not settle it, and does not change the conditions.

## Known before this run

- The eight outcomes at I1, from MO-010C.
- #67 reaches `prmunb` in set.mm, so #67 to #11 is unsettled once I3 is
  allowed.
- #4 reaches none of `ivth`, `ivth2`, `ivthle`, `ivthle2` or `ivthALT` in
  set.mm.
- Which declarations each treatment adds or removes, from the comparison.

Whether any source reaches a declaration affected by rule D or rule C, other
than its own forms, has not been examined.

## Records before the run

| File                                   | SHA-256                                                            |
| -------------------------------------- | ------------------------------------------------------------------ |
| `BRIEF.md`                             | `a34529027baba1c210ca3c8438a360522cca88645e7fca8e277b638812700a62` |
| `classification-claude.csv`            | `81e25688e8c9312af011e14187debc1529932c59676e88dc6734d51e9c990766` |
| `classification-claude-supplement.csv` | `ebb628c4040f71d6814f9a39152b14f88e61cd2282fa83c554f9df01e15edcb1` |
| `reader-2/RESPONSES.csv`               | `2873132c588dcd7ebf9f3f756851e4bd0cc514fd046c62f180da6033d6415719` |
| `reader-2/NOTES.md`                    | `890875715e2ea50311e8631c0e4cb547c8870955501a2c599870f8967ad31fab` |
| `COMPARISON.md`                        | `a9cae6038e45e8af3c021c898b1a6d39fca25ec6cf57d902ac608d729a11955f` |
| `disagreements.csv`                    | `3c46c340f4598b16082c3096539e461db0d952c14ec624ea7a21a09efef29d1e` |
| `changed_objects.lean`                 | `bcee741b0d03a358b8c16a3d2022f5d7445dd34ef82924e6d64f26c78b21b376` |
| `reconsideration-clipping.csv`         | `d8ec9fff0e216d4fda3d64bebfb46b1bd47742e155e3fdc79a671268bab631d9` |
| `compare.py`                           | `04d9eb6b2a5cb356e51edf44f189164f14aa2bca30e2ff8b2e9c14cb60ef4ca8` |
| `reach.py`                             | `d6155b357f8454ef8aca898e1f20cf8df8b0a4a8361bd1369eb8402e01d5cd0c` |
| `recheck.py`                           | `f46ba0d00449ad729ed6f407a846c715dda0c3e8b77368caccb48ff0095207dc` |

`reach.py` had been run only on its self-test, which reads no dependency
data. This file's own hash is recorded in the run's evidence.

Model and tool disclosure: `claude-opus-5-6:Anthropic:adjudication, analysis
scripts and drafting`; `Claude Code:local file access and execution`.
