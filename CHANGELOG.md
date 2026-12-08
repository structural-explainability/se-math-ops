# Changelog

<!-- markdownlint-disable MD024 -->

All notable changes to this project will be documented in this file.

The format is based on **[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)**
and this project adheres to **[Semantic Versioning](https://semver.org/spec/v2.0.0.html)**.

---

## [Unreleased]

---

## [0.2.0] - 2026-12-08

### Added

- Mathlib (Lean 4) corpus pinned to revision `6ab08a03` (2026-12-07),
  including `Archive/` and `Counterexamples/`: 8,885 files, Apache-2.0.
- Archive acquisition: one upstream archive, a tracked pin list of every
  expected file (size, Git blob id), per-file verification and a
  `sha256sum`-compatible checksum file; `corpus pin` command.
- Lean 4 source scanner (modules, imports, scopes, declarations),
  header attribution, bibliography citations, theorem lists,
  import graph metrics and structural validation; `mathlib inventory`.
- Interactive Mathlib inventory page: library explorer, area import
  heatmap, modules many others depend on, import depth and longest
  chain, attribution timeline, well-known theorems, cited works.
- Shared page styling for observatory views.
- Mathlib verification procedure: tiers A (artifact check), B (kernel
  replay), C (source rebuild) and D (independent kernel), selected
  independently; tiers A and B run (`20261207T214500Z`); PowerShell runners with
  plan mode, preflight against the pin list, disk estimates, resumable
  steps, chained amendments and checksummed evidence (`lean/`); Lean
  axiom audit of every declaration, confirmed by `Lean.collectAxioms` on
  flagged declarations and a sample; declaration reference extraction,
  run on the verified artifacts (`20261208T002203Z`); `mathlib evidence`
  reads and checks the evidence without running Lean.
- Decisions D-011 to D-016.

- Independently executable Metamath structural-analysis CLI for reference
  frequencies, dependency-count distributions, co-occurrence, rare pairs,
  repeated dependency sets, section crossings and bounded graph traversal.
- Self-contained structural observatory with statement search, filters,
  direct and transitive neighborhoods, reverse references, analytical views,
  source evidence and preserved attribution.
- MO-009 exploratory research record, reproducible analytical outputs,
  input/artifact hashes, resource measurements and automated analysis/UI-script
  tests; existing acquisition and normalization interfaces remain unchanged.
- Separate MO-009A/B/C follow-up investigations of recurring constructions,
  compositional compatibility and identity under transformation, with
  reproducible evidence and standalone interactive comparison views.
  Coverage includes all 171 repeated-reference families, all 80 absent and
  418 infrequent pairs, and the `addcom`/`mulcom` foundational interfaces.
- MO-010B / R-5 exploratory Metamath–Mathlib correspondence investigation:
  five comparison cases covering commutativity, generalization, closure and
  complex-number constructions; separate dependency views preserve Metamath
  reference-table semantics and Lean type/value-reference semantics.
  Evidence retains mandatory disjoint-variable conditions, source excerpts,
  corpus revisions, contributor attribution and recorded artifact provenance.
- MO-009D positive controls: results set.mm documents about its own axioms
  (construction-justified, redundant and former axioms) are checked against
  the structural records, with contributor credit and verbatim quotes;
  `recoveries.md` frames the MO-009 follow-ups as recoveries of documented
  results, not discoveries.
- `metamath inventory` also writes `disjoint.jsonl`: the mandatory
  disjoint-variable (`$d`) pairs of each assertion. Existing derived files
  keep their bytes.
- MO-009D snapshot-v2 (`controls_disjoint.py`): the documented pairs
  compared with `$d` conditions; snapshot-v1 kept as recorded.
- MO-010A: Mathlib's deprecations collected from source (date,
  replacement, message, module header authors), and each deprecated
  alias checked against the declaration references.
- MO-010A replacements (`replacements.py`): replacements named in the
  `deprecated` attribute resolved and compared with the old declarations,
  read against Lean's `+typeChanged` marker.
- MO-010C (`two_libraries.py`): the 100-theorems list numbers that set.mm's
  comments and Mathlib's `docs/100.yaml` both name, and for each matched
  theorem the other listed theorems its proof reaches in each library;
  the Basel problem in detail, with credit and stated approaches.
