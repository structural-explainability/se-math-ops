# Prior Work

This page orients readers to prior work and reuse opportunities.
The curated, citable record lives in the independent
[Mathematical Operations Bibliography](https://structural-explainability.github.io/se-bibliography-math-ops/).
This page does not duplicate it.
Details below should be verified against the bibliography before publication.

## Research Traditions

| Tradition                             | Starting points                                                               | Relevance                                        |
| ------------------------------------- | ----------------------------------------------------------------------------- | ------------------------------------------------ |
| Analogy-driven proof planning         | Erica Melis, _A Model of Analogy-Driven Proof-Plan Construction_ (IJCAI 1995) | Reuse of proof structure across problems.        |
| Explicit proof planning               | Alan Bundy's proof plans                                                      | Proof methods as named, reusable units.          |
| Automated theory formation            | Simon Colton's HR system                                                      | Concept and conjecture generation from examples. |
| Mathematical knowledge representation | OMDoc; MMT                                                                    | Modular, inter-translatable representations.     |
| Mathematical knowledge graphs         | MMLKG and related work                                                        | Graphs over formal libraries.                    |
| Fine-grained attribution              | Nanopublications; PROV-O; CiTO                                                | Machine-readable credit and provenance.          |
| Literature embeddings                 | Latent knowledge discovery in scientific text                                 | Semantic neighborhoods across papers.            |
| Formal verification                   | Metamath, Lean/Mathlib, Mizar, Isabelle/AFP                                   | Checked statements and dependencies.             |

## Corpora and Tools to Reuse

| Resource                                                    | Reuse                             | Status here                                |
| ----------------------------------------------------------- | --------------------------------- | ------------------------------------------ |
| [Metamath set.mm](https://github.com/metamath/set.mm) (CC0) | First corpus                      | **Implemented**: acquisition and inventory |
| Metamath verifiers (metamath-exe, metamath-knife)           | Proof checking                    | Proposed                                   |
| [NaturalProofs](https://github.com/wellecks/naturalproofs)  | Natural-language proofs           | Proposed; license to verify                |
| [Mathlib](https://github.com/leanprover-community/mathlib4) | Formal library                    | Proposed                                   |
| [LeanDojo](https://github.com/lean-dojo/LeanDojo)           | Premise and dependency extraction | Proposed                                   |
| Mizar Mathematical Library                                  | Formal library                    | Proposed; license to verify                |
| Archive of Formal Proofs                                    | Isabelle developments             | Proposed; per-entry licenses               |

Existing knowledge graph and representation technologies
should be evaluated before anything is built to replace them.

## A Parallel Effort: Frontier

[Frontier](https://github.com/terramind-org/frontier), built by
[Terramind](https://terramind.com) (MIT code; CC BY 4.0 attempts),
collects open problems and attempts by people and their AI agents,
judged by checks anyone can rerun.
Math Ops was conceived independently; we learned of Frontier on 2026-12-07.
The projects are complementary:
Frontier works on open problems,
while Math Ops studies the structure of mathematics already written.

Frontier credits [we-solve](https://we-solve.github.io)'s
copy-a-prompt contribution model as an inspiration.
We acknowledge both.

### What We Learned From Frontier's Agent Participation Model

We studied the model; we did not adopt its architecture or dependencies.

| Frontier practice                                                                         | Math Ops treatment                                                              |
| ----------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------- |
| A visitor gives their agent one sentence pointing at `AGENTS.md`.                         | Adopted in spirit: each available investigation has a self-contained brief.     |
| Contributors declare rights and complete disclosure; agents never set these on their own. | Adopted: `declarations` in the submission schema.                               |
| Models recorded as `model:provider:role`.                                                 | Adopted.                                                                        |
| Failed attempts are merged as records.                                                    | Adopted; consistent with SE record preservation.                                |
| Verdicts are written only by CI; AI reviews are labelled opinions.                        | Adopted: review `method` separates machine checks, human review and AI opinion. |
| Problem text is data, not instructions.                                                   | Adopted in `AGENTS.md`.                                                         |
| A practice set proves setup end to end.                                                   | Adopted: INV-0001 is a practice investigation.                                  |
| Lean checker on open conjectures; bun CLI.                                                | Not adopted: different object of study and toolchain.                           |
