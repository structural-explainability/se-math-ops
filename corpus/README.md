# Corpus

| Folder | Contents | Tracked |
| --- | --- | --- |
| `manifests/` | Acquisition manifests: revision, URLs, sizes, SHA-256, Git blob ids, retrieval time | Yes |
| `raw/` | Original bytes as acquired | No |
| `normalized/` | Normalized interchange (reserved) | No |
| `derived/` | Inventories and analytical artifacts | No |

Recreate everything from `configs/corpora.toml`:

```shell
uv run se-math-ops corpus plan metamath-set-mm
uv run se-math-ops corpus acquire metamath-set-mm
uv run se-math-ops corpus verify metamath-set-mm
uv run se-math-ops metamath inventory
```

Never edit files in `raw/`. Never edit a manifest by hand.
