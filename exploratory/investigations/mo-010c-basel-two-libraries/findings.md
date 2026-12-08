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
reaches #15, #38, #52, #80, #86 and #91. Section 5 traces how.

Basel and Leibniz bracket the comparison. For Basel the sources describe
two different proofs, and the structure separates them. For Leibniz they
describe one proof, and the structure finds its steps in both libraries.

## 5. Witness paths

Script `paths.py`, evidence `runs/paths-v1/evidence.json`. For numbers
14 and 26, it records one shortest reference path from the proof to each
listed theorem it reaches. A path is a witness, not the only route.

**Leibniz: the same step, then different tools.** Both libraries obtain the
arctan series from the Taylor series of the logarithm:

- set.mm: `leibpi → atantayl2 → atantayl → logtayl`. `logtayl`: "The
  Taylor series for ` -u log ( 1 - A ) `".
- Mathlib: `Real.tendsto_sum_pi_div_four → Real.hasSum_arctan →
  Complex.hasSum_arctan → Complex.hasSum_taylorSeries_log`. Docstring: "The
  Taylor series of the complex logarithm at `1` converges to the logarithm
  in the open unit disk."

One step further, the paths part:

| Library | Path below the log series                                                                                                                | Listed theorem reached |
| ------- | ---------------------------------------------------------------------------------------------------------------------------------------- | ---------------------- |
| set.mm  | `logtayl → dv11cn → dvlipcn → dvlip → mvth`                                                                                              | #75 mean value theorem |
| Mathlib | `hasSum_taylorSeries_log → norm_log_sub_logTaylor_le → integral_unitInterval_deriv_eq_sub → … → integral_eq_sub_of_hasDeriv_right_of_le` | #15 FTC                |

The sources on those steps:

- set.mm `dv11cn`: "Two functions defined on a ball whose derivatives are
  the same and which are equal at any given point … must be equal
  everywhere". `dvlip`: "A function with derivative bounded by ` M ` is
  ` M `-Lipschitz continuous".
- Mathlib `Complex.norm_log_sub_logTaylor_le` (`Complex/LogBounds`,
  Michael Stoll): "The difference of `log (1+z)` and its `(n+1)`st Taylor
  polynomial can be bounded in terms of `‖z‖`".

Reading (investigator interpretation): set.mm identifies the series with
the logarithm through equal derivatives, which rests on the mean value
theorem. Mathlib bounds the remainder by an integral, which rests on the
Fundamental Theorem of Calculus. This is consistent with the reach in
section 4: #75 on one side, #15 and #86 on the other.

**Other reaches.** Several Mathlib paths pass through declarations that
no source names as a step of the proof. Reading: these come from general
structure the library builds on. For #26:

