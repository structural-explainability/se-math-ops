"""Bounded follow-up analyses of existing Metamath evidence for MO-009A/B/C.

No acquisition, proof verification, shared-interface mutation or Git operations.
Run ``uv run --no-sync python -m se_math_ops.exploration.mechanisms --help``.
"""

import argparse
from collections import Counter, defaultdict, deque
import hashlib
from itertools import combinations, product
import json
from pathlib import Path
import re
import time

from se_math_ops.exploration.structural import digest

INVESTIGATIONS = (
    'mo-009a-recurring-constructions',
    'mo-009b-compositional-compatibility',
    'mo-009c-identity-under-transformation',
)
OPERATORS = {'/\\', '\\/', '->', '<->', '\\/_'}


def parse_boolean(expression: str) -> tuple:
    """Parse a restricted, fully parenthesized propositional expression.

    Quantifiers, equality and predicates are deliberately unsupported. A flat
    repeated conjunction/disjunction is interpreted associatively.
    """
    tokens = expression.split()
    pos = 0

    def read() -> tuple:
        nonlocal pos
        if pos >= len(tokens):
            raise ValueError('Incomplete propositional expression')
        lexeme = tokens[pos]
        pos += 1
        if lexeme == '-.':
            return ('-.', read())
        if lexeme == '(':
            left = read()
            if pos >= len(tokens) or tokens[pos] not in OPERATORS:
                raise ValueError('Unsupported connective')
            op = tokens[pos]
            pos += 1
            result = (op, left, read())
            while pos < len(tokens) and tokens[pos] == op and op in {'/\\', '\\/'}:
                pos += 1
                result = (op, result, read())
            if pos >= len(tokens) or tokens[pos] != ')':
                raise ValueError('Unsupported grouping')
            pos += 1
            return result
        if lexeme in {'T.', 'F.'} or re.fullmatch(r'[a-z][a-z0-9]*', lexeme):
            return ('atom', lexeme)
        raise ValueError(f'Unsupported token: {lexeme}')

    tree = read()
    if pos != len(tokens):
        raise ValueError('Trailing non-propositional tokens')
    return tree


def evaluate(tree: tuple, assignment: dict[str, bool]) -> bool:
    """Evaluate the restricted Boolean syntax without executing corpus text."""
    op = tree[0]
    if op == 'atom':
        if tree[1] in {'T.', 'F.'}:
            return tree[1] == 'T.'
        return assignment[tree[1]]
    if op == '-.':
        return not evaluate(tree[1], assignment)
    a, b = evaluate(tree[1], assignment), evaluate(tree[2], assignment)
    return {
        '/\\': a and b,
        '\\/': a or b,
        '->': not a or b,
        '<->': a == b,
        '\\/_': a != b,
    }[op]


def boolean_check(hypotheses: list[str], conclusion: str, limit: int = 10) -> dict:
    """Enumerate at most 2**limit valuations; report vacuity and counterexamples."""
    try:
        trees = [parse_boolean(x) for x in [*hypotheses, conclusion]]
    except ValueError as exc:
        return {'status': 'unsupported', 'reason': str(exc)}

    def atoms(tree: tuple) -> set[str]:
        if tree[0] == 'atom':
            return set() if tree[1] in {'T.', 'F.'} else {tree[1]}
        return set().union(*(atoms(child) for child in tree[1:]))

    variables = sorted(set().union(*(atoms(t) for t in trees)))
    if len(variables) > limit:
        return {'status': 'bounded-out', 'variables': variables, 'limit': limit}
    satisfying = 0
    counterexamples = []
    for values in product((False, True), repeat=len(variables)):
        assignment = dict(zip(variables, values, strict=True))
        if all(evaluate(t, assignment) for t in trees[:-1]):
            satisfying += 1
            if not evaluate(trees[-1], assignment):
                counterexamples.append(assignment)
    return {
        'status': 'counterexample' if counterexamples else 'holds-in-Boolean-models',
        'variables': variables,
        'valuations': 2 ** len(variables),
        'satisfying_hypotheses': satisfying,
        'vacuous': satisfying == 0,
        'counterexamples': counterexamples,
        'scope': 'Classical two-valued propositional semantics only; not Metamath proof verification.',
    }


