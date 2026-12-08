"""Explore recorded dependency graphs without interpreting proof execution.

Run independently with ``uv run --no-sync python -m
se_math_ops.exploration.structural --help``. No acquisition or registry writes.
"""

import argparse
from collections import Counter, defaultdict, deque
import hashlib
from itertools import combinations
import json
from pathlib import Path
from statistics import median
import time
import tomllib


def digest(path: Path) -> str:
    """Hash a file without materializing its bytes."""
    with path.open('rb') as handle:
        return hashlib.file_digest(handle, 'sha256').hexdigest()


class Graph:
    """A single corpus snapshot; edges retain their adapter-defined meaning."""

    def __init__(self, records: list[dict]) -> None:
        """Index records and validate unique, resolvable identifiers."""
        self.records = {r['label']: r for r in records}
        if len(self.records) != len(records):
            raise ValueError('Duplicate statement labels')
        self.deps = {
            r['label']: tuple(sorted(set(r['proof_references']))) for r in records
        }
        self.users: dict[str, list[str]] = {label: [] for label in self.records}
        for label, refs in self.deps.items():
            for ref in refs:
                if ref not in self.records:
                    raise ValueError(f'Unresolved reference: {label} -> {ref}')
                self.users[ref].append(label)
        for users in self.users.values():
            users.sort()

    def traverse(
        self, label: str, *, reverse: bool = False, limit: int = 10000
    ) -> dict:
        """Return bounded BFS distances and an explicit truncation flag."""
        if label not in self.records:
            raise ValueError(f'Unknown label: {label}')
        if limit < 1:
            raise ValueError('Traversal limit must be positive')
        edges = self.users if reverse else self.deps
        distances = {label: 0}
        queue = deque([label])
        truncated = False
        while queue:
            current = queue.popleft()
            for ref in edges[current]:
                if ref in distances:
                    continue
                if len(distances) - 1 >= limit:
                    truncated = True
                    continue
                distances[ref] = distances[current] + 1
                queue.append(ref)
        del distances[label]
        return {'distances': distances, 'truncated': truncated, 'limit': limit}


def analyze(graph: Graph, *, vocabulary: int = 100, top: int = 100) -> dict:
    """Compute exact marginals, bounded-vocabulary pairs and labeled stars.

    Pair support counts distinct proofs, including proofs with large reference
    tables. The vocabulary bounds quadratic work; no proof is silently dropped.
    """
    if not 2 <= vocabulary <= 300 or top < 1:
        raise ValueError('Vocabulary must be 2..300 and top must be positive')
    proofs = sorted(k for k, r in graph.records.items() if r['keyword'] == 'p')
    counts = Counter({k: len(v) for k, v in graph.users.items()})
    ranked = sorted(graph.records, key=lambda k: (-counts[k], k))
    assertions = [
        k
        for k in ranked
        if graph.records[k]['typecode'] == '|-'
        and graph.records[k]['keyword'] in {'a', 'p'}
    ]
    vocab = set(assertions[:vocabulary])
    pairs: Counter[tuple[str, str]] = Counter()
    examples: dict[tuple[str, str], list[str]] = defaultdict(list)
    stars: dict[tuple[str, ...], list[str]] = defaultdict(list)
    crossings: Counter[tuple[int, int]] = Counter()
    crossing_examples: dict[tuple[int, int], list[list[str]]] = defaultdict(list)
    histogram: Counter[int] = Counter()
    missing_section = 0
    for label in proofs:
        refs = graph.deps[label]
        histogram[len(refs)] += 1
        if len(refs) >= 2:
            stars[refs].append(label)
        for pair in combinations(sorted(set(refs) & vocab), 2):
            pairs[pair] += 1
            if len(examples[pair]) < 5:
                examples[pair].append(label)
        section = graph.records[label]['section']
        for ref in refs:
            other = graph.records[ref]['section']
            if not section or not other:
                missing_section += 1
            elif section[-1] != other[-1]:
                key = (section[-1], other[-1])
                crossings[key] += 1
                if len(crossing_examples[key]) < 5:
                    crossing_examples[key].append([label, ref])

    def card(label: str) -> dict:
        return {**graph.records[label], 'distinct_referencing_proofs': counts[label]}

    def pair_card(pair: tuple[str, str]) -> dict:
        support = pairs[pair]
        expected = counts[pair[0]] * counts[pair[1]] / len(proofs)
        return {
            'labels': pair,
            'proofs': support,
            'expected_under_independent_marginals': expected,
            'lift': support / expected,
            'examples': examples[pair],
        }

    recurrent = sorted(
        (refs for refs, labels in stars.items() if len(labels) > 1),
        key=lambda refs: (-len(stars[refs]), refs),
    )
    rare = sorted(
        (pair for pair, count in pairs.items() if count <= 2),
        key=lambda p: (pairs[p] * len(proofs) / (counts[p[0]] * counts[p[1]]), p),
    )
    values = sorted(len(graph.deps[k]) for k in proofs)
    return {
        'schema': 'se-math-ops/structural-analysis/0.1.0',
        'edge_semantics': 'Distinct normalized proof reference-table labels; not decoded execution or complete mandatory hypotheses.',
        'parameters': {
            'pair_vocabulary_size': vocabulary,
            'pair_vocabulary': sorted(vocab),
            'top': top,
            'examples_per_group': 5,
            'section_level': 'deepest recorded header',
        },
        'counts': {
            'statements': len(graph.records),
            'proofs': len(proofs),
            'edges': sum(map(len, graph.deps.values())),
            'cross_section_edges': sum(crossings.values()),
            'edges_missing_section': missing_section,
            'distinct_pairs_in_vocabulary': len(pairs),
            'absent_pairs_in_vocabulary': len(vocab) * (len(vocab) - 1) // 2
            - len(pairs),
            'rare_observed_pairs_in_vocabulary': len(rare),
            'repeated_exact_stars': len(recurrent),
        },
        'dependency_distribution': {
            'histogram': [[k, v] for k, v in sorted(histogram.items())],
            'min': min(values, default=0),
            'median': median(values) if values else 0,
            'p90': values[int((len(values) - 1) * 0.9)] if values else 0,
            'max': max(values, default=0),
        },
        'most_referenced': [card(k) for k in ranked[:top]],
        'most_referenced_assertions': [card(k) for k in assertions[:top]],
        'frequent_pairs': [
            pair_card(p) for p in sorted(pairs, key=lambda p: (-pairs[p], p))[:top]
        ],
        'rare_pairs': [pair_card(p) for p in rare[:top]],
        'cross_sections': [
            {
                'sections': key,
                'edges': crossings[key],
                'examples': crossing_examples[key],
            }
            for key in sorted(crossings, key=lambda k: (-crossings[k], k))[:top]
        ],
        'repeated_stars': [
            {
                'dependencies': refs,
                'proofs': len(stars[refs]),
                'examples': stars[refs][:5],
            }
            for refs in recurrent[:top]
        ],
        'unavailable': {
            'reference_occurrence_counts': 'Normalization deduplicates labels; occurrence counts cannot be recovered.',
            'ordered_execution_subsequences': 'Compressed reference-table order is not proof execution order; normalized records lack decoded sequences.',
        },
    }


