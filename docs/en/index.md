# Math Ops

> Explore the structural and compositional organization
> of mathematical knowledge.

Math Ops is an open research instrument.
It acquires public mathematical corpora at pinned versions,
checks Mathlib with Lean's own tooling, exposes the structure
of each corpus with contributor attribution preserved,
and supports human and AI investigators in examining them.

The guiding questions concern what stays the same
when mathematics is transformed, decomposed and recombined,
and what does not.

## Start Here

| If you want to                           | Go to                                                   |
| ---------------------------------------- | ------------------------------------------------------- |
| See actual data                          | [Metamath Inventory](explore/metamath/index.md)         |
| Compare two libraries' proofs            | [Basel in Two Libraries](explore/basel/index.md)        |
| Understand the questions                 | [Research Questions](research-questions.md)             |
| Run an investigation with your own agent | [Available Investigations](investigations/available.md) |
| Contribute                               | [Contribute](contribute.md)                             |
| Know what works today                    | [Status](status.md)                                     |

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
The instrument should make those shoulders visible.
