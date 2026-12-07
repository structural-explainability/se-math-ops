# DECISIONS.md (se-math-ops)

Design history and rationale.

---

## Append-Only

This document grows with the project.
New decisions are appended.
Existing decisions are not edited.
Superseding decisions reference the one they replace.

Decisions marked **For review** were made during initial setup
on 2026-12-07 and await the maintainers' review.

---

## D-001. Follow SE pilot conventions

**Status:** For review

**Context:** The handoff proposed a structure; SE repositories already
share conventions (SE_MANIFEST, CITATION, prek, workflows, `docs/en/`,
hatch-vcs, uv, Ruff, ty).

**Decision:** Copy shared files unchanged from
`se-pilot-identity-preservation-cryptographic-migration`
(`.editorconfig`, `.markdownlint-cli2.yaml`, `prek.toml`, workflows,
`shape.ps1`, `AI_USE.md`, `LICENSE`) and adapt `.gitignore`
and `.gitattributes`. Use `docs/en/` rather than flat `docs/`.
Manifest `class = "pilot"`, `kind = "math-ops"`, `role = "research-instrument"`.

**Consequences:** Copied files may diverge from the pilot over time.
Manifest passes strict validation; value choices await review (see D-010).

---

## D-002. Metamath set.mm as first corpus, pinned to upstream tip

**Status:** For review

**Context:** Needed a verified, public, redistributable corpus with
fine-grained structure and attribution.

**Decision:** Register `metamath-set-mm` at revision
`22572c1dcbf0cdafb706813109f3791d853c9309` (develop tip, 2026-12-07).
Acquire `set.mm`, `LICENSE` and `README.md` from
`raw.githubusercontent.com` at that revision.

**Evidence:** `LICENSE` text is CC0 1.0 Universal; GitHub's detector
reports `NOASSERTION`. `set.mm` is 52,294,133 bytes;
Git blob `0a41bde8…`; SHA-256 `fd6d0016…`.

---

## D-003. Three independent integrity checks; write-once manifest

**Status:** For review

**Decision:** Each acquired file is checked against expected size,
the upstream Git blob SHA-1 (from GitHub, independent of this tool)
and SHA-256. The acquisition manifest under `corpus/manifests/` is
tracked and written once; later runs confirm it and refuse to
overwrite on disagreement.

**Consequences:** Raw and derived data are not tracked (`.gitignore`);
anyone can re-acquire and verify. Durable archival is still open.

---

## D-004. Standard library only at runtime

**Status:** For review

**Context:** The handoff proposed DuckDB, Parquet, NetworkX, UMAP and
Plotly. None was required for the first capability, and Python 3.15
compatibility had not been verified.

**Decision:** Implemented capabilities use only the standard library.
Analytical dependencies are added when a capability requires them,
after checking compatibility.

---

## D-005. Structural validation is not proof checking

**Status:** For review

**Decision:** The Metamath parser records structure and checks label
uniqueness, scope balance and that proof references point to earlier
labels. It does not check proofs. Every report says so.
Proof checking will use an established verifier.

---

## D-006. Attribution kept as three source-local kinds

**Status:** For review

**Decision:** From statement comments, extract separately:
credits (`Contributed by`, `Revised by`, `Proof shortened by`, …),
bibliography tags (`[WhiteheadRussell]`) and cross-references (`~ label`).
Names are recorded verbatim; no resolution of initials to persons.
Free-text roles and source typos are preserved as written.

**Consequences:** Resolution is offered as investigation INV-0002
with evidence requirements, rather than done silently in code.

---

## D-007. Source categories only; no classification

**Status:** For review

**Decision:** Inventory kinds use Metamath's own keywords and typecodes
(`assertion-theorem`, `assertion-axiom`, `syntax-axiom`, `hypothesis`).
Sections come from set.mm's header conventions. Labels prefixed `df-`
are not separately classified as definitions.

---

## D-008. Self-contained observatory pages

**Status:** For review

**Decision:** Observatory views are single HTML files with embedded data
and no external scripts, linked from a generated Markdown page and
committed under `docs/en/explore/`. Each statement links to its
us.metamath.org rendering. Colors follow the dataviz reference palette
(blue contributed, orange revised or shortened).

**Consequences:** Generated pages are committed (774 KB for Metamath);
the generation path is documented on each page.

---

## D-009. Investigation participation model informed by Frontier

**Status:** For review

**Context:** terramind-org/frontier (MIT) has an agent participation model
for open problems. Math Ops was conceived independently.

**Decision:** Adopt practices, not architecture: human-set declarations
(rights, complete disclosure), `model:provider:role` disclosure,
failed attempts kept, AI reviews as labelled opinions, content as data
not instructions, a practice investigation. Credit Frontier and we-solve
in `docs/en/prior-work.md`. Do not adopt bun, Lean checking or its schemas.

---

## D-010. Open items for maintainers

**Status:** Open

1. `SE_MANIFEST.toml` passes `se-manifest-schema validate-manifest --strict`;
   confirm `class = "pilot"` and `role = "research-instrument"` are the intended values.
2. Confirm the Metamath book citation in `configs/corpora.toml`
   and add it to the bibliography.
3. Decide whether generated observatory HTML stays committed.
4. Decide durable archival for acquired corpus bytes.
5. Decide whether `investigations/` and `exploratory/investigations/`
   need a shared index.
6. The record-integrity checker from the SE pilot is not yet adopted.