def read_records(directory: Path) -> tuple[dict, dict, dict]:
    """Read and hash the existing snapshot without constructing a second graph."""
    paths = [
        directory / f for f in ('statements.jsonl', 'inventory.json', 'sections.json')
    ]
    before = {p.name: digest(p) for p in paths}
    with paths[0].open(encoding='utf-8') as handle:
        rows = {}
        for line in handle:
            row = json.loads(line)
            if row['label'] in rows:
                raise ValueError('Duplicate normalized label')
            rows[row['label']] = row
    inventory = json.loads(paths[1].read_text(encoding='utf-8'))
    if inventory['schema'] != 'se-math-ops/metamath-inventory/0.1.0':
        raise ValueError('This adapter accepts only the existing Metamath schema')
    sections = {
        s['index']: s['title'] for s in json.loads(paths[2].read_text(encoding='utf-8'))
    }
    if before != {p.name: digest(p) for p in paths}:
        raise ValueError('Concurrent input replacement; retry with a stable snapshot')
    inventory['input_sha256'] = before
    return rows, inventory, sections


def card(label: str, rows: dict, sections: dict) -> dict:
    """Preserve source-local attribution and expanded essential hypotheses."""
    row = rows[label]
    result = {
        k: row[k]
        for k in ('label', 'keyword', 'kind', 'typecode', 'math', 'line', 'comment')
    }
    result.update(
        section=[sections[x] for x in row['section']],
        credits=row.get('credits', []),
        bibliography_tags=row.get('bibliography_tags', []),
        cross_references=row.get('cross_references', []),
        hypotheses=[
            {
                'label': h,
                'math': rows[h]['math'],
                'typecode': rows[h]['typecode'],
                'line': rows[h]['line'],
            }
            for h in row['essential_hypotheses']
        ],
        references=[
            {'label': r, 'line': rows[r]['line']} for r in row['proof_references']
        ],
        side_conditions='Normalized records omit disjoint-variable constraints. Consult pinned source; displayed hypotheses alone are not a complete formal interface.',
    )
    return result


def interface_signature(
    row: dict, rows: dict, variable_types: dict, *, rename: bool
) -> tuple:
    """Compare ordered formula interfaces; never infer capture-safe equivalence."""
    mapping = {}
    counts: Counter[str] = Counter()

    def form(text: str) -> str:
        out = []
        for token in text.split():
            if rename and token in variable_types:
                if token not in mapping:
                    kind = variable_types[token]
                    mapping[token] = f'{kind}:{counts[kind]}'
                    counts[kind] += 1
                token = mapping[token]
            out.append(token)
        return ' '.join(out)

    hypotheses = tuple(
        (rows[h]['typecode'], form(rows[h]['math']))
        for h in row['essential_hypotheses']
    )
    return hypotheses, row['typecode'], form(row['math'])


