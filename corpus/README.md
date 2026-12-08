# Corpus

| Folder | Contents | Tracked |
| --- | --- | --- |
| `manifests/` | Acquisition manifests: revision, URLs, sizes, SHA-256, Git blob ids, retrieval time; pin lists (`*.pins.tsv`) and checksum files (`*.sha256`) for archive versions | Yes |
| `raw/` | Original bytes as acquired | No |
| `normalized/` | Normalized interchange (reserved) | No |
| `derived/` | Inventories and analytical artifacts | No |

Recreate everything from `configs/corpora.toml`:

```shell
uv run se-math-ops corpus plan metamath-set-mm
uv run se-math-ops corpus acquire metamath-set-mm
uv run se-math-ops corpus verify metamath-set-mm
uv run se-math-ops metamath inventory

uv run se-math-ops corpus plan mathlib
uv run se-math-ops corpus acquire mathlib
uv run se-math-ops corpus verify mathlib
uv run se-math-ops mathlib inventory
```

`corpus pin <id>` creates the pin list of a new archive version from the
upstream Git tree (one GitHub API request). It refuses to change an
existing pin list. Checksum files work with standard tools:

```shell
cd corpus/raw/mathlib/2026-12-07-6ab08a03
sha256sum -c ../../../manifests/mathlib/2026-12-07-6ab08a03.sha256
```

Never edit files in `raw/`. Never edit a manifest by hand.
