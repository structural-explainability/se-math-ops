# MO-009B — Compositional compatibility

Exploratory follow-up requested 2026-12-07. Open
`runs/snapshot-v3/observatory.html` for all 80 absent and 418 support-one-or-two
pairs in the fixed MO-009 expanded 300-assertion vocabulary. Evidence includes
endpoint interfaces, exact joint witnesses, source commentary and attribution.

## Methods and observations

Co-occurrence means inclusion in the same distinct recorded proof-reference
table among 48,595 proofs. It is not an assertion that one theorem was applied
to the output of another. Vocabulary and thresholds are held fixed from MO-009.
All 498 low-support pairs are retained, including negative results.

For each pair, three descriptive expectations are computed: global marginal
independence `nA*nB/N`, a sum of that expression within deepest source sections,
and a separate sum within reference-table-width bins (0–10, 11–30, 31–100,
101+). These are contextual comparisons, not p-values, causal adjustments,
multiple-testing claims or logical compatibility scores.

**Observation.** Every absent pair has at least one deepest section in which
both endpoints are used, though not jointly. Eighteen of the eighty have
section-conditioned expectation below one. `albii` participates in 26 absent
pairs. A completely disjoint-topic explanation does not cover this selected set,
but contextual concentration remains substantial.

| Pair            | Support | Global expectation | Section-conditioned expectation |
| --------------- | ------: | -----------------: | ------------------------------: |
| albii / mulcld  |       0 |              7.677 |                           0.705 |
| exbii / subcld  |       0 |              6.578 |                           1.388 |
| exlimiv / nn0zd |       0 |              5.219 |                           1.629 |
| exlimdv / nn0zd |       7 |              5.084 |                           3.180 |
| mpcom / mptru   |       0 |              4.759 |                           3.172 |
| albii / oveq12d |       1 |             30.035 |                           5.219 |

The seven-support row is a targeted variant comparison, not one of the 498
low-support pairs. Its witnesses include `4sqlem12`, `ablfaclem3` and
`clwlkclwwlkfo`. The sole `albii` / `oveq12d` witness is `ssdifidlprm`, a
161-reference proof credited to Thierry Arnoux in 2025. Long proof tables can
contain jointly useful lemmas without a direct compositional relationship.

## Mathematical probes and competing explanations

**Conditional compatibility.** `exlimiv` versus `exlimdv` exposes a meaningful
context difference. The source for `exlimiv` has `$d x ps`; the deduction variant
has restrictions on x with both the ambient premise and conclusion. Their
different use with `nn0zd` is consistent with context-sensitive applicability,
but this observation does not prove why individual authors chose either lemma.

**Failed replacement explanation.** Replacing `albii` with `albid` does not
produce a positive `mulcld` example; replacing `exbii` with `exbid` likewise does
not produce a `subcld` example. A neighboring deduction/inference form is a
candidate explanation to test, not an automatic answer to every missing pair.

**An absent pair can compose.** For `mpcom` and `mptru`, specialize the former's
antecedent ψ to T. From `(T → φ)` and `(φ → (T → χ))`, obtain `(T → χ)`, then χ.
The recorded Boolean check has four valuations, one satisfying the hypotheses,
and no counterexamples. This is a valid propositional schema in the implemented
semantics, not a newly generated or verified Metamath proof. Other detachment
routes may be simpler; no minimality or global redundancy claim follows.

**A missing side condition can invalidate transport.** On domain {0,1}, take
ambient Γ = [true,false], P = [true,true], Q = [true,false]. Pointwise
`Γ → (P ↔ Q)` holds. At 0, `Γ → ((∀x P) ↔ (∀x Q))` fails. Thus unrestricted
movement of a varying ambient premise through universal quantification is not
valid. The actual `albid` interface includes a not-free condition. This finite
countermodel illustrates why context constraints matter; it does not label any
of the eighty absent pairs mathematically impossible.

## Candidate compatibility description

A useful record would distinguish:

1. Syntactic fit: a conclusion unifies with a required premise under a stated
   substitution and type assignment.
2. Admissibility: variable freshness/disjointness, binding and contextual
   hypotheses remain satisfied.
3. Mathematical role: the composed route supplies a needed conclusion, a
   redundant detour, an interchangeable interface, or a genuinely different goal.
4. Observation: the route is witnessed, unobserved in this snapshot, or outside
   the selected vocabulary/export representation.

These are proposed dimensions, not an implemented decision procedure. None of
the absent pairs has been proved impossible. “Unnecessary” is goal- and
proof-plan-relative; it cannot be inferred solely from zero co-occurrence.
Section conventions, proof-table width, hidden mandatory hypotheses, wrapper
lemmas and author preference remain competing explanations.

The current run uses the original normalized interface fields and flags their
missing disjoint-variable information. The newer acquired sidecar is consumed
in MO-010B; a full pairwise substitution/admissibility analysis remains future
work. Decoded proof applications, complete side conditions and declared target
goals would make this investigation substantially more discriminating.

Reproduction and shared execution disclosure: `../mo-009a-recurring-constructions/EXECUTION.md`.
