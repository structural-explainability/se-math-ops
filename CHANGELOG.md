# Changelog

<!-- markdownlint-disable MD024 -->

All notable changes to this project will be documented in this file.

The format is based on **[Keep a Changelog](https://keepachangelog.com/en/1.1.0/)**
and this project adheres to **[Semantic Versioning](https://semver.org/spec/v2.0.0.html)**.

---

## [Unreleased]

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

1. Update `CITATION.cff`: change `version` and `date-released`
2. Update `CHANGELOG.md`: move from unreleased, add entry, update links
3. Update `pyproject.toml`: update `[tool.hatch.version] fallback-version`

### Task 2. Validate

Recommended. Cleanup, update, validate,
lint Markdown (requires additional tooling),
update deps and check with zizmor.

```shell
uvx pup-clean@latest
uvx pup-clean@latest --delete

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

Verify the acquired corpus and regenerate analytical artifacts.

```shell
uv run se-math-ops corpus verify metamath-set-mm
uv run se-math-ops metamath inventory
uv run se-math-ops observatory build

npx markdownlint-cli2 --fix

uv run python -m zensical build
```

Review generated artifacts and confirm that large corpus files
and intermediate analytical data are excluded from Git.

No further edits.
Run `./sit.ps1` last so it stages every change, including release metadata.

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

<!-- Activate release comparison links after the initial release. -->

<!--
[Unreleased]: https://github.com/structural-explainability/se-math-ops/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/structural-explainability/se-math-ops/releases/tag/v0.1.0
-->

<!-- markdownlint-enable MD024 -->