def constructions(rows: dict, sections: dict) -> dict:
    """Inventory every exact-reference family and audit selected Boolean schemas."""
    groups = defaultdict(list)
    variable_types = {
        r['math']: r['typecode'] for r in rows.values() if r['keyword'] == 'f'
    }
    for label, row in rows.items():
        refs = tuple(sorted(set(row['proof_references'])))
        if row['keyword'] == 'p' and len(refs) >= 2:
            groups[refs].append(label)
    groups = sorted(
        (
            (refs, sorted(members))
            for refs, members in groups.items()
            if len(members) > 1
        ),
        key=lambda item: (-len(item[1]), item[0]),
    )
    families: list[dict] = []
    selected = set()
    for i, (refs, members) in enumerate(groups, 1):
        selected.update(refs)
        selected.update(members)
        families.append(
            {
                'id': f'F{i:03}',
                'members': members,
                'references': refs,
                'distinct_conclusions': len({rows[m]['math'] for m in members}),
                'distinct_literal_interfaces': len(
                    {
                        interface_signature(rows[m], rows, variable_types, rename=False)
                        for m in members
                    }
                ),
                'distinct_renamed_interfaces': len(
                    {
                        interface_signature(rows[m], rows, variable_types, rename=True)
                        for m in members
                    }
                ),
                'sections': sorted({sections[rows[m]['section'][-1]] for m in members}),
            }
        )
    panels = {}
    for prefix in ('mdandyv', 'mdandyvr', 'mdandyvrx'):
        members = [f'{prefix}{i}' for i in range(16) if f'{prefix}{i}' in rows]
        selected.update(members)
        panels[prefix] = []
        for label in members:
            row = rows[label]
            hypotheses = [rows[h]['math'] for h in row['essential_hypotheses']]
            panels[prefix].append(
                {
                    'label': label,
                    'index': int(label[len(prefix) :]),
                    'boolean_check': boolean_check(hypotheses, row['math']),
                    'reference_count': len(row['proof_references']),
                }
            )
    comparisons = [
        '3anbi123d',
        '3anbi12d',
        '3anbi13d',
        '3anbi23d',
        'biidd',
        '3anim123i',
        '3anim1i',
        '3anim2i',
        '3anim3i',
        'id',
        'cgr3swap12',
        'cgr3swap23',
        'cgr3rotl',
        'cgr3rotr',
        'cgr3swap13',
        'bitri',
        'bitr4i',
        'pm3.2i',
        'axorbciffatcxorb',
    ]
    selected.update(comparisons)
    probes = {
        label: boolean_check(
            [rows[h]['math'] for h in rows[label]['essential_hypotheses']],
            rows[label]['math'],
        )
        for label in comparisons
        if label in rows
    }
    member_checks = {
        label: boolean_check(
            [rows[h]['math'] for h in rows[label]['essential_hypotheses']],
            rows[label]['math'],
        )
        for family in families
        for label in family['members']
    }
    return {
        'families': families,
        'family_size_histogram': dict(
            sorted(Counter(len(f['members']) for f in families).items())
        ),
        'member_count': sum(len(f['members']) for f in families),
        'one_literal_interface_families': sum(
            f['distinct_literal_interfaces'] == 1 for f in families
        ),
        'one_renamed_interface_families': sum(
            f['distinct_renamed_interfaces'] == 1 for f in families
        ),
        'multiple_section_families': sum(len(f['sections']) > 1 for f in families),
        'panels': panels,
        'comparison_checks': probes,
        'member_boolean_checks': member_checks,
        'boolean_check_counts': dict(
            Counter(c['status'] for c in member_checks.values())
        ),
        'cards': {
            label: card(label, rows, sections)
            for label in sorted(selected)
            if label in rows
        },
    }


def compatibility(rows: dict, sections: dict, vocabulary: list[str]) -> dict:
    """Recover all absent/rare pairs and descriptive contextual baselines."""
    alternatives = [
        ('albii', 'mulcld'),
        ('albid', 'mulcld'),
        ('albii', 'mulcli'),
        ('exbii', 'subcld'),
        ('exbid', 'subcld'),
        ('exlimiv', 'nn0zd'),
        ('exlimdv', 'nn0zd'),
        ('mpcom', 'mptru'),
    ]
    postings = {
        x: set() for x in set(vocabulary) | {x for pair in alternatives for x in pair}
    }
    proofs = [r for r in rows.values() if r['keyword'] == 'p']
    nsec = Counter(r['section'][-1] for r in proofs)

    def width(row: dict) -> str:
        n = len(set(row['proof_references']))
        return (
            '0-10'
            if n <= 10
            else '11-30'
            if n <= 30
            else '31-100'
            if n <= 100
            else '101+'
        )

    nwidth = Counter(width(r) for r in proofs)
    for row in proofs:
        for ref in set(row['proof_references']) & postings.keys():
            postings[ref].add(row['label'])
    section_counts = {
        x: Counter(rows[p]['section'][-1] for p in values)
        for x, values in postings.items()
    }
    width_counts = {
        x: Counter(width(rows[p]) for p in values) for x, values in postings.items()
    }

    def describe(a: str, b: str) -> dict:
        shared = sorted(postings[a] & postings[b])
        left, right = section_counts[a], section_counts[b]
        overlap = sorted(left.keys() & right.keys())
        section_expected = sum(left[s] * right[s] / nsec[s] for s in overlap)
        width_expected = sum(
            width_counts[a][s] * width_counts[b][s] / nwidth[s] for s in nwidth
        )
        return {
            'labels': [a, b],
            'support': len(shared),
            'examples': shared,
            'marginals': [len(postings[a]), len(postings[b])],
            'global_expected': len(postings[a]) * len(postings[b]) / len(proofs),
            'section_expected': section_expected,
            'width_expected': width_expected,
            'shared_usage_sections': len(overlap),
            'shared_section_examples': [sections[s] for s in overlap[:5]],
            'status': 'unobserved'
            if not shared
            else 'observed-infrequently'
            if len(shared) <= 2
            else 'observed',
            'logical_compatibility': 'not decided by reference co-occurrence',
        }

    pairs = []
    for a, b in combinations(sorted(vocabulary), 2):
        if len(postings[a] & postings[b]) <= 2:
            pairs.append(describe(a, b))
    absent = [p for p in pairs if p['support'] == 0]
    rare = [p for p in pairs if p['support'] > 0]
    comparisons = [describe(a, b) for a, b in alternatives]
    selected = {
        x for p in [*pairs, *comparisons] for x in [*p['labels'], *p['examples']]
    }
    composition = boolean_check(['( T. -> ph )', '( ph -> ( T. -> ch ) )'], 'ch')
    # A two-element countermodel to lifting an x-dependent ambient condition.
    gamma, pred, other = [True, False], [True, True], [True, False]
    quantifier_countermodel = {
        'domain': [0, 1],
        'Gamma(x)': gamma,
        'P(x)': pred,
        'Q(x)': other,
        'pointwise_Gamma_implies_equivalence': [
            not gamma[i] or pred[i] == other[i] for i in range(2)
        ],
        'lifted_conclusion_at_x_0': not gamma[0] or all(pred) == all(other),
        'scope': 'Refutes dropping the x-not-free-in-Gamma requirement; does not refute a corpus theorem.',
    }
    return {
        'vocabulary': vocabulary,
        'pairs': pairs,
        'comparisons': comparisons,
        'counts': {
            'absent': len(absent),
            'rare': len(rare),
            'absent_without_shared_usage_section': sum(
                p['shared_usage_sections'] == 0 for p in absent
            ),
            'absent_section_expected_below_one': sum(
                p['section_expected'] < 1 for p in absent
            ),
        },
        'absent_endpoint_counts': dict(
            Counter(x for p in absent for x in p['labels']).most_common()
        ),
        'composition_probe': {
            'pair': ['mpcom', 'mptru'],
            'substitution': 'mpcom: ps := T.; mptru: ph := ch',
            'check': composition,
        },
        'quantifier_countermodel': quantifier_countermodel,
        'cards': {label: card(label, rows, sections) for label in sorted(selected)},
    }


