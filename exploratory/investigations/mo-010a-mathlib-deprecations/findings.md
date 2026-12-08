# Findings: Mathlib deprecations as documented renames

Snapshot `2026-12-07-6ab08a03`. Script `deprecations.py`, evidence
`runs/snapshot-v1/evidence.json`, rows `runs/snapshot-v1/deprecations.jsonl`.
The evidence records the SHA-256 of every input, of the code and of the
rows file.

Each deprecation below was made by Mathlib's contributors. Mathlib's source
records no author for a deprecation, so each row carries its module's
header authors, labelled `module_authors`. 6,405 of the 6,407 rows have
them.

## Method

- **Source evidence.** Declarations the source scanner marks with the
  `deprecated` attribute. For each, the attribute text is quoted from the
  raw source, with its `since` date, any replacement named in the
  attribute, and any message. For an `alias`, the replacement is the
  right-hand side of `alias old := new`.
- **Elaborated evidence.** The dependency records extracted from the
  kernel-replayed build (dependency run `20261208T002203Z`, verification
  run `20261207T214500Z`). For each deprecated alias, the check reads the
  references of the elaborated declaration's value.
- **Name resolution.** Namespaces come from the source scanner. Two forms
  need care:
  - `_root_.X` names `X` in the root namespace, as in Lean;
  - Lean names a private declaration `_private.<module>.0.<name>`.

## 1. What Mathlib documents: 6,407 deprecations

| Measure                      | Count                                                     |
| ---------------------------- | --------------------------------------------------------- |
| Deprecated declarations      | 6,407 in 1,317 modules                                    |
| Library                      | 6,392 Mathlib, 15 Archive                                 |
| Kind                         | 4,793 alias, 1,047 theorem, 265 lemma, 168 def, 134 other |
| With a `since` date          | 6,407                                                     |
| Replacement named            | 5,831 (4,781 by alias, 1,050 in the attribute)            |
| No replacement, with message | 570 of 576                                                |

The dates run from 2026-06 to 2026-12-05, with one earlier entry
(`Rep.groupCohomology.projectiveResolution`, since 2025-06-06). The most
recent months hold the most: 1,472 in October and 1,652 in November.

## 2. Aliases: 4,761 of 4,761 recovered

4,761 deprecated aliases have both a resolved name and a named
replacement. For every one:

- the elaborated declaration is present in the dependency records;
- its value refers to the documented replacement;
- its value refers to nothing else.

The elaborated declarations are 4,449 theorems and 312 definitions. Eight
are private, and are found under their `_private.<module>.0.` names. Two of
them are in `Mathlib.ModelTheory.Arithmetic.Presburger.Semilinear.Basic`,
and the others are in `BinaryEntropy`, `SharplyLT.Basic` (two),
`Alternating.Basic` and `Topology.Sion` (two).

So the source's statement "old is now new", made 4,761 times by Mathlib's
contributors, matches the elaborated library exactly.

## 3. Forms the scanner leaves unnamed: 32 aliases

The source scanner gives no name for 32 deprecated aliases. The forms seen
include:

- the alias name on the line after the attribute;
- `@[to_additive (attr := deprecated …)] alias`;
- `alias ⟨a, b⟩ := iff_lemma`, which names two declarations at once.

These are still counted in §1 and are left out of §2.

## 4. Replacements named in the attribute

Script `replacements.py`, evidence `runs/replacements-v1/evidence.json`,
rows `runs/replacements-v1/replacements.jsonl`.

For 1,050 deprecations the attribute itself names the replacement, and
1,032 of them have a name from the scanner. Unlike an alias, the old
declaration keeps its own statement and proof, so the two can be compared.

**Source evidence.** The attribute may carry `+typeChanged`. Lean's
deprecation linter (`Lean/Linter/Deprecated.lean`, toolchain
`v4.37.0-rc2`) compares the old and new types, up to reducible
definitional equality, when the attribute is elaborated. It warns when
they differ and the marker is absent, and when the marker is present but
not needed. So the marker is a contributor's statement about the type,
checked by Lean.

**Resolution.** 1,030 of 1,032 replacements resolve:

- 999 to declarations in the extracted roots;
- 31 to declarations in Lean core or Batteries, which appear in the
  records only as references, so only their value use is checked.

The replacement is tried in the declaration's namespaces (innermost
first), then the root, then the namespaces named by `open` commands
above it in the file. This approximates Lean's rule. It ignores where
sections end, and 27 names have more than one candidate, of which the
first is taken. Two resolve to nothing:
`LinearMap.range_domRestrict_eq_range_iff` (to `map_eq_range_iff`) and
`Class.sep` (to `Sep.sep`).

**Results.** 1,028 pairs have both sides resolved:

| Measure                              | No `+typeChanged` | `+typeChanged` |
| ------------------------------------ | ----------------: | -------------: |
| Pairs                                |               101 |            927 |
| Old value refers to the replacement  |                56 |            398 |
| Types compared (both in the records) |                77 |            920 |
| Type references identical            |                50 |             49 |

- **Without the marker** the linter has found the types reducibly equal.
  50 of 77 refer to exactly the same constants. Of the other 27, 22 state
  the old type with a name that is itself deprecated, such as `Tree` for
  `BinaryTree` and `equivOfInverse'` for `ofContinuousLinearMap`. The
  statement was renamed together with its vocabulary. The other five
  include `ZFClass` for `Set` and `Setoid.r` for `≈`.
- **With the marker**, 871 of 920 pairs differ in the constants their
  types refer to. 49 refer to the same constants, for example
  `MulEquiv.apply_eq_iff_symm_apply` and its replacement
  `MulEquiv.eq_symm_apply`. Reference sets alone do not separate such
  types.
- 454 of the 1,028 old proofs refer directly to their replacement.
- 498 replacements are in the same module as the old declaration.
- Four replacements are themselves deprecated: `OneHom.pow_apply`,
  `spectrum.mem_resolventSet_of_norm_lt`, `AlgHom.norm_apply_le_self` and
  `ENNReal.tsum_biUnion`.

Comparing type references agrees with the contributors' marker for 921 of
the 997 compared pairs. Where it disagrees, the cause is visible in the
records: renamed vocabulary or reducible definitions in one direction,
rearranged statements in the other. That shows what reference sets can and
cannot say about statement identity, which matters for comparing the same
theorem across libraries (R-5).

## Summary

| Documented result               | Count | Recovered by structure                                               |
| ------------------------------- | ----: | -------------------------------------------------------------------- |
| Deprecated alias, old := new    | 4,761 | 4,761 refer to new, and only new                                     |
| Replacement named in attribute  | 1,032 | 1,030 resolved; type references agree with the marker for 921 of 997 |
| Deprecation with message only   |   570 | source text recorded                                                 |
| Alias with a name left unparsed |    32 | source text recorded                                                 |

Mathlib's renames give a large, dated, contributor-made set of documented
identities. The dependency records recover every alias among them, and the
`+typeChanged` marker calibrates statement comparison by reference sets.
The set is a calibration base for later identity work on Mathlib, as
set.mm's documented results are for MO-009D.

## Next

- Compare types themselves, not only the constants they refer to, for the
  76 pairs where reference sets and the marker disagree.
- Resolve the 32 unnamed aliases from the scanner side.
