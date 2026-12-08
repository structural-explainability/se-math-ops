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

## Summary

| Documented result               | Count | Recovered by structure           |
| ------------------------------- | ----: | -------------------------------- |
| Deprecated alias, old := new    | 4,761 | 4,761 refer to new, and only new |
| Replacement named in attribute  | 1,050 | not yet checked                  |
| Deprecation with message only   |   570 | source text recorded             |
| Alias with a name left unparsed |    32 | source text recorded             |

Mathlib's renames give a large, dated, contributor-made set of documented
identities. The dependency records recover every alias among them. That
makes the set a calibration base for later identity work on Mathlib, as
set.mm's documented results are for MO-009D.

## Next

- Check the 1,050 replacements named in the attribute against the
  dependency records.
- Resolve the 32 unnamed aliases from the scanner side.
