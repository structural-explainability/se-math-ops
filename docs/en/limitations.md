# Limitations

## Of the Instrument Today

- Two corpora are acquired: Metamath set.mm and Mathlib (Lean 4).
  Each view reflects each library's own notation, contributors and
  editorial conventions; the comparison views of
  [Basel in Two Libraries](explore/basel/index.md) put the two side by
  side without matching their categories.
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
- Credit is shown as each library records it: set.mm's dated
  contribution notes per statement, Mathlib's module headers per file.
  Neither records everyone who contributed. Collaborative work is
  committed by one person and discussed by many, so even full repository
  history would not give exact per-declaration credit.
- A Mathlib module's copyright year marks when the module was begun, not
  when each declaration in it was written.
- A witness path is one shortest route through recorded references, not
  the route the authors intended. Reaching a theorem is relying on it
  formally, not using it as a step of the argument
  ([Methodology](methodology.md#reading-reference-graphs)).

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
