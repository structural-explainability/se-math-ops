# Limitations

## Of the Instrument Today

- Two corpora are acquired: Metamath set.mm and Mathlib (Lean 4).
  Every current view reflects one formal library at a time, its notation,
  its contributors and its editorial conventions.
- The Mathlib inventory reads Lean as source text. Mathlib itself is
  checked by tiers A and B of the [Lean Verification](verification.md)
  procedure, which run Lean's own tooling and kernel.
- The Metamath parser checks structure, not proofs.
  A database can pass every check here and contain an invalid proof.
  Proof checking is delegated to established verifiers (not yet integrated).
- Section totals depend on set.mm header conventions.
- Contributor identifiers are recorded verbatim (for example `NM`, `AV`).
  They are not resolved to persons.
  Some credits use free-text roles, preserved as written.
- Proof reference counts measure citation within proofs.
  They are not measures of importance, depth or originality.

## Of the Approach

- An empty region in an embedding or chart is not evidence of missing
  mathematics. It may reflect corpus coverage, representation artifacts
  or genuine impossibility.
- Formalized libraries over-represent what has been formalized.
- Multiple representations of one theorem are not independent discoveries.
- Model investigators may have been trained on the material they examine,
  including obscure and non-English sources.
- Agreement among investigators is not correctness.
- Formal correctness is not scholarly provenance.