- Schröder–Bernstein and Cantor's theorem through `Summable.norm →
  summable_norm_iff → Module.finrank → Cardinal.toNat`;
- #80 through `summable_norm_iff → commRing_strongRankCondition →
  CommRing.orzechProperty → is_noetherian_subring_closure`;
- the intermediate value theorem through `Complex.arctan → Complex.log →
  Complex.arg → Real.arcsin → … → Real.surjOn_sin`.

set.mm has its own counterparts: Schröder–Bernstein through
`leibpilem2 → iserodd → isercoll2 → isercoll → hashen → carden2 → sbthb`,
where `hashen` says "Two finite sets have the same number of elements iff
they are equinumerous"; Cantor's theorem through the order on the reals
(`mnfnre`), as for Basel.

**Basel.** In Mathlib the FTC is reached through `integral_bernoulliFun`,
Lebesgue integration (#86) through `AddCircle.fourierCoeff →
MeasureTheory.integral`, and Cauchy–Schwarz (#78) through
`AddCircle.hasSum_fourier_series_L2 → MeasureTheory.L2.innerProductSpace`.
These steps lie on the Fourier route of section 2. In set.mm, #89 is
reached through `basellem5 → vieta1 → vieta1lem2 → facth`, the roots of a
polynomial.

## 6. Which steps the sources name

Script `named.py`, evidence `runs/named-v1/evidence.json`.

Section 5 separated argument from general structure by reading. This
section asks what the sources themselves mark. A recorded reference from
u to v is *source-named*:

- **down** when u's text names v, as a proof citing its step;
- **up** when v's text names u, as a lemma saying what it is for.

The text is a set.mm comment's `~ label` citations, and a Mathlib
docstring's or proof comment's backticked identifiers. An identifier names
a declaration if it equals the full name or a dotted suffix of it.

**Across each library (named down):**

| Recorded references                         |    set.mm | Mathlib modules |
| ------------------------------------------- | --------: | --------------: |
| All                                         | 1,576,573 |      18,059,039 |
| Named by the referring declaration's text   |     3,149 |          11,487 |
| … naming a theorem                          |     2,788 |           1,423 |
| … naming an axiom or definition             |       350 |           5,701 |
| … naming an inductive type                  |         — |           3,352 |
| Declarations naming one of their references |     2,584 |           9,185 |

set.mm's 350 are 202 axioms and 148 definitions; 11 more name syntax
statements. Mathlib's remaining 1,011 name declarations outside the
extracted roots (951), constructors and opaque constants.

Reading: when a set.mm comment cites something its proof uses, it is
usually a result. When a Mathlib docstring names something its proof
uses, it is usually a definition or type the statement is about.

**The 69 matched theorems.**

- set.mm: 42 proofs have a source-named direct reference; for 32 of them
  a lemma names the theorem it serves ("Lemma for ~ basel"). Mathlib: 9,
  of which 4 name a function (`arctan`, `exp`, `deriv` twice).
- Of 257 listed declarations the set.mm proofs reach, one is reached by a
  path named at every step. David Moews's chord theorem (#55) cites
  `chordthmlem5`, which cites `chordthmlem3`, which cites `pythag`, which
  cites `lawcos` (#94, law of cosines). In Mathlib none of 245 is.

**The witness paths of section 5**, marked step by step (`⇒` named, `→`
not):

- Basel, set.mm: `basel ⇒ basellem9 ⇒ basellem8 ⇒ basellem5 ⇒ vieta1 ⇒
  vieta1lem2 → facth`. The named part runs through Cauchy's argument to
  the roots of the polynomial and stops one step before the factor
  theorem.
- Leibniz, set.mm: `leibpi ⇒ atantayl2 → atantayl → logtayl → …`: only
  the step the theorem's comment names.
- Mathlib, both: no step of the argument is named. The one named step on
  any path is `commRing_strongRankCondition ⇒ CommRing.orzechProperty`,
  named up, inside the general structure of section 5.

**Result.** The sources' own text marks the top of an argument: the steps
a theorem cites and, in set.mm, the lemmas written for it. Below that, it
does not separate argument from general structure in either library, so
the split in section 5 remains the investigator's reading.

**Related work.** Melis (1995, IJCAI), discussed in MO-002, models
analogy between proofs at the level of proof plans, whose named methods
stand above the detailed steps. Reading (the comparison is the
investigator's, not Melis's): Leibniz's two formalizations share the steps
their sources name and differ below them (section 5), which fits that
picture. MO-002 asks whether method boundaries can be recovered from
formal proofs. Here, the boundary the authors mark in text is visible near
the top in set.mm and rarely in Mathlib.

## Summary

| Question                                           | Result                                                           |
| -------------------------------------------------- | ---------------------------------------------------------------- |
| Same theorem in both libraries, by their own lists | 69 list numbers                                                  |
| Basel's stated approaches                          | Cauchy (set.mm); Bernoulli polynomials and Fourier (Mathlib)     |
| Listed theorems Basel reaches                      | 6 in set.mm, 10 in Mathlib, 4 in both                            |
| Leibniz's stated steps                             | the same four in both; each a direct reference                   |
| Where Leibniz's routes part                        | below the log series: mean value theorem (set.mm), FTC (Mathlib) |
| Steps the sources name                             | the top of an argument; rarely below it                          |
| Listed reach, all 69 theorems                      | 252 set.mm, 219 Mathlib, 104 in both                             |

The two libraries' own theorem lists give the correspondence that R-5
needs. Reach through the other listed theorems shows each formalization's
route. For Basel it shows the two approaches the sources describe, and for
Leibniz the steps of the one approach they share. Witness paths show where
that shared approach rests on different tools: the mean value theorem in
set.mm, the Fundamental Theorem of Calculus in Mathlib.
The sources' own text names the top of each argument, not the rest, so
separating argument from general structure below that is interpretation.

## Limits

- Reach follows each library's recorded references: proof reference tables
  in set.mm; type and value references, including automation, in Mathlib.
- Only listed theorems serve as landmarks. Unlisted intermediate results
  are counted in the closures but not compared.

## Next

- The same focus and witness paths for other matched theorems whose
  sources name their steps.
- Records other than text that may mark argument boundaries: set.mm's
  lemma-family labels (`basellem1` to `basellem9`), and Mathlib's private
  and generated auxiliary declarations (`_proof_`, `_simp_`) and module
  boundaries.
