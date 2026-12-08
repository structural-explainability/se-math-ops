# Recoveries of documented results

The MO-009 follow-ups (MO-009A to MO-009D) recover results that set.mm's
contributors established and documented. Credit belongs to them:

- Eric Schmidt and Scott Fenton for the former complex-number axioms;
- NM (Norman Megill) for the axiom system, its construction and most
  redundancy proofs;
- Jarvin Udandy for the `mdandyv` series;
- the others named below.

Each recovery is a calibration point for the instrument. The result is
known and independently credited, so agreement measures the instrument,
and a miss names the record field it needs next (AGENTS.md: rediscovering
a known result is not invention).

## From initial observation to deeper investigation

| Initial observation                                         | Deeper investigation                                                                                              | Evidence type                                                                           |
| ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------------------- |
| 14 proofs share identical references                        | A 16-member series, `mdandyv0`–`mdandyv15`, with one shared comment (Jarvin Udandy, 2016-09-06)                   | Members and comment: source evidence. Treating them as one construction: interpretation |
| Multiplication commutativity has a minimal dependency graph | Justification evidence outside the formal dependency graph: `ax-mulcom` is "justified by Theorem ~ axmulcom" (NM) | Source evidence and structural measurement; the commentary link is not a proof edge     |
| Exact matching finds structural correspondence              | Exact matching misses related cases                                                                               | Negative result (instrument limit)                                                      |

### Row 1: the `mdandyv` series (MO-009A)

- **Observation.** Exact reference-set matching groups `mdandyv1`–`mdandyv14`
  into one family (F001: `bothfbothsame`, `bothtbothsame`, `pm3.2i`, `wa`,
  `wb`).
- **Source evidence.** The labels run from `mdandyv0` to `mdandyv15`, and
  all 16 carry the same comment, contributed by Jarvin Udandy on 6-Sep-2016.
  The two end members each use one of the two `both…` lemmas:
  `mdandyv0` uses `bothfbothsame` and `mdandyv15` uses `bothtbothsame`.
  Members 1 to 14 use both. Their reference
  sets therefore differ, and exact matching leaves them out.
- **Interpretation.** One 16-case construction, with the two end cases
  being the all-false and all-true ones.
- **Also recovered.** In the companion series `mdandyvr` and `mdandyvrx`
  (Udandy, 2016-09-07), members 8 to 15 are each proved from a single
  earlier member: member `15 − k` is proved from member `k` (`mdandyvr15`
  from `mdandyvr0`, `mdandyvr8` from `mdandyvr7`). Exact matching sees only
  members 0 to 7 (families F002 and F003). The mirrored half is visible as
  a one-reference pattern.

### Row 2: `mulcom` and its justification (MO-009C, MO-009D)

- **Observation.** `mulcom` has one direct reference, `ax-mulcom`, and one
  reachable statement (NM, 2008-03-10: "Alias for ~ ax-mulcom").
- **Source evidence.** `ax-mulcom` is "Axiom 8 of 22 … justified by Theorem
  ~ axmulcom" (NM, 1994-11-22). `axmulcom` is construction-dependent (NM,
  1995-08-31). It has the same displayed statement as `mulcom` and its
  closure reaches 3,292 statements.
- **Measurement.** MO-009D tests every such pair. For all 24 documented
  construction pairs:
  - the statements are identical;
  - the justifying theorem does not reach its own axiom;
  - its closure reaches none of the justified axioms.
- **Interpretation.** A minimal graph for multiplication commutativity
  reflects where the axiom boundary is drawn. It does not reflect intrinsic
  simplicity, and the justification lies across that boundary.

### Row 3: where exact matching misses (MO-009A, MO-009B, MO-009D)

- The two `mdandyv` end members (row 1).
- **Disjoint-variable weakenings.** `ax13` derives `ax-13` from its
  `$d`-weakened form `ax13v` (NM, 2015-12-21). Snapshot-v1 had no `$d`
  conditions and missed this. Snapshot-v2 adds them and recovers it: every
  route from `ax13` to `ax-13` passes through `ax13v` (MO-009D §4).
- **Former axioms.** `addcom`, `addlid` and `addrid` "used to be" axioms
  (based on ideas by Eric Schmidt; Scott Fenton, 2013-01-03). One snapshot
  shows that they are derived, not that they were axioms (MO-009D §3).

## What structure recovered

| Documented result                                               | Credited to                                                                     | Structural evidence                                                                                                                   |
| --------------------------------------------------------------- | ------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------- |
| `addcom`, `addlid`, `addrid` depend on the other complex axioms | Eric Schmidt (ideas); Scott Fenton, 2013-01-03                                  | Theorems whose closures reach 20 of 24 construction-justified axioms. Witness path: `addcom → 1p1times → mullid → mulcom → ax-mulcom` |
| 24 complex axioms justified by construction                     | NM, 1994–2005; Eric Schmidt (`ax-rnegex`, `ax-rrecex`); Scott Fenton (`ax1rid`) | 24/24 identical, non-circular, below the boundary                                                                                     |
| `ax-sep` redundant given `ax-rep`                               | NM, 2006-09-11                                                                  | `axsep` identical; closure avoids `ax-sep`                                                                                            |
| `ax-cnex` redundant                                             | NM, 2004 (`cnexALT`); Mario Carneiro, 2014 (`axcnex`)                           | Two derivations: `cnexALT` through `ax-rep` (3,548 reachable statements) and `axcnex` from the construction (3,195)                   |
| `ax-dc` follows from `ax-ac` and `ax-inf`                       | Mario Carneiro, 2013-01-25                                                      | `axdc` identical; closure avoids `ax-dc`                                                                                              |
| `ax-c11n`, `ax-c14`, `ax-c16` redundant                         | NM; `axc11n` is Lemma L12 in [Megill]                                           | `axc11n`, `axc11nfromc11`, `axc14`, `axc16`, `axc16b` identical and non-circular                                                      |
| `ax-nul`, `ax-pr`, `ax-tco` derivable                           | Jeff Hoffman, 2008; NM, 2006; Matthew House, 2026                               | `axnul`, `axpr`, `axtco` identical and non-circular                                                                                   |
| Frege's Proposition 8 (`ax-frege8`)                             | NM, 1992 (`pm2.04`)                                                             | Identical and non-circular                                                                                                            |

Details and the full list: [MO-009D findings](../mo-009d-documented-results/findings.md).
Construction families: MO-009A evidence. `addcom`/`mulcom` comparison:
MO-009C evidence.
