# Observations, interpretations and examples

All observations below are computed from the acquired snapshot identified in
[methods](methods.md), not illustrative or invented data. Labels are searchable
in [the observatory](runs/final-v2/observatory.html), which supplies expressions,
hypotheses, credits, comments and pinned source links. JSON field names below
refer to `runs/final-v2/analysis.json`.

## 1. The recorded graph is not an executed-proof graph

**Observation.** The snapshot contains 122,001 labeled statements, 48,595 proofs
and 1,576,573 distinct proof-to-reference-table edges. All proofs are compressed.
The existing parser deduplicates the compressed reference table and does not
decode its body. Mandatory hypotheses are not necessarily listed in that table.
Consequently, these edges do not reconstruct complete proof execution.

**Observation.** Eighteen proofs have zero recorded references, including `idi`,
`a1ii`, `conventions`, `mathbox` and `iin1`. This is not evidence that they have no
premises, no proof steps or no mathematical dependencies. A compressed proof can
use mandatory hypotheses without a nonempty explicit reference table.

**Negative result.** Neither label-occurrence counts nor ordered executed
reference subsequences can be recovered from these normalized records. Counting
each stored reference once recovers distinct referencing-proof counts only.
Table order must not be relabeled as reasoning order.

Evidence: `counts`, `unavailable`; existing parser `_parse_proof`; existing
inventory `counts.compressed_proofs` and `normal_proofs`.

## 2. Syntax construction and inference reuse have different profiles

