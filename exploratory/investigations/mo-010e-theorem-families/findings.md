# MO-010E — Findings: which conclusions survive?

2026-12-23. **Accepted by the user as exploratory findings.** Terms are defined
in `BRIEF.md`, and treatments in `ADDENDUM.md`.

## Result

**Seven of the eight conclusions are settled for both readers, under every
treatment.** The eighth, from "e is transcendental" (#67) to the infinitude
of primes (#11), is unsettled for both readers, under every treatment. One
declaration is responsible: set.mm's `prmunb`.

Neither rule D nor the clipping rule changes any outcome or any settlement.

**Only one of the 16 library outcomes behind these conclusions had an
opportunity to change, and it did.** The settled conclusions are therefore weak
evidence that readers' disagreements do not matter.

## Opportunity to change

Each conclusion has two parts, one for each library, so there are 16. Reach
can only be gained as a family grows. Where a library already reaches the
reference, no classification can change its part.

| Parts | Situation                                                                         | Could a classification change it? |
| ----: | --------------------------------------------------------------------------------- | --------------------------------- |
|     8 | The reference is reached at I1                                                    | No                                |
|     6 | The source reaches no candidate for that destination                              | No                                |
|     1 | #48 to #11, set.mm: only `dirith2`, a form of the source, which the brief removes | No, under that rule               |
|     1 | #67 to #11, set.mm: only `prmunb`                                                 | **Yes, and it did**               |

With a source's own forms removed, as the brief requires, **seven conclusions
are settled under every possible classification of these 91 candidates**, not
only under the two given. The 57 rows on which the readers differ were real
disagreements, and none could have changed a conclusion.

This limits what the study shows:

- It is strong about these eight conclusions, for these candidates and
  snapshots.
- It is not a test of whether readers' disagreements matter in general.
- The treatments of rule D and clipping had no opportunity to matter here. That
  they changed nothing is not evidence that they are harmless elsewhere.
- A better test would use sources that reach disputed declarations but not the
  reference.

## The eight conclusions

Outcomes under shared rules. The two readers have the same outcome in every
cell, and every treatment gives this same table.

| Conclusion | I1           | I2           | I3           | I1 to I3 (primary) | I2 and I3 (secondary) |
| ---------- | ------------ | ------------ | ------------ | ------------------ | --------------------- |
| #4 to #11  | neither      | neither      | neither      | shared settled     | shared settled        |
| #4 to #79  | Mathlib only | Mathlib only | Mathlib only | shared settled     | shared settled        |
| #48 to #11 | Mathlib only | Mathlib only | Mathlib only | shared settled     | shared settled        |
| #48 to #79 | both         | both         | both         | shared settled     | shared settled        |
| #67 to #11 | Mathlib only | Mathlib only | **both**     | unsettled for both | unsettled for both    |
| #67 to #79 | both         | both         | both         | shared settled     | shared settled        |
| #81 to #11 | Mathlib only | Mathlib only | Mathlib only | shared settled     | shared settled        |
| #81 to #79 | neither      | neither      | neither      | shared settled     | shared settled        |

- **Varying rules** give the same settlement and allow no further outcome.
- **Bounds**: the narrow and wide families give the same table. No settled
  conclusion is subject to a declaration marked `unsure`.
- **Conflicting settled**: none. Over I1 to I3 it cannot occur. Over I2 and
  I3 it could have, and did not.
- **I4** gives the same outcomes as I3.

Numbers: #4 Pythagorean theorem; #48 Dirichlet's theorem; #67 e is
transcendental; #81 prime reciprocals diverge; #11 infinitude of primes; #79
intermediate value theorem.

## Results by treatment

| Treatment         | Primary: settled / unsettled | Secondary: settled / unsettled | Conclusions changed from registered |
| ----------------- | ---------------------------: | -----------------------------: | ----------------------------------: |
| **Registered**    |                        7 / 1 |                          7 / 1 |                                   – |
| Rule D excluded   |                        7 / 1 |                          7 / 1 |                                   0 |
| Clipping accepted |                        7 / 1 |                          7 / 1 |                                   0 |
| Both adjustments  |                        7 / 1 |                          7 / 1 |                                   0 |
| Same object only  |                        7 / 1 |                          7 / 1 |                                   0 |

**Conflict in the registered row.** It uses Reader 2's original answers. For
15 declarations, those answers use rule D in the pushed forward direction,
Φ(X) ⇒ Ψ(T(X)), where the brief requires Φ(T(X)) ⇒ Ψ(X).

## Agreement, adjudication and settlement

| Stage                                                    | Declarations placed differently in I1 to I3 | Conclusions settled |
| -------------------------------------------------------- | ------------------------------------------: | ------------------: |
| 1. Original answers                                      |                                          29 |              7 of 8 |
| 2. Rule D set aside, by the brief's definition           |                                          14 |              7 of 8 |
| 3. Clipping accepted as well, by Reader 1's later record |                                           2 |              7 of 8 |

- **Only the first row is reader agreement.** The second and third are
  adjudications, made with both sets of answers in view.
- The two left at the end are `prminf` and `prminf2`, which Reader 2 places
  in I2 and Reader 1 in I3. Neither is reached by any source.
- Adjudication brought the families together. It changed no conclusion.

## Declarations responsible

**For the unsettled conclusion.** `prmunb` is the only one.

- Path: `etransc` → `etransclem48` → `prmunb`.
- Both readers link it to the reference in both directions for the same set.
  It does not rest on a changed object, on rule D or on clipping.
- It is outside I2 because the library's text says "The primes are
  unbounded" and does not name the theorem. Reader 2's convention says that
  unboundedness alone does not count as naming it.
- If it did count, #67 to #11 would be settled over I2 and I3 as "both". It
  would stay unsettled over I1 to I3.

**The two reference declarations differ in form.** Mathlib's reference says
that for each n there is a prime p with n ≤ p. `prmunb` says the same with
n < p. set.mm's list names `infpn2` instead, which says that the set of
primes has the size of the natural numbers. So at I1, #67 to #11 compares
unlike forms, and the difference between the libraries comes from which form
each list names. MO-010C had found the use of `prmunb`. What is new is that
two readers agree on its place, and that no other declaration matters.

**For the treatments.** Of the 27 declarations that the two rules add, the
sources reach three:

| Declaration                      | Rule     | Reached from          | Effect                                |
| -------------------------------- | -------- | --------------------- | ------------------------------------- |
| `not_summable_one_div_on_primes` | D        | #48, Mathlib          | none: the reference is reached too    |
| `dirith2`                        | D        | #48, set.mm           | none: removed as a form of the source |
| `Continuous.surjective`          | Clipping | #4, #48, #67, Mathlib | none: the reference is reached too    |

`Continuous.surjective` is the clipping case with a formally checked core. No
source reaches any of the 11 cases that rest on reasoning alone, so no result
here depends on them.

## The rule for a source's own forms

This rule, fixed in the brief, is the one design choice that affected the
outcome. `dirith` is proved from `dirith2`, and rule D places `dirith2` among
the forms of the infinitude of primes. Without the removal:

| Case for #48 to #11           | Reader 1     | Reader 2     | Result           |
| ----------------------------- | ------------ | ------------ | ---------------- |
| Registered, forms not removed | Mathlib only | "both" at I3 | reader-dependent |
| Rule D excluded, not removed  | Mathlib only | Mathlib only | shared settled   |

Dirichlet's theorem would then have "used" the infinitude of primes by using
itself. This check was made after the results and is not a registered
analysis. It shows where rule D would have mattered.

## Predictions

Scored on Reader 1's original classification, shared rules, I1 to I3. Reader
2's answers give the same scores.

| ID  | Prediction                                    | Confidence | Outcome                                             |
| --- | --------------------------------------------- | ---------: | --------------------------------------------------- |
| B1  | #48 to #11 stays "Mathlib only"               |        90% | **Held**                                            |
| B2  | #81 to #11 stays "Mathlib only"               |        85% | **Held**                                            |
| B3  | #4 to #79 stays "Mathlib only"                |        75% | **Held**                                            |
| B4  | #81 to #79 becomes unsettled                  |        55% | **Failed**: neither library reaches any listed form |
| B5  | More changes between I2 and I3 than I1 and I2 |        70% | **Held**, 1 against 0                               |

- The reason given for B4, that Mathlib reaches another form, also failed.
- B5 held only through #67 to #11, which was known when the prediction was
  made. It is not evidence of a new pattern.

## The two Mathlib declarations for #81

Mathlib's list names two. Taken alone, they differ for #11:

| Source declaration                                 | #81 to #11   | #81 to #79 |
| -------------------------------------------------- | ------------ | ---------- |
| `not_summable_one_div_on_primes`                   | Mathlib only | neither    |
| `Theorems100.Real.tendsto_sum_one_div_prime_atTop` | neither      | neither    |

So "Mathlib only" for #81 to #11 holds because the source counts as reaching
if either declaration does. It is settled over destination families. It is
**not** settled over the choice of source declaration, which this study held
fixed.

## Observations on method

New here, and not part of the original design:

1. **Settlement and agreement are separate.** The readers differed on 57 of
   87 rows and on no conclusion. High settlement is not evidence of agreement,
   nor the reverse.
2. **Count the parts that can change before reading a settled result.** Here
   only one of 16 could change under the brief's rules.
3. **Whether a source's own forms are removed** can matter more than how a
   doubtful declaration is classified.
4. **Source formulation is a second place where interpretation enters.**
   MO-010D found this for the Pythagorean theorem, and #81 shows it again.

Open, and left so:

- What conditions on a change of object would exclude artificial encodings
  without excluding clipping.
- Whether a change may be a family of rules, one for each target.
- Whether correspondence should respect a declaration's purpose.

## Checks

| Check                                                            | Result                            |
| ---------------------------------------------------------------- | --------------------------------- |
| Outcomes at I1 equal those saved in MO-010C                      | holds                             |
| Settled under shared rules exactly when settled under varying    | holds in all                      |
| No conflicting settled result over I1 to I3                      | holds in all                      |
| Reach never lost as a family grows                               | holds in all                      |
| Settled for both readers implies settled for the narrow families | holds in all                      |
| Every edge of every path found in the records                    | holds                             |
| Second computation, walking backward and sharing no code         | 372 compared, 0 differ; see below |
| Repeat run in a separate process                                 | identical file                    |
| Hashes in the addendum, checked before the run                   | match                             |

### Limits of the second computation

`recheck.py` shares no code with `reach.py`. It is independent in code only.

- **Covered**: which candidates each source reaches; outcomes under shared
  rules; and the results for both analyses in all five treatments.
- **Not covered**: varying rules, the narrow and wide bounds, I4, the reported
  paths and the declarations named as responsible.
- **Shared by both**: the author, the dependency data, the classifications, the
  candidate list, and the reading of the brief. An error in any of these would
  pass unnoticed.
- The 372 comparisons are not 372 separate tests. They repeat the same few
  reach facts across treatments.

## Records

| File                          | SHA-256                                                            |
| ----------------------------- | ------------------------------------------------------------------ |
| `runs/reach-v1/evidence.json` | `a0692f6b1fc1a3f608de7e0e0156686da0e8fde0ae992c965ef5b8436dcdde09` |
| `ADDENDUM.md`                 | `96a496767e1c8fee4455e42697ff2490d47cc52def796ef7cf38e243b2562c40` |
| `BRIEF.md` (unchanged)        | `a34529027baba1c210ca3c8438a360522cca88645e7fca8e277b638812700a62` |

The evidence hashes text files with line endings normalized. Its value for
`reader-2/RESPONSES.csv`, which is stored with Windows line endings,
therefore differs from the one in the addendum. The script checked the
unmodified file against the addendum's value before running.

## Limits

- Four sources, two destinations, and 91 candidates found by wording. A form
  that nobody listed could change "does not reach".
- Two AI readers. Reader 1 designed the study, wrote the adjudication and
  wrote these findings.
- Reach is about recorded references. It does not show that a proof depends
  on an idea.
- Paths are shortest paths. Others may exist.
- No claim of novelty is made.

Model and tool disclosure: `claude-opus-5-6:Anthropic:analysis,
implementation and drafting`; `OpenAI Codex (GPT-6), as self-reported:second
assessment`; `Claude Code:local file access and execution`.
