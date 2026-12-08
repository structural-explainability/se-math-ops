# Findings: documented results as positive controls

Snapshot `2026-12-07-22572c1d`. Script `controls.py`, evidence
`runs/snapshot-v1/evidence.json`. The evidence records the SHA-256 of the
input and of the code.

Every result below was established by set.mm's contributors, and the
credits come from the source comments. This investigation measures how much
of each result the structural records recover.

## Method

- **Source evidence.** Pairs come from the comments themselves:
  - "justified by Theorem ~ X" on an `ax-` axiom;
  - "redundant" near a cross-reference;
  - "used to be one of our complex number axioms".

  The construction pairs are those whose theorem is described as
  "construction-dependent".

- **Measurements.** Three per pair:
  - whether the statements are identical (same formula and same essential
    hypotheses);
  - whether the theorem's transitive reference closure reaches its own
    axiom;
  - for construction pairs, whether that closure reaches any axiom the
    construction justifies.
- **Limits.**
  - Reachability follows the distinct labels in proof reference tables,
    not decoded proof steps.
  - Disjoint-variable conditions are not in the derived records, so
    "identical" is identical up to `$d` conditions.
  - A redundancy pair is kept only when the statements are identical.
    Weak variants that add hypotheses, such as `ax10w`, and mere mentions
    near the word "redundant" are dropped.

## 1. Construction boundary: 24 of 24 recovered

The source lists 22 numbered complex-number axioms plus `ax-addf` and
`ax-mulf`. Each one names a construction-dependent theorem that justifies it.
For all 24 pairs the structure shows the documented relation:

- **Same statement.** The axiom and its justifying theorem state the same
  thing (24/24).
- **Not circular.** The theorem's closure does not reach its own axiom
  (24/24).
- **Below the boundary.** The closure reaches none of the 24 justified
  axioms (24/24). The justifying theorems are proved from the construction
  of the complex numbers, beneath the axiom layer they support. Closures
  range from 3,113 to 3,369 reachable statements.

Credit: mostly NM, 1994–2005, for the axioms and their constructions.
Eric Schmidt is credited for `ax-rnegex` and `ax-rrecex` (2007), and Scott
Fenton for `ax1rid` (2013). The evidence records the first `Contributed by`
credit for each axiom and each theorem.

**Interpretation.** Exact statement matching combined with closure
reachability recovers the axiom boundary without reading the comments.
Commentary links are not proof edges, so the instrument keeps the two
separate. Here the two kinds of evidence agree.

## 2. Redundant axioms (snapshot-v1)

Twenty-two documented pairs have identical statements.

