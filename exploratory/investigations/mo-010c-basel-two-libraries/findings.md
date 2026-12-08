# Findings: the Basel problem in two libraries

set.mm snapshot `2026-12-07-22572c1d`; Mathlib snapshot `2026-12-07-6ab08a03`
with dependency run `20261208T002203Z`. Script `two_libraries.py`, evidence
`runs/snapshot-v1/evidence.json`, which records the SHA-256 of every input
and of the code.

The formalizations compared here were made by the libraries' contributors.
Their credit comes from each source: set.mm contribution notes, and
Mathlib's list authors and module headers.

## 1. The same theorem, named by both libraries

Both libraries number their formalizations of Freek Wiedijk's list of 100
theorems:

- set.mm's comments name 74 list numbers ("This is Metamath 100 proof
  #14").
- Mathlib's `docs/100.yaml` names declarations with dependency records for
  80.
- 69 numbers appear in both. This correspondence comes from the two
  sources, not from the investigator.

The Basel problem is number 14 in both:

| Library | Declaration       | Credit                                                                                      |
| ------- | ----------------- | ------------------------------------------------------------------------------------------- |
| set.mm  | `basel`           | Mario Carneiro, 2014-07-30                                                                  |
| Mathlib | `hasSum_zeta_two` | Marc Masdeu and David Loeffler (list authors); `NumberTheory/ZetaValues`, by David Loeffler |

## 2. Two routes to π²/6

**Source evidence.**

- set.mm, `basel`: "This particular proof approach is due to Cauchy
  (1821)." It has its own lemmas, `basellem1` to `basellem9`, all in the
  closure, contributed by Mario Carneiro; `basellem1` was revised by Wolf
  Lammen (2020-09-18). `basellem5` uses `vieta1` to "calculate the sum of
  the roots", and `basellem9` concludes "by the squeeze theorem".
- Mathlib, `ZetaValues`: the module proves "formulae for the critical
  values of ζ(s) … in terms of Bernoulli polynomials" and imports Fourier
  analysis on the circle. `hasSum_zeta_two` is a short corollary: its
  direct theorem references include `hasSum_zeta_nat` (the general
  formula for ζ(2k)) and `bernoulli'_two`.

**Other list theorems each proof reaches:**

|  # | Theorem                           | set.mm |                                            Mathlib |
| -: | --------------------------------- | -----: | -------------------------------------------------: |
| 15 | Fundamental Theorem of Calculus   |        |                                                yes |
| 25 | Schröder–Bernstein                |    yes |                                                yes |
| 38 | Arithmetic mean / geometric mean  |        |                                                yes |
| 44 | Binomial theorem                  |    yes |                                                yes |
| 63 | Cantor's theorem                  |    yes |                                                yes |
| 66 | Sum of a geometric series         |    yes |                                                    |
| 78 | Cauchy–Schwarz inequality         |        |                                                yes |
| 79 | Intermediate value theorem        |    yes |                                                yes |
| 80 | Fundamental Theorem of Arithmetic |        | through `EuclideanDomain.instIsPrincipalIdealRing` |
| 86 | Lebesgue measure and integration  |        |   through the definition `MeasureTheory.lintegral` |
| 89 | Factor and remainder theorems     |    yes |                                                    |
| 91 | Triangle inequality               |        |                                                yes |

For #80, Mathlib's list names several declarations. The Basel proof
reaches the instance among them, not the uniqueness theorem
`Nat.primeFactorsList_unique`.

