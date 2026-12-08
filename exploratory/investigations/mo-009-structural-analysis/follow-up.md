# Open questions and proposed interfaces

These are proposals for review, not changes to the other corpus work.

1. **Compressed proof decoding.** A separate adapter could expose decoded label
   applications, mandatory floating/essential hypotheses, saved-subproof reuse
   and source spans. Declare whether reuse is counted as an instruction or
   recursively expanded occurrence. Preserve the compressed bytes. Only then
   compare occurrence counts with distinct-proof counts and mine ordered
   subsequences. An executed reference sequence is still not automatically a
   mathematical reasoning sequence.
2. **Corpus capabilities.** Agree on corpus/revision-scoped IDs, source evidence
   links, credit relations, edge kind, completeness and sequence-availability
   flags. Mathlib declaration references need not have Metamath proof-step
   semantics. Do not map missing sequence evidence to an empty sequence.
3. **Candidate abstraction review.** Inspect `adantr` / `syl` bundles with
   hypotheses and substitutions visible. Compare multiple proofs and explicit
   counterexamples before proposing a stable interface or mechanism boundary.
   Relate any eventual proposal to the existing MO-002 proof-planning notes;
   this analysis does not independently verify that scholarship.
4. **Confounding controls.** Recompute pair associations stratified by proof
   breadth, section and contributor. Compare nearby lemma variants. Report
   vocabulary sensitivity beyond the 100/300-label runs before treating rare
   pairs as mathematically unexpected.
5. **Section granularity.** Compare part, chapter and deepest-header crossings,
   both with and without syntax statements and common logical infrastructure.
   Normalize by source-section size before ranking unusually connected sections.
6. **Pattern scope.** Exact stars are only the first bounded pattern family.
   Consider selected two-hop shapes with source evidence and explicitly limited
   candidate counts. Compare hypotheses, substitutions and conclusion interfaces
   before relating structural similarity to mathematical equivalence.
7. **Axiomatization sensitivity.** The `addcom` / `mulcom` contrast motivates
   comparisons across formalizations and revisions. Source comments document
   different axiom/derived status; historical transition analysis needs earlier
   acquired snapshots, not inferred history from graph topology alone.
   MO-009D (positive controls) recovers the documented dependence and
   construction pairs and reports where structure falls short:
   [recoveries.md](recoveries.md).
8. **Instrument validation.** Complete actual browser visual, accessibility and
   performance checks. The DOM smoke test is useful but does not substitute for
   rendering. Consider a local indexed backend if the complete snapshot makes
   startup or browser memory unwieldy.
9. **Proof validity.** Integrate a named established verifier through the existing
   verifier architecture before making any proof-correctness claim.

No extraction requirement or shared-interface proposal above was implemented
unilaterally. Existing acquisition, normalization, registry, shared CLI and
published observatory files were left untouched by this work.
