# Corpora

The registry is [`configs/corpora.toml`](https://github.com/structural-explainability/se-math-ops/blob/main/configs/corpora.toml).

## Acquired

### Metamath Proof Explorer (`metamath-set-mm`)

| Field | Value |
| --- | --- |
| Status | **Implemented** |
| Upstream | <https://github.com/metamath/set.mm> (branch `develop`) |
| Revision | `22572c1dcbf0cdafb706813109f3791d853c9309` (2026-12-07) |
| Files | `set.mm` (52,294,133 bytes), `LICENSE`, `README.md` |
| set.mm SHA-256 | `fd6d00168ded9a389b3945f55c697783fdf5d2694735578efa22997df0ce9ea3` |
| License | CC0 1.0 (from the `LICENSE` file at the revision) |
| Redistribution | Permitted |
| Acquired | 2026-12-07, 20.7 s, 52,307,221 bytes |

Notes:

- GitHub's license detector reports `NOASSERTION`;
  the license file text is CC0 1.0 Universal.
- Statements carry contributor credits in their comments.
  These are extracted verbatim as source-local attribution.
- The structural inventory found 122,001 labeled statements,
  48,591 provable theorems, 1,951 section headers and
  1,576,573 proof references, with no structural errors.
  See the [inventory](explore/metamath/index.md).

## Planned

| Corpus | Representation | Open questions |
| --- | --- | --- |
| NaturalProofs | Natural-language statements and proofs | License per component source; version |
| Mathlib | Lean 4 formal library | Pinned revision; extraction route (LeanDojo or Lean export) |
| LeanDojo | Formal proofs with premises | License; dataset version |
| Mizar Mathematical Library | Mizar formal library | License terms; acquisition method |
| Archive of Formal Proofs | Isabelle developments | Per-entry licenses |

A planned corpus gets a version entry only after its license,
version and acquisition method are verified.

## Rules

- Preserve original bytes where permitted.
- Pin every acquisition to an exact upstream revision.
- Never treat multiple representations of a theorem
  as independent discoveries.
- Never presume that obscure or non-English sources were absent
  from a model's training data.