**Reading (investigator interpretation).** The differences follow the
approaches the sources state. Cauchy's route works with the roots of a
polynomial (#89, `vieta1`) and needs no integration. The Fourier route
passes through integration (#15, #86) and inner products (#78).

**Closure size.** set.mm's closure holds 8,082 assertions. Mathlib's holds
36,153 declarations in the extracted roots (38,517 with Lean core and
Batteries). The units differ, since Mathlib's count includes definitions,
instances and what automation inserted, so the two sizes do not measure
the same thing.

## 3. Across the 69 matched theorems

| Reach (pairs of matched theorems) | set.mm | Mathlib | Both |
| --------------------------------- | -----: | ------: | ---: |
| Through any listed declaration    |    252 |     219 |  104 |
| Through theorems only (Mathlib)   |        |     208 |  100 |

- 4 theorems reach the same non-empty set in both libraries (#10, #22,
  #71, #86); 3 reach none in either (#25, #52, #63).
- **Foundations.** Schröder–Bernstein (#25) and Cantor's theorem (#63) are
  each reached by 66 of the 69 set.mm proofs, against 22 in Mathlib. For
  Basel, the witness paths are:
  - `basel → basellem9 → basellem8 → basellem5 → basellem4 → sbth`
    (`basellem4` cites Schröder–Bernstein directly);
  - `basel → basellem9 → nnne0 → lttrd → lttr → axlttrn → ltxrlt → mnfnre
    → 2pwuninel → canth2g → canth2`. The order on the real numbers passes
    through `mnfnre` (minus infinity is not a real number), which is proved
    with Cantor's theorem.

  Reading: set.mm builds its numbers and their order inside ZF set theory,
  so results about sets sit below most of its analysis.
- In Mathlib the most widely reached listed theorem is the triangle
  inequality (#91), in 25 proofs.

## 4. Leibniz's series for π (#26): one route, formalized twice

Script `focus.py`, evidence `runs/focus-26-v1/evidence.json`.

**Source evidence.**

- set.mm, `leibpi` (Mario Carneiro, 2015-04-07): "This proof depends on
  three main facts". The comment cites `iseralt` ("it is an alternating
  series"), `leibpilem2` (rewriting the series as a power series),
  `atantayl2` ("the Taylor series for ` arctan `"), `abelth2` ("Abel's
  theorem") and `atancn` ("` arctan ` is continuous at ` 1 `").
- Mathlib, `Real.tendsto_sum_pi_div_four` (`Analysis/Real/Pi/Leibniz`, by
  Benjamin Davidson and Jeremy Tan; list author Benjamin Davidson). The
  docstring says it is "proved by using Abel's limit theorem to extend the
  Maclaurin series of `arctan` to 1". The comments inside the proof mark
  the same steps: "The series is alternating …", "Abel's limit theorem
  states …", "But `arctan` is continuous everywhere …".

**Structure.** Each step that a source names is a direct reference of its
proof: all five labels cited in `leibpi`'s comment, and in Mathlib the
four declarations below.

**Steps paired (investigator reading of the quotes above):**

| Step                         | set.mm                                      | Mathlib                                                                         |
| ---------------------------- | ------------------------------------------- | ------------------------------------------------------------------------------- |
| Alternating series converges | `iseralt` (Mario Carneiro; shortened by AV) | `Antitone.tendsto_alternating_series_of_tendsto_zero` (`SpecificLimits.Normed`) |
| Power series of arctan       | `atantayl2` (Mario Carneiro)                | `Real.hasSum_arctan` (`Complex.Arctan`, Jeremy Tan)                             |
| Abel's theorem               | `abelth2` (Mario Carneiro)                  | `Real.tendsto_tsum_powerSeries_nhdsWithin_lt` (`Complex.AbelLimit`, Jeremy Tan) |
| Arctan continuous at 1       | `atancn` (Mario Carneiro)                   | `Real.continuous_arctan` (`Trigonometric.Arctan`)                               |

The set.mm credits are the labels' own contribution notes. The Mathlib
credits are module header authors, not authors of the declaration
itself.

**Reach.** The two proofs share five listed theorems, numbers 25, 44, 63,
66 and 79. set.mm's also reaches the mean value theorem (#75). Mathlib's also
reaches #15, #38, #52, #80, #86 and #91. Why Mathlib's arctan route
reaches integration is not traced here.

Basel and Leibniz bracket the comparison. For Basel the sources describe
two different proofs, and the structure separates them. For Leibniz they
describe one proof, and the structure finds its steps in both libraries.

## Summary

| Question                                           | Result                                                       |
| -------------------------------------------------- | ------------------------------------------------------------ |
| Same theorem in both libraries, by their own lists | 69 list numbers                                              |
| Basel's stated approaches                          | Cauchy (set.mm); Bernoulli polynomials and Fourier (Mathlib) |
| Listed theorems Basel reaches                      | 6 in set.mm, 10 in Mathlib, 4 in both                        |
| Leibniz's stated steps                             | the same four in both; each a direct reference               |
| Listed reach, all 69 theorems                      | 252 set.mm, 219 Mathlib, 104 in both                         |

The two libraries' own theorem lists give the correspondence that R-5
needs. Reach through the other listed theorems shows each formalization's
route. For Basel it shows the two approaches the sources describe, and for
Leibniz the steps of the one approach they share.

## Limits

- Reach follows each library's recorded references: proof reference tables
  in set.mm; type and value references, including automation, in Mathlib.
- Only listed theorems serve as landmarks. Unlisted intermediate results
  are counted in the closures but not compared.

## Next

- Witness paths on the Mathlib side, for each listed theorem it reaches;
  first, how Leibniz's arctan route reaches integration.
- The same focus for other matched theorems whose sources name their
  steps.