**Observation.** The most referenced statement is `wcel`, expression `A e. B`,
listed by 36,574 proofs. The next entries include `wceq` (`A = B`, 29,148),
`wa` (`( ph /\ ps )`, 27,567), `cfv` (``( F ` A )``, 25,303), and `co`
(`( A F B )`, 24,265). These are syntax statements rather than provable assertions.

For assertions, the leading statements are:

| Label     | Conclusion (source notation) | Distinct referencing proofs |
| --------- | ---------------------------- | --------------------------: |
| `syl`     | `( ph -> ch )`               |                      15,361 |
| `eqid`    | `A = A`                      |                      11,705 |
| `adantr`  | `( ( ph /\ ch ) -> ps )`     |                      10,525 |
| `a1i`     | `( ps -> ph )`               |                       8,439 |
| `syl2anc` | `( ph -> th )`               |                       8,267 |
| `adantl`  | `( ( ch /\ ph ) -> ps )`     |                       7,338 |
| `simpr`   | `( ( ph /\ ps ) -> ps )`     |                       7,327 |

These displayed conclusions are not complete inference rules: for example,
`syl` also has hypotheses `( ph -> ps )` and `( ps -> ch )`.

**Interpretation.** Syntax constructors and frequently reused inference rules
are useful navigation anchors. Their frequency alone is not evidence of
fundamental mathematical mechanisms or mathematical importance.

**Attribution.** The source credits `syl` to NM (1992-09-30), with proof shortening
by Mel L. O'Cat (2011-10-20) and Wolf Lammen (2012-07-26). Its comment already
identifies it as the most commonly referenced assertion, using older counts.
The present ranking is therefore not claimed as a novel discovery. Its
Whitehead–Russell bibliography tag is antecedent evidence, not an attribution
of the current formal proof to those authors.

Evidence: `most_referenced`, `most_referenced_assertions`, full source-local cards.

## 3. Reference counts have a wide range

**Observation.** The median number of distinct recorded references is 22; the
90th percentile (specified order statistic) is 72; the maximum is 508 and minimum
is zero. The full exact histogram, including the zero bin, is retained.

**Interpretation.** This is a description of reference-table breadth, not proof
length or mathematical difficulty. Repetition, compressed subproof reuse and
mandatory hypotheses are not captured by this statistic.

Evidence: `dependency_distribution`.

## 4. Co-occurrence exposes a dense common vocabulary

**Observation.** Every one of the 4,950 unordered pairs among the top 100
assertion labels occurs in at least three proof tables. The initially defined
rare-pair view (support one or two) is empty for this vocabulary.

Expanding to the top 300 assertions gives 44,770 observed pairs out of 44,850
possible pairs: 80 pairs are absent and 418 observed pairs have support one or
two. The report retains the top 100 rare examples, not all 418.

The pair `adantr` / `syl` occurs in 6,506 proofs. Independent marginals predict
about 3,326.98 co-occurrences, giving descriptive lift 1.956. `adantr` / `simpr`
occurs in 5,217 proofs, with lift 3.287.

**Candidate interpretation.** Antecedent adjustment and implication chaining
may form useful bundles for exploration. **Alternative explanations:** frequent
logical infrastructure, theorem-family conventions, proof size, compression
choices and shared authorship can produce these associations. The independence
baseline does not control those factors; lift is not a significance test.

Evidence: baseline-v1 and final-v2 `parameters`, `counts`, `frequent_pairs`.

## 5. An infrequent conjunction of reference labels is inspectable

**Observation.** Among the top 300 assertions, `albii` and `oveq12d` co-occur in
exactly one proof table, `ssdifidlprm`. Their independent-marginal expected count
is about 30.03, giving lift 0.0333.

- `albii` concludes `( A. x ph <-> A. x ps )` from equivalence `ph <-> ps`.
  The source describes adding a universal quantifier to both sides; credit NM,
  1994-08-07.
- `oveq12d` concludes `( ph -> ( A F C ) = ( B F D ) )` from conditional
  equalities of both arguments. Credit NM, 1995-03-13; proof shortening Andrew
  Salmon, 2011-10-22.
- `ssdifidlprm` concerns a prime ideal under multiplicative-closure conditions,
  with 161 direct recorded references. Credit Thierry Arnoux, 2025-06-03.

**Interpretation.** This is a concrete place to inspect the interaction of
quantification and operation-value equality in an algebraic argument.
**Alternative explanation:** these labels may usually occupy different theorem
families or be replaced by related lemmas. Low joint support does not establish
a surprising mathematical connection, and the vocabulary was selected by
frequency rather than randomly sampled.

Evidence: `rare_pairs[0]`; the three source cards and their full hypotheses.

## 6. Repeated exact dependency sets are often local theorem families

**Observation.** There are 171 distinct reference sets of size at least two
shared by multiple proofs. The largest group has 14 proofs, including
`mdandyv1`, `mdandyv10`, `mdandyv11`, `mdandyv12` and `mdandyv13`. Its shared set is
`bothfbothsame`, `bothtbothsame`, `pm3.2i`, `wa`, `wb`.

The inspected `mdandyv1` and `mdandyv10` cards have different equivalence
conclusions and different assignments of `T.` and `F.` in their hypotheses.
Both are credited to Jarvin Udandy, 2016-09-06, and their comments describe
matching propositions under those equivalences.

**Interpretation.** A repeated local construction family is a plausible reading.
**Alternative explanation:** shared reference sets may simply reflect a small
common lemma vocabulary. The grouping discards application order, substitution,
multiplicity and internal dependency edges. It establishes neither proof
equivalence nor a corpus-independent mechanism.

Evidence: `repeated_stars`; full comments and hypotheses in the observatory.

## 7. Section crossings predominantly reflect reuse of infrastructure

**Observation.** 1,469,253 of 1,576,573 recorded edges cross the deepest recorded
header boundary (about 93.19%). No endpoint lacks section information.
The largest section-pair count is 10,506, from “Construction of a vector space
from a Hilbert lattice” to “Abbreviated conjunction and disjunction of three
wff's.” Other large destinations from the former section include “Logical
conjunction,” “Class equality” and “Functions.”

**Interpretation.** Reuse of logical and syntactic infrastructure explains at
least some apparent cross-section connectivity. This is not a measured rate of
cross-domain mathematical discovery. Deepest headers mix granularity and are
editorial boundaries; broader section aggregation and exclusion of syntax are
useful sensitivity analyses.

Evidence: `counts.cross_section_edges`, `cross_sections`, sections 1458 and 14.

## 8. Direct versus transitive structure exposes axiomatization choices

| Statement | Direct recorded references | Transitively reachable statements |
| --------- | -------------------------: | --------------------------------: |
| `id`      |                          3 |                                 6 |
| `syl`     |                          3 |                                 7 |
| `syl5`    |                          2 |                                13 |
| `mp2`     |                          2 |                                 2 |
| `addcom`  |                         25 |                             2,237 |
| `mulcom`  |                          1 |                                 1 |

All six traversals are complete within the 10,000-node limit. Reachability
includes direct references and excludes the selected node.

**Observation.** `addcom` states commutativity of complex-number addition.
Its comment says it used to be an axiom until found dependent on the others,
is based on ideas by Eric Schmidt, and credits Scott Fenton (2013-01-03).
`mulcom` states commutativity of complex-number multiplication, but its comment
identifies it as an alias for `ax-mulcom`; credit NM (2008-03-10).

**Interpretation.** A large structural contrast between related mathematical
properties can arise from where a formal library draws its axiom boundary.
This is a useful counterexample to treating dependency depth or breadth as
intrinsic mathematical complexity. The Schmidt antecedent in free text is
preserved separately from the structured contributor credit.

Evidence: `neighborhood_examples`, source cards and direct-reference lists.

**Recovery, not discovery.** The contrast recovers documented results, credited
to Eric Schmidt and Scott Fenton (`addcom`) and to NM (`ax-mulcom`, `axmulcom`,
`mulcom`). It does not discover them. MO-009D tests the same relation on all
24 documented construction pairs: [recoveries.md](recoveries.md).
