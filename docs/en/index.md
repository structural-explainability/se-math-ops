# Math Ops

> Explore the structural and compositional organization
> of mathematical knowledge.

Math Ops is an open research project.
The project acquires public mathematical corpora at pinned versions,
checks Mathlib with Lean's own tooling, exposes the structure
of each corpus with contributor attribution preserved,
and supports human and AI investigators in examining them.

The guiding questions concern what stays the same
when mathematics is transformed, decomposed and recombined,
and what does not.

## Explore

Interactive views built from acquired, hashed data. Every mark leads back
to its evidence, and every chart has a table view. The last four are
exploratory ([Basel in Two Libraries](explore/basel/index.md), MO-010C).

<div class="grid cards" markdown>

- [![Metamath set.mm inventory](../assets/screens/metamath-inventory-light.png#only-light)](explore/metamath/index.md)
    [![Metamath set.mm inventory](../assets/screens/metamath-inventory-dark.png#only-dark)](explore/metamath/index.md)

    **[Metamath set.mm inventory](explore/metamath/index.md)**

    Sections, credit over time, citation within proofs, proof sizes.

- [![Mathlib inventory](../assets/screens/mathlib-inventory-light.png#only-light)](explore/mathlib/index.md)
    [![Mathlib inventory](../assets/screens/mathlib-inventory-dark.png#only-dark)](explore/mathlib/index.md)

    **[Mathlib inventory](explore/mathlib/index.md)**

    Library areas, imports between them, authors, cited works.

- [![Shoulders over time: share of a proof closure credited by each date](../assets/screens/mo-010c-views-light.png#only-light)](explore/basel/views.html)
    [![Shoulders over time: share of a proof closure credited by each date](../assets/screens/mo-010c-views-dark.png#only-dark)](explore/basel/views.html)

    **[Shoulders over time, and reach](explore/basel/views.html)**

    Whose work each proof stands on, and when it entered each library.

- [![Leibniz's series: the proof's own part and its references](../assets/screens/mo-010c-boundary-light.png#only-light)](explore/basel/boundary.html)
    [![Leibniz's series: the proof's own part and its references](../assets/screens/mo-010c-boundary-dark.png#only-dark)](explore/basel/boundary.html)

    **[A proof's own part and its boundary](explore/basel/boundary.html)**

    The lemmas written for a proof, and every reference out of them.

- [![Witness paths for Basel, one strip per path](../assets/screens/mo-010c-strips-light.png#only-light)](explore/basel/strips.html)
    [![Witness paths for Basel, one strip per path](../assets/screens/mo-010c-strips-dark.png#only-dark)](explore/basel/strips.html)

    **[Witness paths by library area](explore/basel/strips.html)**

    One route through each library, step by step.

- [![Four tool pairs, set.mm and Mathlib](../assets/screens/mo-010c-toolpairs-light.png#only-light)](explore/basel/toolpairs.html)
    [![Four tool pairs, set.mm and Mathlib](../assets/screens/mo-010c-toolpairs-dark.png#only-dark)](explore/basel/toolpairs.html)

    **[One theorem as a tool for another](explore/basel/toolpairs.html)**

    How far each proof sits from the theorem it uses.

</div>

## Start Here

| If you want to                           | Go to                                                                                                                                |
| ---------------------------------------- | ------------------------------------------------------------------------------------------------------------------------------------ |
| See actual data                          | [Metamath Inventory](explore/metamath/index.md)                                                                                      |
| Compare two libraries' proofs            | [Basel in Two Libraries](explore/basel/index.md)                                                                                     |
| Understand the questions                 | [Research Questions](research-questions.md)                                                                                          |
| Run an investigation with your own agent | [Available Investigations](investigations/available.md)                                                                              |
| Contribute                               | [Contribute](contribute.md)                                                                                                          |
| Know what works today                    | [Status](status.md)                                                                                                                  |
| Explore addl visualization projects      | [Visualizing Mathematical Knowledge](https://structural-explainability.github.io/se-math-ops/en/visualizing-mathematical-knowledge/) |

## Three Kinds of Statement

This site distinguishes, everywhere:

| Label                | Meaning                                                       |
| -------------------- | ------------------------------------------------------------- |
| **Proposed**         | A design, question or method not yet implemented or tested.   |
| **Implemented**      | Code exists, has automated tests, and runs on acquired data.  |
| **Verified finding** | A claim supported by preserved evidence under a stated check. |

The instrument is in use on two corpora, Metamath set.mm and Mathlib.
Results so far, each with preserved evidence:

- The pinned Mathlib snapshot replays through Lean's kernel
  ([Lean Verification](verification.md), tier B).
- Structural records recover results set.mm documents about its own
  axioms, credited to their contributors (MO-009D).
- Mathlib's declaration references agree with all 4,761 deprecated
  aliases whose contributors named a replacement (MO-010A).

Exploratory work, open and still being revised, draws the two libraries
side by side: whose work each proof stands on and when it entered, which
listed theorems each proof reaches, and where the proofs of the same
theorem part ways ([Basel in Two Libraries](explore/basel/index.md),
MO-010C).

## Principles

- Understand prior scholarship before claiming originality.
- Keep source evidence separate from investigator interpretation.
- Preserve attribution through every transformation.
- Preserve competing representations and decompositions.
- Do not equate structural similarity with historical derivation.
- Do not equate investigator agreement with correctness.

We stand on the shoulders of giants.
