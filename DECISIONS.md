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

---

## D-011. Mathlib as the second corpus

**Status:** For review

**Context:** ROADMAP item 5 named Mathlib, then NaturalProofs.
Mathlib is Apache-2.0 (verified against the `LICENSE` file at the pinned
revision and every file header). Its source is text with explicit
imports and per-file author headers.

**Decision:** Register `mathlib` at revision `6ab08a03` (tip of `master`
on 2026-12-07) and include `Archive/` and `Counterexamples/` from the same
repository. Many of Freek Wiedijk's 100 theorems are formalized in
`Archive/`; without it, 14 of 81 entries naming a declaration could not
be traced to source.

**Consequences:** 8,885 pinned files (103 MB). The first acquisition of
this version, made minutes earlier without `Archive/`, was discarded
before any commit, and the version was re-pinned and re-acquired.

---

## D-012. Archive acquisition with per-file pins

**Status:** For review

**Context:** Mathlib has about 8,900 files. Downloading each would mean
thousands of requests. GitHub archives are convenient but not
guaranteed byte-stable.

**Decision:** A version may declare one `archive` plus `pins`: a tracked
list of every expected file with its size and upstream Git blob id,
generated once from the GitHub tree at the pinned revision
(`corpus pin`, one API request). Acquisition streams the archive under
the byte budget, extracts only pinned paths, and verifies every file
against its pin. Per-file SHA-256 digests go once into a
`sha256sum`-compatible checksum file; the manifest records the SHA-256 of
the pin list and of the checksum file, and the archive's bytes and
SHA-256 as observed. Manifests are marked `-text` in `.gitattributes`.

**Consequences:** Integrity does not depend on archive stability.
Existing file-mode versions (set.mm) are unchanged. Two archive downloads
on 2026-12-07 produced identical bytes (SHA-256 `6b0b879d…`).

---

## D-013. Lean read as source text, not elaborated

**Status:** For review

**Decision:** The Lean adapter blanks comments and strings, then reads
`module` headers, imports, `namespace`/`section`/`end` scopes (one scope
per name component, as Lean does) and declarations introduced by a
keyword. It does not run Lean.

**Consequences:**

- Declaration counts are lower bounds. Names generated by attributes
  (`@[to_additive]`, `@[simps]`) are invisible; for example the triangle
  inequality entry `norm_add_le` is generated and not located.
- `Nat` (entry 74 of the 100 list) is defined in Lean core, outside the
  snapshot, and is reported as not located.
- `sorry` tokens in code are reported, not treated as unfinished proofs:
  all 11 found (5 files) are quoted syntax, a constructor name or
  `#check` examples.
- 110 header-less files are `deprecated_module` stubs and are
  reported separately.
- Checking with the pinned toolchain is proposed (`configs/verifiers.toml`).

---

## D-014. Mathlib observatory choices

**Status:** For review

**Decision:**

- Areas are Mathlib's top-level directories, shown as Mathlib's own
  organization. `Archive` and `Counterexamples` are separate areas.
- "Modules many others depend on" counts transitive importers. It is
  labeled a structural position, not importance.
- Tooling directories (`Tactic`, `Lean`, `Util`, `Deprecated`,
  `Testing`) are hidden by default in that table and ranked last in
  directory summaries, because linters are imported by nearly every file.
  Readers can show them; the area heatmap includes them on request.
- The longest import chain starts below the aggregator modules
  (`Mathlib`, `Archive`, `Counterexamples`).
- Links point to the exact file and line at the pinned revision on
  GitHub, not to the documentation site, which tracks the latest
  version.

---

## D-015. Open items from the Mathlib work

**Status:** Open

1. The page lists original authors from file headers. Git history
   would credit later contributors too; decide whether to mine it
   (local, from a clone at the pinned revision).
2. Decide whether to run the pinned Lean toolchain locally to check the
   snapshot and to see generated declarations.
3. `configs/corpora.toml` cites the CPP 2020 mathlib paper;
   verify and add it to the bibliography.
4. The generated Mathlib page is about 1.1 MB; decide together with
   D-010 item 3 whether generated pages stay committed.

---

## D-016. Mathlib verification tiers

**Status:** Approved direction (2026-12-07). Tiers A and B ran on
2026-12-07 (run `20261207T214500Z`), and dependency extraction on the same
artifacts (run `20261208T002203Z`); tiers C and D are prepared.

**Decision:**

- Verification uses Mathlib's own tooling in four independently
  selectable tiers: A artifact-check (Mathlib cache, Lake status,
  `mk_all`, `lake lint`, axiom audit), B kernel-replay
  (`leanchecker --fresh`), C source-rebuild (separate clone, no cache),
  D independent-kernel (`lean4export` and `nanoda`).
- Default: A and B. Alternative: A only. C and D are optional.
- Every step record and manifest names its tier and step kind
  (`cached-status`, `executed-check`, `kernel-replay`, ...). Tier A is
  never described as kernel-checked; `kernel_replayed` is true only when
  tier B succeeded, and `se-math-ops mathlib evidence` checks this.
- Axioms are audited for every declaration by a memoized walk over the
  loaded bodies. `Lean.collectAxioms` confirms every flagged declaration
  and a uniform sample (one in 250). Anything outside
  `propext`, `Classical.choice`, `Quot.sound` is listed, including
  `Lean.trustCompiler`, which Mathlib's nanoda job permits.
- Declaration-level references are extracted by a separate runner that
  does not depend on verification.
- Lean runs under elan, outside uv, in workspaces outside this
  repository. PowerShell runners (5.1 and 7) start it; Python only reads
  the evidence. Linux commands are documented.
- Runs are resumable by run id, bound to their inputs (`run.json`), and
  record commands, executables, logs, SHA-256 checksums, timings,
  sampled peak memory and disk use. A preflight compares the clone with
  the tracked pin list and checks free disk space against estimates.

**Consequences:**

- Resolves D-015 item 2 as a procedure; running it needs authorization.
- The workspace must be a Git clone (Lake and the cache tool use Git);
  the Math Ops repository itself runs no Git.
- Tiers A and B have measured resource figures; C and D keep estimates.
- `lcProof` stays outside the expected axioms (decided 2026-12-07). Run
  `20261207T214500Z` found it in 42 definitions and no theorems, and
  reports them as tier A findings.
- See `docs/en/verification.md`.