- MO-010C focus (`focus.py`): for one matched theorem, the steps each
  source names, checked against the structure, with each step's credit;
  runs on Leibniz's series for π (#26) and e is transcendental (#67).
- MO-010C paths (`paths.py`): one shortest reference path from a proof to
  each listed theorem it reaches, in both libraries; run on #14 and #26.
- MO-010C named (`named.py`): which recorded references the sources' own
  text names, down (a proof citing its step) or up (a lemma naming what it
  is for), across both libraries and along the witness paths.
- MO-010C family (`family.py`): for each matched theorem, the part of the
  proof written for it (set.mm lemma family, Mathlib module) and its
  boundary, the references into the rest of the library.
- MO-010C variants (`variants.py`): other set.mm labels for each
  designated listed fact, by restatement or relating citation, and the
  reach they add. `variants_mathlib.py` runs the citation test on Mathlib
  docstrings.
- MO-010C shoulders (`shoulders.py`): who is credited across each matched
  proof's closure, from set.mm contribution notes and Mathlib module
  headers.
- MO-010C pairs (`pairs.py`): for pairs of listed theorems, whether and
  where a proof uses the other as a tool, in both libraries, with the
  source text.
- MO-010C views (`views.py`): a self-contained page with shoulders over
  time (share of each closure credited by date: set.mm contribution
  month, Mathlib module copyright year) and the reach matrix, each with a
  table view.
- MO-010C boundary view (`boundary.py`): each proof's own part and every
  reference out of it, both libraries side by side. Targets the text
  names, listed theorems and (for #26) the section 4 pairing are marked;
  the rest are counted by the source's own kind.
- MO-010C strips (`strips.py`): the Basel and Leibniz witness paths as
  strips, one cell per step, colored by library area (set.mm part,
  Mathlib module area), with steps named by the source text outlined.
- MO-010C tool pairs (`toolpairs.py`): section 12's four pairs on one
  chart, references from each proof's own part to its tool in each
  library, with designated declarations and other forms marked.
- Investigation scripts hash their own code with LF line endings, so the
  recorded `code_sha256` is the same on every checkout. MO-009's
  `file-hashes.json` now uses the same rule (correction noted in its
  `execution.md`).

### Changed

- Ruff and pytest settings moved from `pyproject.toml` to the shared
  `.ruff.toml` and `.pytest.toml`, with se-math-ops additions marked CUSTOM.
  Ruff now skips corpus, freezes and recorded runs entirely, and never
  reformats investigation scripts, whose bytes recorded runs hash.
- The bibliography now lives in this repository: `bibliography/` holds the
  curated and contributed BibTeX files and the keyword vocabulary, and
  `docs/en/bibliography/` holds the views generated by `se-bibliography`
  (command in the release procedure). Previously a separate
  repository, `se-bibliography-math-ops`.
- Curated references added: the Metamath book (Megill and Wheeler),
  Wiedijk's *The Seventeen Provers of the World* and "Formalizing 100
  Theorems", dependency extraction for Coq and Mizar (Alama, Mamane and
  Urban), and LeanDojo (Yang et al.); new keywords listed in
  `references-keywords.md`.
- Methodology: observation, reading and finding kept apart; how to read
  reference graphs (closure, reach and use, witness paths, boundary,
  kernel-level references); prior work on comparing formal libraries.
- Release procedure: `scripts/replay_records.py` runs every recorded
  command and separates hash-only drift from changed results; formatting
  comes before replay.
- Documentation site: a light/dark toggle. Observatory pages (the corpus
  inventories and the MO-010C views) follow it, through one shared script
  in `visualization/common.py`; outside the site they follow the system
  setting. MO-010C page code changed, so its runs were regenerated:
  recorded results are unchanged, and code hashes and pages are updated.
- The archive acquisition test builds its tarball with a fixed gzip
  mtime, so it no longer fails when two builds fall in different seconds.
- MO-010C's shared `Graph` assigns ids in sorted order, so witness paths
  and boundary lists no longer depend on Python's string hashing. Recorded
  results are unchanged; code and input hashes are updated.
- Browser validation resolves the repository dynamically, uses system-temp
  scratch by default and accepts external locations as parameters. Public
  execution records normalize local paths; original local evidence is retained
  privately with a separate sanitization record.
- `observatory build` builds every view with data; `--corpus` selects one.
- `corpus plan` summarizes versions with many files (`--files` lists all).

### Research Status

