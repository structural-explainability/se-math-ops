# Structural Explainability: Mathematical Operations

[![PyPI](https://img.shields.io/pypi/v/se-math-ops.svg)](https://pypi.org/project/se-math-ops/)
[![Python](https://img.shields.io/pypi/pyversions/se-math-ops.svg)](https://pypi.org/project/se-math-ops/)
[![Docs](https://img.shields.io/badge/docs-Zensical-526CFE.svg)](https://structural-explainability.github.io/se-math-ops/en/)
[![CI](https://github.com/structural-explainability/se-math-ops/actions/workflows/ci-python-zensical.yml/badge.svg)](https://github.com/structural-explainability/se-math-ops/actions/workflows/ci-python-zensical.yml)
[![License](https://img.shields.io/github/license/structural-explainability/se-math-ops.svg)](https://github.com/structural-explainability/se-math-ops/blob/main/LICENSE)
[![Release](https://img.shields.io/github/v/release/structural-explainability/se-math-ops.svg)](https://github.com/structural-explainability/se-math-ops/releases/latest)

> Explore the structural and compositional organization
> of mathematical knowledge.

## Purpose

Math Ops explores how mathematical knowledge is organized:
how results are built from one another, decomposed and reused,
and how the same mathematics is formalized in different libraries.

It acquires public corpora (Metamath set.mm and Mathlib) at pinned versions,
records their structure with contributor attribution preserved,
and draws it in interactive pages where every mark leads back to its evidence.

## Explore

Two libraries, one list of theorems: how set.mm and Mathlib prove the
69 theorems both formalize from Freek Wiedijk's list of 100
([all views](https://structural-explainability.github.io/se-math-ops/en/explore/basel/);
exploratory record MO-010C).

| Whose work each proof stands on, and when it entered                                                                                                                                                                                                                                                                                                                           | A proof's own part and every reference out of it                                                                                                                                                                                                                                                                                                                                                     |
| ------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| <a href="https://structural-explainability.github.io/se-math-ops/en/explore/basel/views.html"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/screens/mo-010c-views-dark.png"><img src="docs/assets/screens/mo-010c-views-light.png" alt="Share of Basel's proof closure credited by each date, set.mm and Mathlib" width="100%"></picture></a>      | <a href="https://structural-explainability.github.io/se-math-ops/en/explore/basel/boundary.html"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/screens/mo-010c-boundary-dark.png"><img src="docs/assets/screens/mo-010c-boundary-light.png" alt="Leibniz's series: the proof's own part and its references, set.mm and Mathlib side by side" width="100%"></picture></a> |
| **One route through each library, step by step**                                                                                                                                                                                                                                                                                                                               | **One theorem as a tool for another**                                                                                                                                                                                                                                                                                                                                                                |
| <a href="https://structural-explainability.github.io/se-math-ops/en/explore/basel/strips.html"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/screens/mo-010c-strips-dark.png"><img src="docs/assets/screens/mo-010c-strips-light.png" alt="Witness paths for Basel, one strip per path, cells colored by library area" width="100%"></picture></a> | <a href="https://structural-explainability.github.io/se-math-ops/en/explore/basel/toolpairs.html"><picture><source media="(prefers-color-scheme: dark)" srcset="docs/assets/screens/mo-010c-toolpairs-dark.png"><img src="docs/assets/screens/mo-010c-toolpairs-light.png" alt="Four tool pairs: references from each proof's own part to its tool" width="100%"></picture></a>                      |

Corpus inventories:
[Metamath set.mm](https://structural-explainability.github.io/se-math-ops/en/explore/metamath/) ·
[Mathlib](https://structural-explainability.github.io/se-math-ops/en/explore/mathlib/).

## Research Questions

- When the same theorem is proved in two libraries, what stays the same
  and what changes?
  ([Basel in two libraries](https://structural-explainability.github.io/se-math-ops/en/explore/basel/))
- Whose work does a proof stand on, and can that credit survive
  every transformation?
  ([Shoulders over time](https://structural-explainability.github.io/se-math-ops/en/explore/basel/views.html))
- Do recurring mechanisms appear across mathematical arguments,
  and can they be recognized without presuming a taxonomy?

More questions, our stance, and what counts as progress:
[Research Questions](https://structural-explainability.github.io/se-math-ops/en/research-questions/).

## Approach

Currently, we:

- Acquire public corpora at pinned, hashed versions and record their structure
  ([Corpora](https://structural-explainability.github.io/se-math-ops/en/corpus/)).
- Replay the pinned Mathlib through Lean's kernel
  ([Lean Verification](https://structural-explainability.github.io/se-math-ops/en/verification/)).
- Preserve contributor attribution in the derived records.
- Draw interactive views in which every mark leads back to its evidence
  ([Observatory](https://structural-explainability.github.io/se-math-ops/en/observatory/)).
- Record exploratory investigations with their scripts and evidence
  ([Exploratory Records](https://structural-explainability.github.io/se-math-ops/en/investigations/exploratory/)).

Future work:

- Characterize candidate mechanisms and compare them across
  representations and domains; explore decomposition and composition.
- Prospectively registered experiments, informed by the exploratory work.
  None is registered yet.

What works today: [Status](https://structural-explainability.github.io/se-math-ops/en/status/).
What comes next: [Roadmap](https://structural-explainability.github.io/se-math-ops/en/roadmap/).
The scholarship this builds on: [Prior Work](https://structural-explainability.github.io/se-math-ops/en/prior-work/).

## Observatory

Views built from acquired data:

| View                                                                                                                       | What it shows                                                   |
| -------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- |
| [Metamath set.mm inventory](https://structural-explainability.github.io/se-math-ops/en/explore/metamath/)                  | Sections, credit over time, citation within proofs, proof sizes |
| [Mathlib inventory](https://structural-explainability.github.io/se-math-ops/en/explore/mathlib/)                           | Library areas, imports between them, authors, cited works       |
| [Basel in two libraries](https://structural-explainability.github.io/se-math-ops/en/explore/basel/) (exploratory, MO-010C) | set.mm and Mathlib proofs of the same theorems, side by side    |

Further views are proposed; each view's status is on the
[Observatory](https://structural-explainability.github.io/se-math-ops/en/observatory/) page.

## Collaborative Research

Contributions, unsuccessful investigations, competing interpretations, and
verified findings are valuable and part of the record.

Run an [available investigation](https://structural-explainability.github.io/se-math-ops/en/investigations/available/)
with your own agent, or see [Contribute](https://structural-explainability.github.io/se-math-ops/en/contribute/).

## Scientific Principles

- Understand prior scholarship before claiming originality.
- Distinguish observations, interpretations, and verified findings.
- Preserve original evidence and competing explanations.
- Preserve attribution throughout transformation.
- Do not equate structural similarity with historical derivation.
- Do not equate investigator agreement with correctness.
- Make methods, implementations, and results inspectable and reproducible.
- Develop open, extensible instruments for reuse and improvement.

## Related Resources

| Resource                                                                                                                             | Description                                                                                          |
| ------------------------------------------------------------------------------------------------------------------------------------ | ---------------------------------------------------------------------------------------------------- |
| [Structural Explainability](https://github.com/structural-explainability)                                                            | Broader research program investigating structure, identity, correspondence, and transformation.      |
| [Bibliography](https://structural-explainability.github.io/se-math-ops/en/bibliography/)                                             | Curated scholarship supporting mathematical exploration, abstraction, representation, and reuse.     |
| [Visualizing Mathematical Knowledge](https://structural-explainability.github.io/se-math-ops/en/visualizing-mathematical-knowledge/) | Explore complementary projects that make mathematical knowledge visible, accessible, and explorable. |

## Status

Active development. What works today, with evidence:
[Status](https://structural-explainability.github.io/se-math-ops/en/status/).

## Citation

See [CITATION.cff](CITATION.cff) for citation information.

## License

See [LICENSE](LICENSE) for software licensing information.

Acquired mathematical corpora and scholarly materials retain
their respective licenses and attribution requirements.

## AI Use

See [AI_USE.md](AI_USE.md) for information about
the use of artificial intelligence in this project.

---

Now, more than ever, we stand on the shoulders of giants.
