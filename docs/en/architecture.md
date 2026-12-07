# Architecture

## Pipeline

```mermaid
flowchart LR
    A["Acquire<br>pinned, hashed"] --> B["Normalize<br>statements, proofs"]
    B --> C["Extract<br>candidate mechanisms"]
    C --> D["Explore<br>correspondence"]
    D --> E["Decompose and<br>recompose"]
    E --> F["Evaluate<br>consequences"]
    F --> G["Preserve<br>evidence, attribution"]
    E -. verified compositions .-> C
```

| Stage | Package | Status |
| --- | --- | --- |
| Acquire and preserve | `acquisition` | **Implemented** (registry, plan, acquire, verify, manifest) |
| Normalize | `normalization` | **Implemented** for Metamath |
| Extract candidate mechanisms | `extraction` | Proposed |
| Represent mechanisms | `representation` | Proposed |
| Correspondence | `correspondence` | Proposed |
| Decomposition | `decomposition` | Proposed |
| Composition | `composition` | Proposed |
| Exploration | `exploration` | Partial: corpus inventory implemented |
| Verification | `verification` | Partial: structural checks; proof checking delegated |
| Visualization | `visualization` | Partial: Metamath inventory view |
| Provenance | `provenance` | Partial: source-local credits, tags, cross-references |
| Investigators | `investigators` | Proposed |
| Experiments | `experiments` | Proposed |

Each unimplemented package contains only a docstring stating its status.

## Data Layout

| Location | Contents | Tracked in Git |
| --- | --- | --- |
| `configs/corpora.toml` | Versioned corpus registry | Yes |
| `corpus/manifests/` | Acquisition manifests (hashes, retrieval time) | Yes |
| `corpus/raw/` | Original bytes as acquired | No (re-acquire) |
| `corpus/normalized/` | Normalized interchange (reserved) | No |
| `corpus/derived/` | Inventories and analytical artifacts | No (regenerate) |
| `docs/en/explore/` | Generated observatory pages | Yes |
| `schemas/` | JSON Schemas for investigations, submissions, reviews | Yes |
| `investigations/` | Independently executable investigations | Yes |
| `exploratory/` | Exploratory working records | Yes |
| `freezes/` and siblings | Formal scientific records | Yes, immutable |

Large corpora are not committed.
They are reproducible from the registry and verified against manifests.
Durable archival of acquired bytes (for example, Zenodo deposits
of CC0 corpora) is proposed.

## Identity of Evidence

A corpus version is identified by its upstream revision.
Each file is checked three ways:

1. Expected size from the registry.
2. Upstream Git blob id from the registry (independent of this tool).
3. SHA-256 recorded in the acquisition manifest at first retrieval.

The manifest is written once and later runs confirm it rather than replace it.

## Technology

| Need | Choice | Status |
| --- | --- | --- |
| Python | 3.15, managed by uv | In use |
| Interchange | TOML configuration; JSON and JSONL data | In use |
| Runtime dependencies | Standard library only | In use |
| Analytics at scale | Parquet, DuckDB | Proposed; adopt when needed, after checking 3.15 compatibility |
| Graph analysis | NetworkX | Proposed |
| Projections | PCA, UMAP | Proposed |
| Interactive views | Self-contained HTML and SVG | In use |
| Documentation | Zensical | In use |
| Quality | Ruff, ty, pytest, prek | In use |

Formal verification systems may use separately managed environments.