def reachable(label: str, rows: dict, target: str | None = None) -> dict:
    """Follow recorded edges once; retain a shortest witness path when requested."""
    parents = {label: None}
    queue = deque([label])
    while queue:
        current = queue.popleft()
        for ref in sorted(set(rows[current]['proof_references'])):
            if ref not in parents:
                parents[ref] = current
                queue.append(ref)
    path = []
    if target in parents:
        step = target
        while step is not None:
            path.append(step)
            step = parents[step]
        path.reverse()
    reached = set(parents) - {label}
    axioms = sorted(
        x for x in reached if rows[x]['keyword'] == 'a' and rows[x]['typecode'] == '|-'
    )
    return {
        'direct': len(set(rows[label]['proof_references'])),
        'reachable_count': len(reached),
        'assertion_axiom_leaves': axioms,
        'witness_path': path,
    }


def identity(rows: dict, sections: dict) -> dict:
    """Separate formula, proof-interface and commentary-based identity evidence."""
    labels = [
        'addcom',
        'mulcom',
        'ax-mulcom',
        'axmulcom',
        'addcomi',
        'mulcomi',
        '1p1times',
        'adddid',
        'addcan',
        'addcan2',
        'addassd',
        'joinlmuladdmuld',
        'mullid',
    ]
    summaries = {
        label: reachable(label, rows, 'ax-mulcom')
        for label in ('addcom', 'mulcom', 'axmulcom')
    }
    labels.extend(x for summary in summaries.values() for x in summary['witness_path'])
    comparisons = []
    for a, b in [
        ('mulcom', 'ax-mulcom'),
        ('mulcom', 'axmulcom'),
        ('addcom', 'mulcom'),
        ('addcomi', 'mulcomi'),
    ]:
        comparisons.append(
            {
                'labels': [a, b],
                'same_formula_tokens': (rows[a]['typecode'], rows[a]['math'])
                == (rows[b]['typecode'], rows[b]['math']),
                'same_essential_hypothesis_formulas': [
                    rows[h]['math'] for h in rows[a]['essential_hypotheses']
                ]
                == [rows[h]['math'] for h in rows[b]['essential_hypotheses']],
                'same_keyword': rows[a]['keyword'] == rows[b]['keyword'],
                'same_recorded_reference_set': set(rows[a]['proof_references'])
                == set(rows[b]['proof_references']),
            }
        )
    return {
        'summaries': summaries,
        'comparisons': comparisons,
        'relations': [
            {'from': 'mulcom', 'to': 'ax-mulcom', 'kind': 'recorded-proof-reference'},
            {
                'from': 'ax-mulcom',
                'to': 'axmulcom',
                'kind': 'commentary-justification-link',
            },
        ],
        'historical_status': 'Present source reports addcom was formerly an axiom. No prior snapshot acquired or checked in this follow-up.',
        'cards': {label: card(label, rows, sections) for label in sorted(set(labels))},
    }


