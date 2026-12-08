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
    (`basellem4` uses Schröder–Bernstein directly; its comment cites
    `fta1`, see section 7);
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

## 7. The proof's own part and its boundary

Script `family.py`, evidence `runs/family-v1/evidence.json`.

Authors decompose a proof into lemmas written for it. Two records mark
that part without interpretation:

- **Family.** From the theorem, follow references while they stay in the
  proof's own part. In set.mm this means into a label whose comment cites
  its referrer ("Lemma for ~ basel") or whose label extends the
  theorem's with `lem`. In Mathlib it means into a declaration in the
  theorem's own module.
- **Boundary.** The references from the family to the rest of the library.

**Leibniz (#26).**

- set.mm: the family is `leibpi`, `leibpilem1` and `leibpilem2`. The
  boundary theorems the family's text names are `iseralt`, `atantayl2`,
  `abelth2` and `atancn`, the four steps of section 4. The fifth label
  `leibpi` cites, `leibpilem2`, is in the family.
- Mathlib: the family is `Real.tendsto_sum_pi_div_four` and two generated
  `simp` lemmas. Its 83 boundary theorems include the four declarations of
  section 4; most of the others are order, topology and arithmetic lemmas
  and instances. The text names none of the four by identifier; its proof
  comments describe them in prose.

**Basel (#14).**

- set.mm: the family is `basel` and `basellem1` to `basellem9` (Mario
  Carneiro; Wolf Lammen). Two listed theorems lie on its boundary. The
  binomial theorem is used by `basellem3`: "Using the binomial theorem and
  de Moivre's formula". Schröder–Bernstein is used by `basellem4`, whose
  comment cites another result: "which must therefore be all the roots by
  ~ fta1", "The easy direction of the Fundamental Theorem of Algebra".
- Mathlib: the family is 35 declarations of `NumberTheory.ZetaValues`
  (David Loeffler), 24 of them not generated: Bernoulli functions, their
  Fourier coefficients and integrals. No listed theorem lies on its
  boundary. The integration, measure and inner products of section 2 are
  reached deeper in the library.

**Across the 69 matched theorems**, 10 of the 257 listed declarations the
set.mm proofs reach lie on a boundary, and 5 of 245 in Mathlib:

| Proof                         | Uses at its boundary                           | Library |
| ----------------------------- | ---------------------------------------------- | ------- |
| #3 Rationals countable        | #25 Schröder–Bernstein                         | set.mm  |
| #14 Basel                     | #44 Binomial theorem; #25 Schröder–Bernstein   | set.mm  |
| #15 FTC                       | #86 `itgcl`                                    | set.mm  |
| #20 Primes 1 mod 4            | #80 `EuclideanDomain.instIsPrincipalIdealRing` | Mathlib |
| #23 Pythagorean triples       | #80 `Int.euclideanDomain`                      | Mathlib |
| #35 Taylor's theorem          | #64 L'Hôpital's rule                           | set.mm  |
| #57 Heron's formula           | #94 Law of cosines                             | set.mm  |
| #67 e is transcendental       | #15 FTC; #86 `itgcl`                           | set.mm  |
| #67 e is transcendental       | #11 Infinitude of primes                       | Mathlib |
| #72 Sylow's theorem           | #58 `hashbc` (number of subsets)               | set.mm  |
| #81 Prime reciprocals diverge | #52 `Finset.card_powerset`                     | Mathlib |
| #85 Divisibility by 3         | #66 Geometric series                           | set.mm  |
| #95 Ptolemy's theorem         | #55 Intersecting chords                        | Mathlib |

None of the 15 is named by a `~` citation or backticked identifier in the
family's text. Mathlib's Ptolemy proof (Manuel Candales, Benjamin
Davidson) opens with the chords theorem: `have hmul :=
mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi h' hapc hbpd`.

Reading: these are places where one listed theorem is a tool of another,
such as Heron from the law of cosines and Ptolemy from intersecting
chords. Some entries are instead declarations a list names for a whole
area: set.mm's `itgcl` for #86 ("The integral of an integrable function
is a complex number"), and Mathlib's instances for #80. The rest of the
reach in section 3 lies deeper in the library than the proof's own part.

**Family sizes.** set.mm median 2 labels (27 proofs are a single label);
Mathlib median 3 declarations that are not generated (15 single). The
units differ, as for the closures.

**Result.** Family and boundary come from records, not reading. For
Leibniz the boundary contains the stated steps in both libraries. Across
the 69 theorems it narrows listed reach to 15 direct uses.

## 8. e is transcendental (#67): a shared step under different labels

Script `focus.py`, evidence `runs/focus-67-v1/evidence.json`, with the
family run of section 7.

**Source evidence.**

- set.mm, `etransc` (Glauco Siliprandi; proof shortened by AV): "Section
  *5 of [Juillerat] p. 11 can be used as a reference for this proof." Its
  family is `etransc` and 47 of the lemmas `etransclem1` to
  `etransclem48`; `etransclem27` is referenced by no proof.
  `etransclem48`: "In this lemma, a large enough prime ` p ` is chosen: it
  will be used by subsequent lemmas."
- Mathlib, `Complex.transcendental_e`
  (`NumberTheory.Transcendental.Lindemann.Basic`, Yuyang Zhao): a
  consequence of the Lindemann–Weierstrass theorem. The module "prove[s]
  the second formulation and deduce[s] the first from it, along with
  classical consequences such as the transcendence of `e` and `π`." The
  family is `transcendental_e`, `transcendental_exp` and
  `linearIndependent_exp`, whose proof starts with the comment "Start of
  proof of theorem 4.22 (Jacobson, p. 281)". It obtains a prime `q`
  larger than a bound `N` from `Nat.exists_infinite_primes`.

**Structure.** Both proofs choose a large prime. Mathlib's family uses the
declaration its list names for #11, so section 7 counts it as a direct
use. set.mm's family uses `prmunb` ("The primes are unbounded", Paul
Chapman), not `infpn2`, which set.mm designates for #11 (NM: "There exist
infinitely many prime numbers"). Neither label lies in the other's
closure, so the landmark comparison does not see the shared step. set.mm
has a third form, `infpn` (NM), from which `infpn2` is proved.

Reading: a library may hold more than one formalization of the same fact,
and listed landmarks see only the designated one. #67 also differs in
scope, a direct proof for e in set.mm and a general theorem in Mathlib,
as Basel differs in approach.

## 9. Listed facts under other labels

Script `variants.py`, evidence `runs/variants-v1/evidence.json`.

Section 8 found a shared step that the landmarks missed, because set.mm
used another label for the same fact. This section looks for other forms
of the 77 designated set.mm labels in the records:

- **restatement**: an assertion whose statement and hypotheses are the
  designated label's once variables are renamed;
- **cross-reference**: an assertion whose comment cites the designated
  label in a sentence with a relating word ("version", "see",
  "alternate", "special case", "generalize" and others). The sentence is
  recorded; "Lemma for" sentences are left out.

16 designated labels have other forms: 29 in all, 4 restatements and 25
cross-references. Five lie below the designated label in its proof, 10
above it, and 14 are independent. The cross-reference test is a filter on
words, and its sentences need reading. Some relate a different result,
such as `altgsumbc`: "For a proof using Pascal's rule ( ~ bcpascm1 )
instead of the binomial theorem ( ~ binom ), see ~ altgsumbcALT". Neither
test finds `prmunb`, whose comment cites no other label.

**Reach through other forms.** Three list numbers are reached by a matched
set.mm proof only through another form:

| Proof               | Reaches                 | Through                              | Mathlib proof reaches it |
| ------------------- | ----------------------- | ------------------------------------ | ------------------------ |
| #9 Area of a circle | #15 FTC                 | `ftc2nc`, a restatement of `ftc2`    | yes                      |
| #14 Basel           | #17 De Moivre's formula | `demoivre`                           | no                       |
| #46 Quartic         | #37 Cubic               | `mcubic` and `dcubic`, special cases | no                       |

The sources on each:

- #9: `ftc2nc` is a "Choice-free proof of ~ ftc2" (Brendan Leahy), who
  also contributed `areacirc`. With it, #15 joins the numbers both
  libraries' proofs reach.
- #14: set.mm designates `demoivreALT` for #17: "Alternate proof of
  ~ demoivre . It is longer but does not use the exponential function. …
  (New usage is discouraged.)" It is the only designated label marked so,
  and no proof can reach it. Basel uses `demoivre` (NM), as `basellem3`
  says: "Using the binomial theorem and de Moivre's formula".
- #46: `quart` writes out "all roots using square and cube root functions
  so that only direct substitutions remain", and uses `mcubic` ("Solutions
  to a monic cubic equation, a special case of ~ cubic"). Mathlib's
  `quartic_eq_zero_iff` (Jeoff Lee, Thomas Zhu) gives the roots "in terms
  of a root `u` to a cubic resolvent", so it needs no cubic formula.

Reading: the three additions have three causes: a second proof of the
same statement, a designated label that is not meant for use, and a
special case. In #46 the two libraries state the theorem differently, and
the reach follows the statement.

## 10. The same search in Mathlib

Script `variants_mathlib.py`, evidence `runs/variants-mathlib-v1/evidence.json`.

The Mathlib records hold reference sets, not statements, so only the
cross-reference test of section 9 applies. It looks for a docstring that
names a listed declaration in a sentence with a relating word.

It finds 11 forms of 8 of the 94 listed declarations. Seven lie above the
listed declaration, which they are derived from, so reaching them reaches
it too. For #11 there are three:

- `Nat.infinite_setOfPred_prime`: "A version of
  `Nat.exists_infinite_primes` using the `Set.Infinite` predicate."
- `Nat.not_bddAbove_setOfPred_prime`: "A version of
  `Nat.exists_infinite_primes` using the `BddAbove` predicate."
- `Nat.exists_infinite_pseudoprimes`: "This form is similar to
  `Nat.exists_infinite_primes`."

Of the three independent forms, two are related results: a version of the
FTC allowing countably many exceptional points
(`MeasureTheory.integral_eq_of_hasDerivAt_off_countable_of_le`, "See also
… for a version that only assumes right differentiability"), and
Ptolemy's inequality (`EuclideanGeometry.mul_dist_le_mul_dist_add_mul_dist`:
"If `ABCD` is a convex cyclic polygon, then this inequality becomes an
equality"). The third is a false match: `NormalizedGCDMonoid`'s "`gcd`
and `lcm` form a bounded lattice" names `gcd`, a suffix of
`EuclideanDomain.gcd` (listed for #69), next to the word "form". The three
reaches it adds (#48, #67 and #72 to #69) are therefore not counted as
findings. No other reach is added.

Reading: in these records, Mathlib's other forms of a listed fact are
mostly derived from it, while set.mm's are mostly independent (14 of 29:
alternate, choice-free and obsolete proofs among them). The Mathlib test
is the weaker of the two, since it has no restatement check, so forms
that state the fact differently without saying so are not found.

## 11. Whose work each proof stands on

Script `shoulders.py`, evidence `runs/shoulders-v1/evidence.json`.

For each matched proof, the script counts who is credited across its
closure, as each library records credit:

- set.mm: the contribution notes of each axiom, definition and theorem,
  with `contributed` kept apart from other roles (revised, proof
  shortened, …). Syntax statements are left out, so Basel's closure counts
  7,826 here, against the 8,082 statements of section 2.
- Mathlib: the authors in each module header. A header names who wrote
  the module, not each declaration, so a declaration counts once for each
  author of its module.

Names are kept as the sources write them; set.mm uses initials for some
contributors (NM, AV, BJ, …). Counts are of credited declarations, not a
measure of contribution.

|                               | set.mm (any credited role) | Mathlib (module authors) |
| ----------------------------- | -------------------------: | -----------------------: |
| People across the 69 closures |                         78 |                      247 |
| People in every closure       |                         45 |                        2 |
| Per closure, median           |                         61 |                       72 |
| Per closure, range            |                    46 – 69 |                  3 – 215 |

- Basel: in set.mm every one of the 7,826 assertions carries credit;
  NM contributed 4,446 of them and Mario Carneiro 1,717. In Mathlib the
  closure's 38,518 declarations come from 1,378 modules by 152 authors;
  the most frequent are Johannes Hölzl, Mario Carneiro and Yury
  Kudryashov.
- The smallest closures: in set.mm, Schröder–Bernstein (1,297 assertions,
  46 people credited, 35 of them as contributors); in Mathlib, Cantor's
  theorem (19 declarations, 3 module authors).
- The two Mathlib authors in every closure are Leonardo de Moura and
  Mario Carneiro. The name Mario Carneiro is also credited in every set.mm
  closure (names are matched as written).

Reading: every set.mm proof rests on a broad common base, with 45 of the
78 people in all 69 closures, through the logic and set theory beneath
its numbers (section 3). Mathlib closures vary far more in whose work
they include, from 3 module authors to 215.

## 12. One theorem as a tool for another

Script `pairs.py`, evidence `runs/pairs-v1/evidence.json`.

Section 7 found listed theorems used directly at a proof's boundary.
This section takes four such pairs and asks, in both libraries, whether
the proof uses the tool, where, and what the sources say. For set.mm the
tool's declarations include the other forms of section 9.

### Ptolemy's theorem (#95) and intersecting chords (#55)

| Library | Tool reached | Where                                                                                             |
| ------- | ------------ | ------------------------------------------------------------------------------------------------- |
| set.mm  | no           |                                                                                                   |
| Mathlib | yes          | the first step of the proof (`have hmul := mul_dist_eq_mul_dist_of_cospherical_of_angle_eq_pi …`) |

- set.mm, `ptolemy` (David A. Wheeler): "This particular version is
  expressed using the sine function. It is proved by expanding all the
  multiplication of sines to a product of cosines of differences using
  ~ sinmul , then using algebraic simplification to show that both sides
  are equal. This formalization is based on the proof in "Trigonometry"
  by Gelfand and Saul."
- Mathlib, `EuclideanGeometry.mul_dist_add_mul_dist_eq_mul_dist_of_cospherical`
  (`Geometry.Euclidean.Sphere.Ptolemy`, Manuel Candales and Benjamin
  Davidson): a statement about the distances between four points on a
  sphere whose diagonals cross at a point `p`. The proof starts from the
  chords theorem at `p`.

Reading: the two formalizations state Ptolemy's theorem differently, with
sines in set.mm and distances between points in Mathlib, and each proof
uses tools suited to its statement. As with the quartic (section 9), the
reach follows the statement.

### Heron's formula (#57) and the law of cosines (#94)

| Library | Tool reached | Where                                                                                        |
| ------- | ------------ | -------------------------------------------------------------------------------------------- |
| set.mm  | yes          | `heron` uses `lawcos` directly                                                               |
| Mathlib | yes          | `mul_sin_eq_sqrt_mul_sub_mul_sub_mul_sub` uses `law_cos`, an alias of the listed declaration |

- set.mm, `heron` (Mario Carneiro, "Based on work by Jon Pennant"): "the
  area of the triangle, represented here as ` ( 1 / 2 ) x. X x. Y x. abs
  ( sin O ) ` , is equal to the square root of ` S x. ( S - X ) x. ( S -
  Y ) x. ( S - Z ) `".
- Mathlib, `EuclideanGeometry.mul_sin_eq_sqrt_mul_sub_mul_sub_mul_sub`
  (`Geometry.Euclidean.Volume.Triangle`, Weiyi Wang and Matt Kempster):
  "We show this by equating this formula to `2⁻¹ * a * c * sin γ`, where
  `γ` is the angle opposite the side `b`." Its proof applies
  `law_cos p₁ p₂ p₃`, declared as `alias law_cos :=
  dist_sq_eq_dist_sq_add_dist_sq_sub_two_mul_dist_mul_dist_mul_cos_angle`.

Both proofs pass through the area as half a product of two sides and the
sine of their angle, and use the law of cosines directly. Section 7 did
not count Mathlib's use as a direct one, because the alias is a separate
declaration one step above the listed one.

Reading: here the two formalizations share both the statement's idea and
the tool, as Leibniz's do (section 4).

### Taylor's theorem (#35) and L'Hôpital's rule (#64)

| Library | Tool reached | Where                             |
| ------- | ------------ | --------------------------------- |
| set.mm  | yes          | `taylthlem2` uses `lhop` directly |
| Mathlib | no           |                                   |

- set.mm, `taylth` (Mario Carneiro): "The Taylor polynomial of a ` N `
  -times differentiable function is such that the error term goes to
  zero faster than ` ( x - B ) ^ N `." Its lemma `taylthlem1` explains
  the tool: "This is the main part of Taylor's theorem, except for the
  induction step, which is supposed to be proven using L'H&ocirc;pital's
  rule. However, since our proof of L'H&ocirc;pital assumes that ` S = RR
  ` , we can only do this part generically, and for ~ taylth itself we
  must restrict to ` RR ` ."
- Mathlib lists three declarations for #35, all with an explicit
  remainder. The first, `taylor_mean_remainder_lagrange`
  (`Analysis.Calculus.Taylor`, Moritz Doll), is "Taylor's theorem with the
  Lagrange form of the remainder", and its proof comment reads "We apply
  the general theorem with g(t) = (x - t)^(n+1)". None of the three
  reaches L'Hôpital's rule (the reach of section 3 covers every listed
  declaration of a number).
- The same Mathlib module also proves the little-o form that set.mm
  lists, `taylor_isLittleO` ("**Taylor's theorem** using little-o
  notation"), which Mathlib's list does not name. In the pinned source its
  proof is also an induction on `n`, and the step applies
  `Convex.isLittleO_pow_succ_real` from `Analysis.Calculus.MeanValue`.

Reading: the two lists name different forms of Taylor's theorem, little-o
in set.mm and explicit remainders in Mathlib. For the little-o form both
libraries argue by induction on `n`, and they differ in the step: set.mm
takes L'Hôpital's rule, as its comment says, and Mathlib a lemma from its
mean value module. set.mm's comment also records a cost of its choice:
the restriction to ` RR `, inherited from its proof of L'Hôpital's rule.

### The area of a circle (#9) and the FTC (#15)

| Library | Tool reached | Where                                                                                         |
| ------- | ------------ | --------------------------------------------------------------------------------------------- |
| set.mm  | yes          | `areacirc` uses `ftc2nc`, a choice-free restatement of `ftc2` (section 9)                     |
| Mathlib | yes          | `area_disc` uses `integral_eq_sub_of_hasDerivAt_of_le`, one step above the listed declaration |

- set.mm, `areacirc` (Brendan Leahy): "The area of a circle of radius
  ` R ` is ` _pi x. R ^ 2 ` ." Its lemmas, all his, include
  `areacirclem5`, "Finding the cross-section of a circle",
  `areacirclem1`, "Antiderivative of cross-section of circle", and
  `areacirclem3`, "Integrability of cross-section of circle".
- Mathlib, `Theorems100.area_disc` (`Archive.Wiedijk100Theorems.AreaOfACircle`,
  James Arthur, Benjamin Davidson, Andrew Souther). The module header
  describes the route: represent the area as an integral, show that
  `fun x => 2 * sqrt (r ^ 2 - x ^ 2)` is "equal to the derivative of
  `fun x => r ^ 2 * arcsin (x / r) + x * sqrt (r ^ 2 - x ^ 2)`", "then
  apply the second fundamental theorem of calculus with those facts". It
  names the tool, `intervalIntegral.integral_eq_sub_of_hasDerivAt_of_le`,
  "the second fundamental theorem of calculus". That declaration's own
  docstring begins "Fundamental theorem of calculus-2", and it uses the
  listed `integral_eq_sub_of_hasDeriv_right_of_le`.

Both proofs integrate the cross-section of the circle, find an
antiderivative and apply part two of the FTC. Each uses a form of it one
step from the declaration its list names. The match therefore needs both
section 9's other forms and a path, not the boundary of section 7 alone.

### Across the four pairs

| Pair                     | Same statement form               | Tool used in both              |
| ------------------------ | --------------------------------- | ------------------------------ |
| Ptolemy and chords       | no (sines; distances)             | no, Mathlib only               |
| Heron and law of cosines | yes                               | yes                            |
| Taylor and L'Hôpital     | no (little-o; explicit remainder) | no, set.mm only                |
| Area of a circle and FTC | yes                               | yes, each through another form |

Reading: where the two lists name the same form of a theorem, the two
proofs use the same tool. Where they name different forms, the tool
differs too, and for Taylor the sources say why.

## 13. Two views: shoulders over time, and reach

`views.py` draws two charts in one self-contained page,
`runs/views-v1/views.html`, from its own evidence
(`runs/views-v1/evidence.json`). The page uses the observatory's
shared style, with a table view for each chart.

**Shoulders over time.** For each matched theorem the chart shows the
share of its proof closure credited by each date. In set.mm each
assertion counts at the month of its first `contributed` note. In Mathlib
each declaration in the extracted roots counts at its module's copyright
year. The two clocks differ. A set.mm date belongs to the statement
itself. A Mathlib year belongs to the module and gives the year the
header records, which can predate mathlib itself (begun in 2017). Neither
date tells when the mathematics was found.

| Before the theorem itself entered | set.mm                          | Mathlib                           |
| --------------------------------- | ------------------------------- | --------------------------------- |
| Basel (#14)                       | 69.7% (before `basel`, 2014-07) | 89.5% (before `ZetaValues`, 2022) |
| Median of 69 (range)              | 77% (33–94%)                    | 78% (0–99.6%)                     |
| Closure without a date            | none                            | none in the roots                 |

Basel's set.mm closure begins with five statements dated 1992-09 and
reaches 39% by mid-2005. In Mathlib, 16% of Basel's closure sits in modules
dated before 2017.

The five lowest set.mm shares belong to theorems entered between 1994
and 2004, with #63 Cantor lowest at 33%. Theorems entered before 2005 have
a median of 53% (7 theorems), and those entered from 2015 on 83% (31). A
closure can hold statements dated after the theorem itself, because the
records give each proof as it stands now, after its revisions.

Reading: by the time a listed theorem entered either library, most of what
its current proof stands on was already there.

**Reach matrix.** Rows are the proofs and columns the listed theorems their
closures reach, through designated declarations as in section 3: 148
pairs in set.mm only, 115 in Mathlib only, 104 in both. Each cell is
divided along its diagonal: set.mm marks the upper-left triangle and
Mathlib the lower-right, so a full square means both and position
carries the library as well as color. The two solid set.mm columns are
Schröder–Bernstein (#25) and Cantor (#63), as in section 3. The three
reaches section 9 recovers through other forms are not drawn.

The page embeds the evidence's hash and its input hashes in its footer.

## 14. The proof's own part and its boundary, drawn

`boundary.py` draws section 7 for any matched theorem, set.mm and Mathlib
side by side (`runs/boundary-v1/boundary.html`, evidence
`runs/boundary-v1/evidence.json`). The family is taken from `family-v1`.
Every reference from the family to the rest of the library is recorded.
A target is marked when the family's text names it, when it is a
designated listed theorem, or, for Leibniz only, when section 4 pairs it
with a stated step. That pairing is investigator reading and has its
own mark. Every other target is counted under the source's own kind:
set.mm statement kind, or Lean declaration kind. Mathlib's generated
declarations, tactic modules and targets outside the extracted roots are
counted apart.

**Leibniz (#26).**

| Boundary         | set.mm                                                                                  | Mathlib                                                                                 |
| ---------------- | --------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| Distinct targets | 287                                                                                     | 328                                                                                     |
| Marked           | the four stated steps, each named in the text                                           | the four paired steps, none named; `Real.arctan` named                                  |
| Other, by kind   | 223 theorems, 54 syntax axioms, 3 hypotheses, 2 axioms or definitions, 1 syntax theorem | 125 definitions, 79 theorems, 60 outside the roots, 47 tactic, 6 generated, 6 inductive |

**Across the 69 theorems**, a set.mm boundary has a median of 158
distinct targets (10 to 747), with a median of 23% syntax. A Mathlib
boundary has a median of 190 (11 to 771), with a median of 37% tactic
declarations or targets outside the extracted roots. The family's
text names a boundary target in 13 set.mm proofs (21 targets) and 7
Mathlib proofs (13).

Reading: a stated step is one direct reference among a few hundred. The
rest is what a formal proof needs at every line: arithmetic, order,
syntax, automation. The references alone do not single out the stated
steps; where they are picked out, the sources' own text does it
(section 6).

## 15. Witness paths by library area, drawn

`strips.py` draws section 5's witness paths for Basel and Leibniz
(`runs/strips-v1/strips.html`, evidence `runs/strips-v1/evidence.json`).
There is one strip per path and one cell per step. Each cell is colored
by where the step sits in its library: for set.mm, the part of the
database; for Mathlib, the module area. Section 6's record of which
steps the source text names is shown as an outline. Each library's areas
are its own and are not matched across libraries.

| Witness paths              | Basel set.mm | Basel Mathlib | Leibniz set.mm | Leibniz Mathlib |
| -------------------------- | -----------: | ------------: | -------------: | --------------: |
| Paths                      |            7 |            11 |              6 |              12 |
| Steps per path, median     |            7 |            13 |            7.5 |            10.5 |
| Steps per path, range      |       6 – 11 |        6 – 22 |          6 – 9 |          5 – 25 |
| Areas per path, range      |        1 – 3 |         2 – 6 |          2 – 4 |           1 – 4 |
| Steps named by source text |      24 / 55 |       2 / 150 |         7 / 45 |         2 / 159 |

Basel's set.mm paths start in "BASIC REAL AND COMPLEX FUNCTIONS"; five
of the seven leave it, for "REAL AND COMPLEX NUMBERS", analysis or set
theory. Most of their outlined cells are the first steps, through the
`basel` lemma family. Basel's Mathlib paths start in `NumberTheory`
(`ZetaValues`); ten of the eleven then pass through `Analysis` before
other areas. In both Mathlib proofs the only outlined cell is
`CommRing.orzechProperty` (`RingTheory`), named up from the
`LinearAlgebra` step before it, on the two paths to #80 (section 6).

Reading: the strips show, path by path, the gap section 6 counts. The
set.mm text names many of the first steps down from Basel and a few from
Leibniz. The Mathlib text names none of the argument's steps, and its
witness paths are longer and cross more areas. Each strip is one
shortest path among many, so it shows where a route can run, not the
route the authors had in mind.

## 16. The four tool pairs, drawn

`toolpairs.py` draws section 12's four pairs on one chart
(`runs/toolpairs-v1/toolpairs.html`, evidence
`runs/toolpairs-v1/evidence.json`). For each pair and library it counts
the references between the proof's own part (section 7's family) and
the tool: 1 when a family member uses it directly, otherwise the steps
after the last family member on `pairs.py`'s shortest path. The chart
marks whether the declaration reached is the designated one or another
form. Section 12's "same statement form" column is shown beside it as
investigator reading.

| Pair                     | set.mm                               | Mathlib                          |
| ------------------------ | ------------------------------------ | -------------------------------- |
| Ptolemy and chords       | not reached                          | 1                                |
| Heron and law of cosines | 1                                    | 2, through the alias `law_cos`   |
| Taylor and L'Hôpital     | 1                                    | not reached                      |
| Area of a circle and FTC | 1, through `ftc2nc` (section 9)      | 2, through a form one step above |

Drawn together, the pairs split as section 12 reads them. The two pairs
with the same statement form use the tool in both libraries, within two
references. The two with different forms use it in one library only.
Where a step is added, it passes through another form of the tool (a
restatement, an alias, a variant), not a different argument. Four pairs are too few to
generalize from (Next).

## Summary

| Question                                           | Result                                                           |
| -------------------------------------------------- | ---------------------------------------------------------------- |
| Same theorem in both libraries, by their own lists | 69 list numbers                                                  |
| Basel's stated approaches                          | Cauchy (set.mm); Bernoulli polynomials and Fourier (Mathlib)     |
| Listed theorems Basel reaches                      | 6 in set.mm, 10 in Mathlib, 4 in both                            |
| Leibniz's stated steps                             | the same four in both; each a direct reference                   |
| Where Leibniz's routes part                        | below the log series: mean value theorem (set.mm), FTC (Mathlib) |
| Steps the sources name                             | the top of an argument; rarely below it                          |
| Listed theorems used at a proof's boundary         | 10 in set.mm, 5 in Mathlib (of 257 and 245 reached)              |
| Listed facts reached only under other labels       | 3 in set.mm, one shared with Mathlib; none found in Mathlib      |
| People credited across the 69 closures             | 78 in set.mm (45 in all); 247 Mathlib module authors (2 in all)  |
| A listed tool used in both libraries               | 2 of 4 pairs, where both state the theorem in the same form      |
| Listed reach, all 69 theorems                      | 252 set.mm, 219 Mathlib, 104 in both                             |
| Closure in place before the theorem entered        | median 77% set.mm, 78% Mathlib (Basel: 70%, 90%)                 |
| Size of a proof's boundary (distinct targets)      | median 158 set.mm, 190 Mathlib; Leibniz: 287 and 328             |
| Witness path steps named by source text            | Basel 24/55 set.mm, 2/150 Mathlib; Leibniz 7/45, 2/159           |
| Tool pairs used in both libraries (of four)        | 2, both where the lists name the same statement form             |

The two libraries' own theorem lists give the correspondence that R-5
needs. Reach through the other listed theorems shows each formalization's
route. For Basel it shows the two approaches the sources describe, and for
Leibniz the steps of the one approach they share. Witness paths show where
that shared approach rests on different tools: the mean value theorem in
set.mm, the Fundamental Theorem of Calculus in Mathlib.
The sources' own text names the top of each argument, not the rest, so
separating argument from general structure below that is interpretation.
The records do mark the proof's own part: its boundary holds Leibniz's
stated steps in both libraries, and 15 direct uses of one listed theorem
by another.

## Limits

- Reach follows each library's recorded references: proof reference tables
  in set.mm; type and value references, including automation, in Mathlib.
- Only listed theorems serve as landmarks. Unlisted intermediate results
  are counted in the closures but not compared.
- Landmarks are the designated declarations. Another formalization of
  the same fact, as `prmunb` for #11, is not matched (section 8).
  Section 9 recovers three such reaches from records; forms without a
  restatement or a relating citation still need reading.
- Mathlib credit is per module header, not per declaration (section 11).
- An alias stands between a use and the listed declaration, so section 7
  misses direct uses through aliases (section 12, Heron).
- A Mathlib module is a coarse family: it may hold general results not
  written for the theorem, as `ZetaValues` does. set.mm families rely on
  comment and label conventions.

## Correction (2026-12-08)

`two_libraries.py` assigned ids to names seen only as references in set
iteration order, which follows Python's per-process string hashing. Ids
could therefore differ between runs. Reach and counts do not depend on
ids, but shortest-path tie-breaking and id-sorted lists do. The code now
sorts first. Every run was regenerated: the recorded results are unchanged
and only the code and input hashes differ. The release procedure's
compares, run twice, pass.

## Next

- The same focus and witness paths for other matched theorems whose
  sources name their steps.
- The remaining direct uses of section 7 read against their sources, as
  section 12 does for four pairs; first those where only one library
  uses the tool.
- Whether "same statement form, same tool" (section 12) holds beyond
  four pairs. That needs a record of each listed statement's form, read
  from the sources.
- A restatement test for Mathlib (section 10) needs declaration types,
  which the dependency run does not record; a later Lean run could add
  them.
- Per-declaration credit in Mathlib (section 11) would need the
  repository's history, which the pinned snapshot does not include.
