"""Module import graph of a Lean library, computed from source imports.

Edges point from an importing module to the module it imports. Only
modules present in the scanned snapshot are nodes; imports of other
packages (for example ``Batteries`` or ``Aesop``) are counted separately
as external.
"""

from collections import Counter
from dataclasses import dataclass, field

from se_math_ops.normalization.lean import LeanFile


@dataclass
class ImportGraph:
    """Internal import edges and derived structure."""

    nodes: list[str]
    imports: dict[str, list[str]]
    importers: dict[str, list[str]]
    external: Counter[str] = field(default_factory=Counter)
    unresolved: dict[str, list[str]] = field(default_factory=dict)
    order: list[str] = field(default_factory=list)
    cyclic: list[str] = field(default_factory=list)

    @property
    def edges(self) -> int:
        """Return the number of internal import edges."""
        return sum(len(v) for v in self.imports.values())


def build(files: dict[str, LeanFile], internal_roots: tuple[str, ...]) -> ImportGraph:
    """Build the import graph and a topological order.

    Args:
        files: Scanned files keyed by module name.
        internal_roots: Top-level module namespaces of the snapshot
            (``Mathlib``, ``Archive``, ...); imports under them that are
            missing from the snapshot are reported as unresolved.
    """
    nodes = sorted(files)
    imports: dict[str, list[str]] = {m: [] for m in nodes}
    importers: dict[str, list[str]] = {m: [] for m in nodes}
    external: Counter[str] = Counter()
    unresolved: dict[str, list[str]] = {}
    for module in nodes:
        seen: set[str] = set()
        for imp in files[module].imports:
            target = imp.module
            if target in seen:
                continue
            seen.add(target)
            if target in files:
                imports[module].append(target)
                importers[target].append(module)
            elif target.split(".", 1)[0] in internal_roots:
                unresolved.setdefault(module, []).append(target)
            else:
                external[target.split(".", 1)[0]] += 1
    graph = ImportGraph(nodes, imports, importers, external, unresolved)
    indegree = {m: len(imports[m]) for m in nodes}
    ready = [m for m in nodes if indegree[m] == 0]
    order: list[str] = []
    while ready:
        module = ready.pop()
        order.append(module)
        for dependent in importers[module]:
            indegree[dependent] -= 1
            if indegree[dependent] == 0:
                ready.append(dependent)
    graph.order = order
    placed = set(order)
    graph.cyclic = [m for m in nodes if m not in placed]
    return graph


@dataclass(frozen=True)
class GraphMetrics:
    """Per-module structural measures (acyclic graphs only)."""

    transitive_imports: dict[str, int]
    transitive_importers: dict[str, int]
    depth: dict[str, int]
    longest_chain: list[str]


def metrics(
    graph: ImportGraph, chain_excludes: frozenset[str] = frozenset()
) -> GraphMetrics:
    """Compute transitive import counts, depth and a longest import chain.

    Depth is the length of the longest import path from a module down to a
    module with no internal imports (depth 0).

    Args:
        graph: An acyclic import graph.
        chain_excludes: Modules not to start the longest chain from (for
            example aggregator modules that import a whole library).

    Raises:
        ValueError: If the graph has a cycle.
    """
    if graph.cyclic:
        msg = f"Import graph has a cycle among {len(graph.cyclic)} modules."
        raise ValueError(msg)
    index = {m: i for i, m in enumerate(graph.order)}
    below: dict[str, int] = {}
    depth: dict[str, int] = {}
    parent: dict[str, str | None] = {}
    for module in graph.order:
        bits = 0
        best, via = -1, None
        for target in graph.imports[module]:
            bits |= below[target] | (1 << index[target])
            if depth[target] > best:
                best, via = depth[target], target
        below[module] = bits
        depth[module] = best + 1
        parent[module] = via
    above: dict[str, int] = {}
    for module in reversed(graph.order):
        bits = 0
        for dependent in graph.importers[module]:
            bits |= above[dependent] | (1 << index[dependent])
        above[module] = bits
    starts = [m for m in graph.order if m not in chain_excludes]
    deepest = max(starts, key=lambda m: (depth[m], m)) if starts else None
    chain: list[str] = []
    while deepest is not None:
        chain.append(deepest)
        deepest = parent[deepest]
    return GraphMetrics(
        transitive_imports={m: below[m].bit_count() for m in graph.order},
        transitive_importers={m: above[m].bit_count() for m in graph.order},
        depth=depth,
        longest_chain=chain,
    )