- **Derivations (14).** The theorem's closure does not reach the axiom:
  - `axc11n` and `axc11nfromc11` for `ax-c11n` (NM; Megill lemma L12);
  - `axc14` for `ax-c14`;
  - `axc16` and `axc16b` for `ax-c16`;
  - `axsep` for `ax-sep`, derived from `ax-rep` (NM, 2006-09-11);
  - `axnul` for `ax-nul` (Jeff Hoffman, 2008);
  - `axpr` for `ax-pr` (NM, 2006);
  - `axdc` for `ax-dc`, derived from `ax-ac` and `ax-inf` (Mario Carneiro,
    2013-01-25);
  - `cnexALT` for `ax-cnex`, assuming `ax-rep` (NM, 2004);
  - `axcnex` for `ax-cnex`, from the construction (Mario Carneiro,
    2014-11-17);
  - `pm2.04` for `ax-frege8` (NM, 1992; Frege's Proposition 8);
  - `axtco` for `ax-tco` (Matthew House, 2026-04-06);
  - `ax13w` for `ax-13`.
- **Restatements (8).** The closure reaches the axiom:
  - `hbn1` and `cnex`, which the source calls aliases;
  - `ax5ALT`, which "simply repeats" `ax-5`;
  - `ax12`, `ax13` and `ax13v`;
  - `axtco1` and `axtco1from2`.

**Snapshot-v1 miss, recovered in snapshot-v2 (§4).** `ax13` derives `ax-13`
from `ax13v` (NM, 2015-12-21). `ax13v` weakens `ax-13` by disjoint-variable
conditions, and by design it is the only theorem that references `ax-13`.
Without `$d` conditions in the records, v1 could not tell this weakening
from a copy.

**Correction (2026-12-07).** An earlier version of this section also
counted `ax12` as a miss. That was wrong. The source calls `ax12` a
rederivation "from ~ ax12v …, ~ axc11r , and ~ axc15", and the comment on
`axc11r` notes "the use of ~ ax-12 (and not merely ~ ax12v …)". The
structure (`ax12 → axc11r → ax-12`) matches the documented result.

## 3. Former axioms: status not recoverable, dependency recovered

The source says `addcom`, `addlid` and `addrid` each "used to be one of our
complex number axioms, until it was found to be dependent on the others".
Each is "Based on ideas by Eric Schmidt" and credited to Scott Fenton,
2013-01-03.

- **Recovered.** All three are now theorems. Each closure reaches 20 of the
  24 construction-justified axioms and misses `ax-addf`, `ax-mulf`,
  `ax-pre-mulgt0` and `ax-pre-sup`. Each reaches `ax-mulcom` through a short
  path:
  - `addcom → 1p1times → mullid → mulcom → ax-mulcom`;
  - `addlid → cnegex → mul01 → mulcom → ax-mulcom`;
  - `addrid → mul01 → mulcom → ax-mulcom`.

  So the present structure shows that the documented dependence holds.
  The `addcom` path is the one MO-009C recorded.

- **Not recovered (negative result).** No current axiom has the same
  statement as any of the three. A single snapshot shows only that they are
  derived. That they _were_ axioms is recorded only in the comments.
  Recovering the change itself needs an earlier acquired snapshot.

## 4. Snapshot-v2: with disjoint-variable conditions

`se-math-ops metamath inventory` now also writes `disjoint.jsonl`: the
mandatory `$d` pairs of each assertion, 17,809 of them in this snapshot.
The existing derived files are byte-identical. Script
`controls_disjoint.py`, evidence `runs/snapshot-v2/evidence.json`.
Snapshot-v1 is kept as it was.

The records agree with the source where the source states the conditions.
`ax13v` has the pairs `(x, z)` and `(y, z)`, and its comment describes
"distinct variable restrictions on pairs `x , z` and `y , z`".

Results for the same 46 documented pairs:

- **Construction pairs.** 24 of 24 remain identical once `$d` conditions are
  included, and all 24 are derivations.
- **Redundancy pairs.** 18 of 22 are identical including `$d`. Each pair now
  agrees with what its source comment documents:
  - **Derivations, 14.** As in v1, the closure avoids the axiom. These
    include `ax13w`, which "Uses only Tarski's FOL axiom schemes".
  - **Derivation through a weakening, 1.** `ax13`. Every route from `ax13`
    to `ax-13` passes through `ax13v`, a weakening (same formula, more `$d`
    pairs). The witness path is `ax13 → ax13lem1 → ax13v → ax-13`.
  - **Proved from the axiom, 7, each as documented:**
    - `hbn1` and `cnex`, aliases;
    - `ax5ALT`, which "simply repeats" `ax-5`;
    - `ax12`, rederived through `axc11r`, which uses `ax-12`;
    - `ax13v`, a weaker form with more `$d` pairs;
    - `axtco1` and `axtco1from2`, stronger forms with fewer `$d` pairs.
      The source says `axtco1` "generalizes the statement of ~ ax-tco".

## Summary

| Documented result                    | Pairs | Recovered by structure                                      |
| ------------------------------------ | ----: | ----------------------------------------------------------- |
| Construction justifies axiom         |    24 | 24 (all measures, including `$d`)                           |
| Axiom redundant, same formula        |    22 | 22 agree with the source (v2); 15 derived without the axiom |
| Former axiom now dependent on others |     3 | dependency yes; former status needs an earlier snapshot     |

Comments supply the history and the credit, and the structure confirms the
relations they state. Adding `$d` conditions closed the v1 gap. The former
axioms' status needs an earlier snapshot (roadmap R-6).