def main(argv: list[str] | None = None) -> int:
    """Build three independent append-only research runs from one local read."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--run', default='snapshot-v1')
    args = parser.parse_args(argv)
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.run):
        parser.error('--run must be a simple new directory name')
    root = args.root.resolve()
    base = root / 'exploratory/investigations'
    destinations = [base / name / 'runs' / args.run for name in INVESTIGATIONS]
    if any(p.exists() for p in destinations):
        raise FileExistsError(
            'Choose a new run name; existing research runs are preserved'
        )
    start, cpu = time.perf_counter(), time.process_time()
    directory = root / 'corpus/derived/metamath-set-mm/2026-12-07-22572c1d'
    rows, inventory, sections = read_records(directory)
    baseline_path = base / 'mo-009-structural-analysis/runs/final-v2/analysis.json'
    baseline = json.loads(baseline_path.read_text(encoding='utf-8'))
    if (
        baseline['input_sha256'] != inventory['input_sha256']
        or baseline['source'] != inventory['source']
    ):
        raise ValueError(
            'Input identity differs from MO-009; do not silently compare revisions'
        )
    raw = root / 'corpus/raw/metamath-set-mm/2026-12-07-22572c1d/set.mm'
    if digest(raw) != inventory['source']['sha256']:
        raise ValueError('Raw source hash differs from the snapshot identity')
    envelope = {
        'run': args.run,
        'source': inventory['source'],
        'input_sha256': inventory['input_sha256'],
        'baseline_sha256': digest(baseline_path),
        'manifest': baseline['manifest'],
        'semantics': 'Distinct normalized reference-table labels, not decoded proof steps. No proof verifier run.',
        'limits': {
            'Boolean_variables': 10,
            'pair_vocabulary': 300,
            'full_transitive_queries': 3,
        },
        'code_sha256': {'mechanisms.py': digest(Path(__file__))},
    }
    data = [
        constructions(rows, sections),
        compatibility(rows, sections, baseline['parameters']['pair_vocabulary']),
        identity(rows, sections),
    ]
    from se_math_ops.visualization.mechanisms_page import render_html

    envelope['code_sha256']['mechanisms_page.py'] = digest(
        Path(__file__).parents[1] / 'visualization/mechanisms_page.py'
    )
    files = {}
    for index, (destination, payload) in enumerate(
        zip(destinations, data, strict=True)
    ):
        destination.mkdir(parents=True, exist_ok=False)
        payload = {'investigation': INVESTIGATIONS[index], **envelope, **payload}
        json_text = json.dumps(payload, ensure_ascii=False, indent=2) + '\n'
        html_text = render_html(payload, index)
        for name, text in [
            ('evidence.json', json_text),
            ('observatory.html', html_text),
        ]:
            path = destination / name
            path.write_text(text, encoding='utf-8', newline='\n')
            files[path.relative_to(root).as_posix()] = {
                'bytes': path.stat().st_size,
                'sha256': hashlib.sha256(text.encode('utf-8')).hexdigest(),
            }
    metrics = {
        'wall_seconds': time.perf_counter() - start,
        'cpu_seconds': time.process_time() - cpu,
        'files': files,
        'memory': 'Not measured; one normalized record map, selected postings, no all-pairs closure.',
        'family_count': len(data[0]['families']),
        'pair_counts': data[1]['counts'],
    }
    (destinations[0] / 'run-metrics.json').write_text(
        json.dumps(metrics, indent=2) + '\n', encoding='utf-8', newline='\n'
    )
    print(json.dumps(metrics, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