- Mathlib acquired, verified and inventoried from source text.
  Tier B replayed `Mathlib`, `Archive` and `Counterexamples` through
  Lean's kernel; all passed. The axiom audit covered 608,072
  declarations: no `sorryAx`, no axioms declared in Mathlib, and outside
  `propext`, `Classical.choice` and `Quot.sound` only `lcProof`, in 42
  definitions (no theorems).

- MO-009 analyzes 48,595 Metamath proofs and 1,576,573 recorded reference-table
  edges. Findings distinguish structural observations from mathematical
  interpretations; normalized data does not recover executed reference
  sequences or occurrence counts. No proof verification or mechanism-equivalence
  claim. Browser rendering validation remains outstanding.

- MO-009D recovers all 24 documented construction pairs and the
  dependence of the three former axioms (Schmidt, Fenton). With `$d`
  conditions (snapshot-v2), all 22 documented redundancy pairs agree with
  their source comments, including `ax13`'s derivation through the
  weakened `ax13v`. Former-axiom status needs an earlier snapshot.

- Mathlib declaration references extracted for 608,072 declarations
  (10,135,259 type and 16,655,498 value reference edges) from the same
  compiled library that tier B replayed.

- MO-010A: 6,407 dated deprecations in Mathlib. All 4,761 deprecated
  aliases that name a replacement refer to it, and only to it, in the
  elaborated library. Of 1,032 replacements named in the attribute, 1,030
  resolve; comparing type references agrees with the contributors'
  `+typeChanged` marker for 921 of 997 pairs, and the rest show why.

