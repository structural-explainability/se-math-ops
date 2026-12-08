# Bibliography

The sources of the Math Ops bibliography. Views of the curated collection:
[Bibliography](https://structural-explainability.github.io/se-math-ops/en/bibliography/).

## Contributing

Contributions to the exploration of relevant scholarship
are welcome.

Students, researchers, and other interested contributors
may propose publications through pull requests to
[Contributed References](references-contributed.bib).

Contributions should identify the publication and briefly
explain its relevance to Math Ops.

Contributed references are maintained separately from
the canonical, curated bibliography.

Acceptance of a contributed reference does not imply
inclusion in the curated bibliography.

Selected contributions may subsequently be incorporated
into `references-curated.bib` following editorial review.

### Adding a Reference

1. Fork this repository on GitHub and clone the fork.
2. Open `references-contributed.bib`. Edit only this file.
3. Add the entry under the section heading where it fits best.
4. Use a citation key that does not already appear in
   `references-curated.bib` or `references-contributed.bib`.
5. Choose keywords from [references-keywords.md](references-keywords.md).
6. Explain the relevance to Math Ops in the `annote` field.
7. Leave out any information that is not known. Do not guess.

Use this pattern, replacing each value:

```bibtex
@article{lastname2026word,
  author   = {Lastname, Firstname},
  title    = {Title of the Publication},
  journal  = {Name of the Journal},
  year     = {2026},
  url      = {https://example.org/publication},
  keywords = {domain:number-theory, topic:decomposition},
  annote   = {Why this publication is relevant to Math Ops.}
}
```

## Validation

Install [uv](https://docs.astral.sh/uv/getting-started/installation/),
open a terminal in the repository folder, and run:

```shell
uvx --python 3.15 se-bibliography@latest validate --input bibliography/references-contributed.bib
```

A successful check reports the number of records and
`structural checks passed`.
If a problem is reported, correct it and run the command again.

This check covers only the contributed file.
It does not compare citation keys with `references-curated.bib`
or confirm that the publication details are correct.

## Submitting

Commit the change, push it to the fork,
and open a pull request against the `main` branch.