def load_snapshot(directory: Path) -> tuple[Graph, dict, list]:
    """Read one existing Metamath inventory, rejecting concurrent replacement."""
    paths = [
        directory / name
        for name in ('statements.jsonl', 'inventory.json', 'sections.json')
    ]
    hashes = {p.name: digest(p) for p in paths}
    inventory = json.loads(paths[1].read_text(encoding='utf-8'))
    if inventory.get('schema') != 'se-math-ops/metamath-inventory/0.1.0':
        raise ValueError(
            'Unsupported inventory adapter/schema; provide a separate adapter'
        )
    with paths[0].open(encoding='utf-8') as handle:
        records = [json.loads(line) for line in handle if line.strip()]
    sections = json.loads(paths[2].read_text(encoding='utf-8'))
    if hashes != {p.name: digest(p) for p in paths}:
        raise ValueError(
            'Input changed during reading; retry after normalization finishes'
        )
    inventory['input_sha256'] = hashes
    return Graph(records), inventory, sections


def main(argv: list[str] | None = None) -> int:
    """Build a report and observatory, or query a bounded neighborhood."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--input', type=Path, required=True)
    parser.add_argument('--output', type=Path)
    parser.add_argument('--manifest', type=Path)
    parser.add_argument('--vocabulary', type=int, default=100)
    parser.add_argument('--top', type=int, default=100)
    parser.add_argument('--label')
    parser.add_argument('--reverse', action='store_true')
    parser.add_argument('--limit', type=int, default=10000)
    args = parser.parse_args(argv)
    start, cpu = time.perf_counter(), time.process_time()
    graph, inventory, sections = load_snapshot(args.input)
    if args.label:
        print(
            json.dumps(
                graph.traverse(args.label, reverse=args.reverse, limit=args.limit),
                sort_keys=True,
            )
        )
        return 0
    if args.output is None or args.manifest is None:
        parser.error('Build requires --output and --manifest')
    manifest = tomllib.loads(args.manifest.read_text(encoding='utf-8'))
    source = inventory['source']
    if any(manifest[k] != source[k] for k in ('corpus_id', 'version_id', 'revision')):
        raise ValueError('Manifest and inventory identity disagree')
    if not any(
        f['path'] == source['file'] and f['sha256'] == source['sha256']
        for f in manifest['file']
    ):
        raise ValueError('Manifest and inventory source hash disagree')
    # Never replace earlier runs or concurrent research outputs.
    args.output.mkdir(parents=True, exist_ok=False)
    report = analyze(graph, vocabulary=args.vocabulary, top=args.top)
    report.update(
        source=source,
        input_sha256=inventory['input_sha256'],
        manifest={'path': args.manifest.as_posix(), 'sha256': digest(args.manifest)},
        validation=inventory['validation'],
    )
    for name in ('id', 'syl', 'syl5', 'mp2', 'addcom', 'mulcom'):
        if name in graph.records:
            report.setdefault('neighborhood_examples', {})[name] = graph.traverse(
                name, limit=10000
            )
    (args.output / 'analysis.json').write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + '\n', encoding='utf-8'
    )
    from se_math_ops.visualization.structural_page import render_html

    (args.output / 'observatory.html').write_text(
        render_html(graph, report, sections), encoding='utf-8'
    )
    metrics = {
        'wall_seconds': time.perf_counter() - start,
        'cpu_seconds': time.process_time() - cpu,
        'output_bytes': {p.name: p.stat().st_size for p in args.output.iterdir()},
        'memory': 'Peak resident memory not instrumented; no all-pairs closure or unbounded subgraph enumeration.',
    }
    (args.output / 'metrics.json').write_text(
        json.dumps(metrics, indent=2) + '\n', encoding='utf-8'
    )
    print(json.dumps(metrics, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