- MO-010C: 69 theorems formalized in both libraries, matched by their own
  theorem lists. Basel's proofs reach the listed theorems their stated
  approaches suggest: polynomial roots in set.mm (Cauchy), integration and
  inner products in Mathlib (Fourier, Bernoulli polynomials). Leibniz's
  series for π is one route formalized twice: the four steps both sources
  name (alternating series, arctan series, Abel's theorem, continuity) are
  direct references in both libraries. Below the log series the routes
  part: set.mm reaches the mean value theorem, Mathlib the Fundamental
  Theorem of Calculus.
  The sources' own text names the top of an argument and rarely what lies
  below: 3,149 of 1,576,573 set.mm references and 11,487 of 18,059,039 in
  Mathlib modules are named by the referring declaration. The proof's own
  part, recovered from records, has Leibniz's stated steps on its boundary
  in both libraries; across the 69 theorems, 15 listed theorems are used
  directly at a proof's boundary. For e (#67), both proofs choose a large
  prime, set.mm through `prmunb` and Mathlib through its #11 declaration,
  so listed landmarks miss the shared step. Other forms of the
  designated labels add three reaches, one of them (#9 to the FTC) shared
  with Mathlib. In Mathlib, other forms are mostly derived from the listed
  declaration and add no reach. Across the 69 closures, 78 people are
  credited in set.mm (45 in every closure) and 247 Mathlib module authors
  (2 in every closure). In four pairs where one listed theorem is a tool
  for another, both libraries use the tool when they state the theorem
  in the same form (Heron, area of a circle) and not otherwise (Ptolemy,
  Taylor). By the dates the sources record, a median of 77% of a set.mm
  closure (78% of a Mathlib one, by module year) was in place before the
  theorem itself entered.

- MO-009A: the largest 14-proof family belongs to a 16-case construction;
  uniform endpoints and symmetry wrappers show where identical-reference
  grouping splits related mathematics. All 48 selected truth, equivalence
  transport and exclusive-or interfaces pass bounded Boolean checks;
  these checks are not Metamath proof verification.
- MO-009B/C: absent co-occurrence does not establish incompatibility;
  contextual constraints and a composable absent pair are documented.
  Current formula identity is distinguished from proof and foundational
  role; the historical addition-axiom transition still needs earlier sources.
- MO-010B / R-5: source-supported correspondence candidates distinguish
  generic commutativity assumptions from concrete instance constructions,
  and closure theorems from typed operation codomains. No cross-system
  formal equivalence or historical derivation is claimed. Complete
  elaborated Lean signatures remain an identified evidence gap.
- MO-009A/B/C and MO-010B: deterministic recomputation reproduces the saved
  evidence and HTML; 19 focused tests, scoped lint/type checks and 808
  headless-browser assertions passed. These checks cover the research
  instruments, not new formal proof verification.

---

## [0.1.0] - 2026-12-07

### Added

- Repository structure reconciled with SE conventions
  (manifest, citation, license, hooks, workflows, Zensical site).
- Versioned corpus registry (`configs/corpora.toml`) with Metamath set.mm
  pinned to revision `22572c1d` and planned entries for NaturalProofs,
  Mathlib, LeanDojo, Mizar and the Archive of Formal Proofs.
- Acquisition with dry-run plan, byte budget, size, upstream Git blob
  and SHA-256 checks, and a write-once acquisition manifest.
- Metamath structural parser, structural validation and source-local
  attribution extraction (credits, bibliography tags, cross-references).
- Corpus inventory and interactive Metamath observatory page built from
  acquired data.
- `se-math-ops` command-line interface and automated tests.
- Investigation, submission and review structure and JSON Schemas;
  INV-0001 (practice) and INV-0002 (attribution).
- Foundational documentation, prior-work orientation including
  credit to terramind-org/frontier, roadmap and decisions record.
- Scientific Record Preservation contract adopted from the SE pilot.

### Research Status

- Metamath set.mm acquired, verified and inventoried.
- No mechanism extraction, correspondence or composition implemented.
- No finalized research freezes.
- No verified findings.

---

## Notes on Versioning and Releases

- We use **SemVer**:
  - **MAJOR** - breaking changes
  - **MINOR** - backward-compatible
  - **PATCH** - fixes, documentation, tooling
- Versions are driven by git tags.
- Documentation deploys to GitHub Pages on pushes to `main`
  and can also be deployed manually.
- Scientific record finalization is independent of software releases.

### Planned Release Infrastructure

Once the release workflow is established:

- Push `vX.Y.Z` to start the release workflow.
- Each GitHub Release includes four attached assets:
  - Python wheel (`.whl`)
  - Source distribution (`.tar.gz`)
  - SPDX SBOM (`sbom.spdx.json`)
  - CycloneDX SBOM (`sbom.cdx.json`)
- PyPI receives the wheel and source distribution through Trusted Publishing.
  The publishing action generates and uploads a PEP 740 attestation for each
  distribution file by default.

## Release Procedure (Required)

Follow these steps exactly when creating a new release.

### Task 1. Update release metadata (manual edits)

1. Update `CITATION.cff`: change `version` and if provided, `date-released`
2. Update `CHANGELOG.md`: move from unreleased, add entry, update links
3. Update `pyproject.toml`: update `[tool.hatch.version] fallback-version`

### Task 2. Validate

Recommended. Update, validate,
lint Markdown (requires additional tooling),
update deps and check with zizmor.

```shell
uv self update

uvx cffconvert --validate

uvx gha-tools@latest autoupdate --pin=all --write .github/workflows
uvx zizmor@latest .github/ --fix
# 1 informational or suppressed are still okay
```

Required. First if using PowerShell, or individual commands.

```pwsh
./sit.ps1
```

Alternatively:

```shell
uv python install
uv lock --upgrade
uv sync
uv audit

# set up git hooks
uvx prek install --force
uvx prek update

# run git hooks
git add .
uvx prek run --all-files

# repeat if changes were made
git add .
uvx prek run --all-files

# run common chores
uv run ruff format .
uv run ruff check . --fix
uv run ty check
uv run python -m pytest
uv run python -m zensical build
```

Verify the acquired corpora and regenerate analytical artifacts.

```shell
uv run se-math-ops corpus verify metamath-set-mm
uv run se-math-ops corpus verify mathlib
uv run se-math-ops metamath inventory
uv run se-math-ops mathlib inventory
uv run se-math-ops observatory build
uvx --python 3.15 se-bibliography@latest build --input bibliography/references-curated.bib --output-dir docs/en/bibliography --public-base-url https://structural-explainability.github.io/se-math-ops/en/bibliography/
```

Confirm that recorded investigations reproduce.
Format and fix before this step (`ruff format`, `ruff check --fix`, the
prek hooks): a script edited after its run was recorded, formatting
included, changes the run's `code_sha256`.
One command runs every recorded command below, with UTF-8 output on every
platform, and labels each failing compare `hash-only` (results unchanged:
regenerate that run into its `runs/` folder and note it under Changed) or
`changed` (read the difference before re-recording anything).
It never starts a Lean run and never writes to a recorded run.

```shell
uv run python scripts/replay_records.py
```

The recorded commands, which it reads from this section:
MO-009 recomputes in memory and exits 1 on any difference; the next command
lists any file whose LF hash no longer matches `file-hashes.json`.
MO-009D (snapshots v1 and v2) writes to an ignored folder, then compares with the recorded evidence.

```shell
uv run python exploratory/investigations/mo-009-structural-analysis/reproduce.py
uv run python -c "import hashlib, json, pathlib, sys; m = json.load(open('exploratory/investigations/mo-009-structural-analysis/file-hashes.json')); bad = [p for p, e in m.items() if hashlib.sha256(pathlib.Path(p).read_bytes().replace(b'\r\n', b'\n')).hexdigest() != e['sha256']]; print(*bad, sep='\n'); sys.exit(bool(bad))"
uv run python exploratory/investigations/mo-009d-documented-results/controls.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/checks/mo-009d
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-009d/evidence.json', 'exploratory/investigations/mo-009d-documented-results/runs/snapshot-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-009d-documented-results/controls_disjoint.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/checks/mo-009d-v2
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-009d-v2/evidence.json', 'exploratory/investigations/mo-009d-documented-results/runs/snapshot-v2/evidence.json', shallow=False))"
```

Lean verification of Mathlib (Windows PowerShell or PowerShell 7).
Needed only after a change to the Mathlib snapshot or to `lean/`.
Tiers A and B took about 45 minutes in run `20261207T214500Z`.
The first command prints the plan; `-Execute` runs it.
See [docs/en/verification.md](docs/en/verification.md).

```pwsh
$mathlibWorkspace = Read-Host 'Path to the existing Mathlib workspace'
.\lean\Invoke-MathlibVerification.ps1 -Workspace $mathlibWorkspace
.\lean\Invoke-MathlibVerification.ps1 -Workspace $mathlibWorkspace -Execute
```

Declaration references, in the workspace that verification checked.
Extraction took under 3 minutes in run `20261208T002203Z`.

```pwsh
$mathlibWorkspace = Read-Host 'Path to the existing Mathlib workspace'
.\lean\Invoke-MathlibDependencies.ps1 -Workspace $mathlibWorkspace -VerificationRunId 20261207T214500Z
.\lean\Invoke-MathlibDependencies.ps1 -Workspace $mathlibWorkspace -VerificationRunId 20261207T214500Z -Execute
```

MO-010A and MO-010C read the references of run `20261208T002203Z`, write
to an ignored folder, then compare with the recorded evidence and rows.

```shell
uv run python exploratory/investigations/mo-010a-mathlib-deprecations/deprecations.py corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/checks/mo-010a corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl
uv run python -c "import filecmp, sys; d = 'exploratory/investigations/mo-010a-mathlib-deprecations/runs/snapshot-v1/'; sys.exit(not all(filecmp.cmp('corpus/derived/checks/mo-010a/' + n, d + n, shallow=False) for n in ('evidence.json', 'deprecations.jsonl')))"
uv run python exploratory/investigations/mo-010a-mathlib-deprecations/replacements.py exploratory/investigations/mo-010a-mathlib-deprecations/runs/snapshot-v1/deprecations.jsonl corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/checks/mo-010a-replacements
uv run python -c "import filecmp, sys; d = 'exploratory/investigations/mo-010a-mathlib-deprecations/runs/replacements-v1/'; sys.exit(not all(filecmp.cmp('corpus/derived/checks/mo-010a-replacements/' + n, d + n, shallow=False) for n in ('evidence.json', 'replacements.jsonl')))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/two_libraries.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl corpus/derived/checks/mo-010c
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/focus.py 26 corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json corpus/derived/checks/mo-010c-focus-26
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c-focus-26/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/focus-26-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/focus.py 67 corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json corpus/derived/checks/mo-010c-focus-67
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c-focus-67/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/focus-67-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/paths.py 14,26 corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json corpus/derived/checks/mo-010c-paths
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c-paths/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/paths-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/named.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json exploratory/investigations/mo-010c-basel-two-libraries/runs/paths-v1/evidence.json corpus/derived/checks/mo-010c-named
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c-named/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/named-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/family.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json corpus/derived/checks/mo-010c-family
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c-family/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/family-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/variants.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json corpus/derived/checks/mo-010c-variants
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c-variants/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/variants-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/variants_mathlib.py corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json corpus/derived/checks/mo-010c-variants-mathlib
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c-variants-mathlib/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/variants-mathlib-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/shoulders.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json corpus/derived/checks/mo-010c-shoulders
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c-shoulders/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/shoulders-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/pairs.py 95:55,57:94,35:64,9:15 corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs corpus/derived/checks/mo-010c-pairs
uv run python -c "import filecmp, sys; sys.exit(not filecmp.cmp('corpus/derived/checks/mo-010c-pairs/evidence.json', 'exploratory/investigations/mo-010c-basel-two-libraries/runs/pairs-v1/evidence.json', shallow=False))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/views.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json corpus/derived/checks/mo-010c-views
uv run python -c "import filecmp, sys; sys.exit(not all(filecmp.cmp(f'corpus/derived/checks/mo-010c-views/{n}', f'exploratory/investigations/mo-010c-basel-two-libraries/runs/views-v1/{n}', shallow=False) for n in ('evidence.json', 'views.html')))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/boundary.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 corpus/raw/mathlib/2026-12-07-6ab08a03 corpus/derived/mathlib/2026-12-07-6ab08a03/dependencies/20261208T002203Z/references/dependencies.jsonl exploratory/investigations/mo-010c-basel-two-libraries/runs corpus/derived/checks/mo-010c-boundary
uv run python -c "import filecmp, sys; sys.exit(not all(filecmp.cmp(f'corpus/derived/checks/mo-010c-boundary/{n}', f'exploratory/investigations/mo-010c-basel-two-libraries/runs/boundary-v1/{n}', shallow=False) for n in ('evidence.json', 'boundary.html')))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/strips.py corpus/derived/metamath-set-mm/2026-12-07-22572c1d corpus/derived/mathlib/2026-12-07-6ab08a03 exploratory/investigations/mo-010c-basel-two-libraries/runs corpus/derived/checks/mo-010c-strips
uv run python -c "import filecmp, sys; sys.exit(not all(filecmp.cmp(f'corpus/derived/checks/mo-010c-strips/{n}', f'exploratory/investigations/mo-010c-basel-two-libraries/runs/strips-v1/{n}', shallow=False) for n in ('evidence.json', 'strips.html')))"
uv run python exploratory/investigations/mo-010c-basel-two-libraries/toolpairs.py exploratory/investigations/mo-010c-basel-two-libraries/runs corpus/derived/checks/mo-010c-toolpairs
uv run python -c "import filecmp, sys; sys.exit(not all(filecmp.cmp(f'corpus/derived/checks/mo-010c-toolpairs/{n}', f'exploratory/investigations/mo-010c-basel-two-libraries/runs/toolpairs-v1/{n}', shallow=False) for n in ('evidence.json', 'toolpairs.html')))"
```

Check the latest recorded Lean evidence (runs no Lean), then lint and build.

```shell
uv run se-math-ops mathlib evidence

npx markdownlint-cli2 --fix

uv run python -m zensical build
```

Review generated artifacts and confirm that large corpus files
and intermediate analytical data are excluded from Git.

No further edits.
Run `./sit.ps1` last so it stages every change, including release metadata.
If its hooks change any file under `exploratory/`, run
`uv run python scripts/replay_records.py` again before committing.

```pwsh
./sit.ps1
```

Final prep.

```shell
uv run python -c "import shutil; from pathlib import Path; shutil.rmtree(Path('dist'), ignore_errors=True)"

uv build
uvx twine check dist/*
```

### Task 3. Commit, push, tag

```shell
git add .
git commit -m "Prepare X.Y.Z"
git push -u origin main
```

Verify actions run on GitHub. After success:

```shell
git tag vX.Y.Z -m "X.Y.Z"
git push origin vX.Y.Z
```

## Only As Needed (delete a tag)

```shell
git tag -d vX.Y.Z
git push origin :refs/tags/vX.Y.Z
```

And delete the associated GitHub Release if available.

## Links

[Unreleased]: https://github.com/structural-explainability/se-math-ops/compare/v0.2.0...HEAD
[0.2.0]: https://github.com/structural-explainability/se-math-ops/releases/tag/v0.2.0
[0.1.0]: https://github.com/structural-explainability/se-math-ops/releases/tag/v0.1.0

<!-- markdownlint-enable MD024 -->
