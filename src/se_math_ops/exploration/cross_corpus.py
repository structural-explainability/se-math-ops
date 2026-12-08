"""Read-only, bounded cross-corpus correspondence evidence for MO-010B / R-5."""

import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import time

from se_math_ops.exploration.mechanisms import read_records
from se_math_ops.exploration.structural import digest

MM_VERSION = '2026-12-07-22572c1d'
LEAN_VERSION = '2026-12-07-6ab08a03'
DEPENDENCY_RUN = '20261208T002203Z'
VERIFICATION_RUN = '20261207T214500Z'
NAME = re.compile(rb'"name"\s*:\s*"([^"\\]*)"')
ROOTS = {
    'add_comm',
    'mul_comm',
    'AddCommMagma',
    'CommMagma',
    'AddCommMagma.add_comm',
    'CommMagma.mul_comm',
    'Complex',
    'Complex.addCommGroup',
    'Complex.addGroupWithOne',
    'Complex.commRing',
    'Complex.ext',
    'Complex.instAdd',
    'Complex.instMul',
    'Complex.mulAux',
    'Complex.add_re',
    'Complex.add_im',
    'Complex.mul_re',
    'Complex.mul_im',
    'Complex.mk_mul_mk',
    'Complex.equivRealProd',
    'Complex.add_comm',
    'Complex.mul_comm',
}
MM_LABELS = (
    'addcom',
    'addcomi',
    'mulcom',
    'mulcomi',
    'ax-mulcom',
    'axmulcom',
    'df-c',
    'df-add',
    'df-mul',
    'addcl',
    'mulcl',
    'ax-addcl',
    'ax-mulcl',
    'ablcom',
    'ablcomd',
    '1p1times',
    'adddid',
    'addcan',
    'addcan2',
    'mullid',
)


def select_named(
    path: Path, wanted: set[str], *, prefixes: tuple[str, ...] = ()
) -> tuple[dict, str]:
    """Stream a possibly large NDJSON file, hash it, and retain only selected rows."""
    before = path.stat()
    checksum = hashlib.sha256()
    selected = {}
    with path.open('rb') as handle:
        for line in handle:
            checksum.update(line)
            match = NAME.search(line)
            if not match:
                continue
            name = match[1].decode('utf-8')
            if name in wanted or (prefixes and name.startswith(prefixes)):
                row = json.loads(line)
                if row['name'] in selected:
                    raise ValueError(f'Duplicate exported declaration: {name}')
                selected[row['name']] = row
    after = path.stat()
    if (before.st_size, before.st_mtime_ns) != (after.st_size, after.st_mtime_ns):
        raise ValueError('Input changed during selection')
    return selected, checksum.hexdigest()


def compare_artifact_lists(left: Path, right: Path) -> dict:
    """Compare recorded artifact hashes, without rehashing compiled libraries."""
    with left.open(encoding='utf-8-sig', newline='') as handle:
        old = {
            r['path']: (r['bytes'], r['sha256'])
            for r in csv.DictReader(handle, delimiter='\t')
        }
    shared = 0
    different, added = [], []
    seen = set()
    with right.open(encoding='utf-8-sig', newline='') as handle:
        for row in csv.DictReader(handle, delimiter='\t'):
            path = row['path']
            seen.add(path)
            if path not in old:
                added.append(path)
            else:
                shared += 1
                if old[path] != (row['bytes'], row['sha256']):
                    different.append(path)
    return {
        'shared_artifacts': shared,
        'shared_kernel_artifacts': sum(
            p.endswith(('.olean', '.olean.private', '.olean.server'))
            for p in old.keys() & seen
        ),
        'changed_kernel_artifacts': [
            p
            for p in sorted(different)
            if p.endswith(('.olean', '.olean.private', '.olean.server'))
        ],
        'different': sorted(different),
        'only_in_dependency_run': sorted(added),
        'only_in_verification_run': sorted(old.keys() - seen),
        'scope': 'Comparison of recorded path/size/SHA-256 lists; no new kernel replay or rehash of actual binaries.',
    }


def source_excerpt(raw: Path, relative: str, ranges: list[tuple[int, int]]) -> dict:
    """Preserve exact numbered source excerpts and a hash of the complete file."""
    path = raw / relative
    lines = path.read_text(encoding='utf-8').splitlines()
    return {
        'path': relative,
        'sha256': digest(path),
        'excerpts': [
            {
                'first_line': first,
                'last_line': last,
                'text': '\n'.join(lines[first - 1 : last]),
            }
            for first, last in ranges
        ],
    }


def candidates() -> list[dict]:
    """Declare reviewable correspondence proposals, never inferred equivalence."""
    return [
        {
            'id': 'C1',
            'title': 'Complex addition commutativity',
            'metamath': ['addcom', 'addcomi'],
            'lean': ['add_comm', 'Complex.addCommGroup', 'Complex.commRing'],
            'shared': 'Swapping two complex operands preserves their sum.',
            'translation': 'Metamath class variables A,B restricted by membership in CC correspond to Lean a,b : Complex. The Lean generic law must be specialized with a complex-number additive structure.',
            'differences': [
                'Membership conditions are explicit in Metamath; Lean operand types enforce the carrier.',
                'Metamath addcom uses doubling, distributivity and cancellation. The Mathlib complex instance proves coordinate identities with ext, simp and ring.',
                'Lean add_comm assumes a commutative-magma dictionary; it is not a standalone construction proof.',
            ],
            'status': 'Source-supported candidate correspondence; no formal translation checked',
        },
        {
            'id': 'C2',
            'title': 'Complex multiplication commutativity',
            'metamath': ['mulcom', 'ax-mulcom', 'axmulcom'],
            'lean': ['mul_comm', 'Complex.commRing', 'Complex.instMul'],
            'shared': 'Swapping two complex operands preserves their product.',
            'translation': 'Compare the specialized Lean law with mulcom, and the complex instance construction with the axmulcom justification. These are two different comparison levels.',
            'differences': [
                'Metamath separates a public alias, an axiom interface and a construction theorem.',
                'Mathlib packages construction proofs in typeclass instances, then projects the generic law.',
                'The commentary justification edge ax-mulcom → axmulcom is not a recorded proof-reference edge.',
            ],
            'status': 'Source-supported candidate correspondence at law and construction levels',
        },
        {
            'id': 'C3',
            'title': 'Generalization: a commutative operation',
            'metamath': ['ablcom', 'ablcomd'],
            'lean': ['add_comm', 'AddCommMagma', 'mul_comm', 'CommMagma'],
            'shared': 'A supplied commutative operation satisfies the operand-swap equation.',
            'translation': 'The Metamath Abelian-group interface includes a carrier and operation selected from a group structure. Mathlib add_comm requires only AddCommMagma, with no associativity, zero or inverses.',
            'differences': [
                'The Lean generic premise is weaker than an Abelian-group premise.',
                'Renaming addition to multiplication is an abstraction/notation correspondence, not equality of the concrete complex operations.',
            ],
            'status': 'Generalization/specialization proposal; not exact interface identity',
        },
        {
            'id': 'C4',
            'title': 'Closure: theorem versus function type',
            'metamath': ['addcl', 'ax-addcl', 'mulcl', 'ax-mulcl'],
            'lean': ['Complex.instAdd', 'Complex.instMul', 'Complex.mulAux'],
            'shared': 'Applying the operation to operands in the carrier produces an element of that carrier.',
            'translation': 'A Metamath membership conclusion is represented by the codomain of the Lean operation Complex → Complex → Complex.',
            'differences': [
                'The correspondence crosses object kinds: assertion versus typed operation definition.',
                'A name-only theorem matcher can miss a property enforced by typing.',
            ],
            'status': 'Representational correspondence proposal, not theorem-to-theorem equality',
        },
        {
            'id': 'C5',
            'title': 'Complex numbers as two real coordinates',
            'metamath': ['df-c', 'df-add', 'df-mul'],
            'lean': [
                'Complex',
                'Complex.equivRealProd',
                'Complex.instAdd',
                'Complex.mk_mul_mk',
            ],
            'shared': 'Two real coordinates, componentwise addition and the usual complex multiplication formula.',
            'translation': 'Metamath uses a Cartesian-product set and relations representing operations; Lean uses a structure with re/im fields and typed functions.',
            'differences': [
                'The two real-number constructions and their equality relations have not been formally related.',
                'Coordinate-level correspondence does not establish a verified map between the two foundational systems.',
            ],
            'status': 'Source-supported construction analogy; cross-system isomorphism not established',
        },
    ]


def build(root: Path) -> dict:
    """Collect selected interfaces and separately typed dependency evidence."""
    mm_dir = root / 'corpus/derived/metamath-set-mm' / MM_VERSION
    lean_dir = root / 'corpus/derived/mathlib' / LEAN_VERSION
    rows, mm_inventory, _ = read_records(mm_dir)
    lean_inventory = json.loads(
        (lean_dir / 'inventory.json').read_text(encoding='utf-8')
    )
    hashes = {
        f'metamath/{name}': value
        for name, value in mm_inventory['input_sha256'].items()
    }
    disjoint_path = mm_dir / 'disjoint.jsonl'
    with disjoint_path.open(encoding='utf-8') as handle:
        disjoint = {r['label']: r['pairs'] for r in map(json.loads, handle)}
    hashes['metamath/disjoint.jsonl'] = digest(disjoint_path)
    floating = {r['math']: r for r in rows.values() if r['keyword'] == 'f'}
    mm_cards = {}
    for label in MM_LABELS:
        row = rows[label]
        variables = set(row['math'].split())
        for h in row['essential_hypotheses']:
            variables.update(rows[h]['math'].split())
        mm_cards[label] = {
            **row,
            'floating_hypotheses': [
                {k: floating[v][k] for k in ('label', 'typecode', 'math', 'line')}
                for v in sorted(variables & floating.keys())
            ],
            'expanded_essential_hypotheses': [
                {k: rows[h][k] for k in ('label', 'typecode', 'math', 'line')}
                for h in row['essential_hypotheses']
            ],
            'mandatory_disjoint_pairs': disjoint.get(label, []),
            'disjoint_semantics': 'Sparse sidecar: omitted labels have no mandatory disjoint pairs. Proof-local dummy variables are not part of this assertion interface.',
        }
    dep_dir = lean_dir / 'dependencies' / DEPENDENCY_RUN
    verify_dir = lean_dir / 'verification' / VERIFICATION_RUN
    dependencies_path = dep_dir / 'references/dependencies.jsonl'
    selected, dependency_hash = select_named(
        dependencies_path,
        ROOTS,
        prefixes=('Complex.addCommGroup._proof_', 'Complex.commRing._proof_'),
    )
    missing_roots = sorted(ROOTS - selected.keys())
    neighbors = {
        x for row in selected.values() for x in row['type_refs'] + row['value_refs']
    } - selected.keys()
    adjacent, repeated_hash = select_named(dependencies_path, neighbors)
    if repeated_hash != dependency_hash:
        raise ValueError('Dependency export changed between bounded passes')
    selected.update(adjacent)
    hashes['mathlib/dependencies.jsonl'] = dependency_hash
    axioms, hashes['mathlib/axioms.jsonl'] = select_named(
        verify_dir / 'axioms-cached/axioms.jsonl', set(selected)
    )
    source_index, hashes['mathlib/declarations.jsonl'] = select_named(
        lean_dir / 'declarations.jsonl', set(selected)
    )
    modules = {}
    with (lean_dir / 'modules.jsonl').open(encoding='utf-8') as handle:
        for line in handle:
            row = json.loads(line)
            if row['module'] in {r['module'] for r in selected.values()}:
                modules[row['module']] = row
    lean_cards = {
        name: {
            **row,
            'axiom_audit': axioms.get(name),
            'source_index': source_index.get(name),
            'module_attribution': modules.get(row['module']),
            'type_pretty_print': None,
            'interface_limit': 'Existing export lists type/value constant references, not elaborated types or expressions. Source signatures below are reviewed reconstructions, not exported kernel terms.',
        }
        for name, row in sorted(selected.items())
    }
    raw = root / 'corpus/raw/mathlib' / LEAN_VERSION
    sources = {
        'semigroup': source_excerpt(
            raw, 'Mathlib/Algebra/Group/Semigroup.lean', [(1, 30), (238, 274)]
        ),
        'complex': source_excerpt(
            raw,
            'Mathlib/Basic/Complex/Basic.lean',
            [(1, 65), (170, 180), (198, 221), (323, 334), (365, 385)],
        ),
        'old_module': source_excerpt(raw, 'Mathlib/Data/Complex/Basic.lean', [(1, 6)]),
    }
    verification = json.loads(
        (verify_dir / 'verification.json').read_text(encoding='utf-8')
    )
    dependency_run = json.loads(
        (dep_dir / 'dependencies-run.json').read_text(encoding='utf-8')
    )
    recorded_hash_checks = {
        'dependency_export': dependency_hash
        == dependency_run['files_sha256']['references/dependencies.jsonl'],
        'axiom_audit': hashes['mathlib/axioms.jsonl']
        == verification['files_sha256']['axioms-cached/axioms.jsonl'],
        'verification_artifact_list': digest(verify_dir / 'artifacts-cached.tsv')
        == verification['files_sha256']['artifacts-cached.tsv'],
        'dependency_artifact_list': digest(dep_dir / 'artifacts-workspace.tsv')
        == dependency_run['files_sha256']['artifacts-workspace.tsv'],
    }
    if not all(recorded_hash_checks.values()):
        raise ValueError(
            'An existing evidence file no longer matches its recorded run digest'
        )
    artifact_comparison = compare_artifact_lists(
        verify_dir / 'artifacts-cached.tsv', dep_dir / 'artifacts-workspace.tsv'
    )
    for path in [
        lean_dir / 'inventory.json',
        lean_dir / 'modules.jsonl',
        verify_dir / 'verification.json',
        verify_dir / 'artifacts-cached.tsv',
        dep_dir / 'dependencies-run.json',
        dep_dir / 'artifacts-workspace.tsv',
    ]:
        hashes[path.relative_to(root).as_posix()] = digest(path)
    theorem_list = raw / 'docs/1000.yaml'
    list_text = theorem_list.read_text(encoding='utf-8')
    hashes['mathlib/docs/1000.yaml'] = digest(theorem_list)
    return {
        'schema': 'se-math-ops/cross-corpus-correspondence/0.1.0',
        'investigation': 'MO-010B / R-5',
        'source': {
            'metamath': mm_inventory['source'],
            'mathlib': lean_inventory['source'],
        },
        'input_sha256': hashes,
        'metamath': mm_cards,
        'lean': lean_cards,
        'sources': sources,
        'candidates': candidates(),
        'source_interfaces': {
            'add_comm': '{G : Type u} [AddCommMagma G] : ∀ a b : G, a + b = b + a',
            'mul_comm': '{G : Type u} [CommMagma G] : ∀ a b : G, a * b = b * a',
            'Complex.addCommGroup': 'AddCommGroup Complex',
            'Complex.commRing': 'CommRing Complex',
            'Complex.instAdd': 'Add Complex; operation Complex → Complex → Complex',
            'Complex.instMul': 'Mul Complex; operation Complex → Complex → Complex',
            'Complex': 'Type; fields re : Real and im : Real',
            'Complex.mk_mul_mk': '(x₁ x₂ y₁ y₂ : ℝ) : (⟨x₁, x₂⟩ : ℂ) * ⟨y₁, y₂⟩ = ⟨x₁ * y₁ - x₂ * y₂, x₁ * y₂ + y₁ * x₂⟩',
        },
        'edge_semantics': {
            'metamath': 'Distinct labels in compressed proof reference tables, including syntax construction; not decoded execution.',
            'lean_type': 'Constants referenced by elaborated declaration types.',
            'lean_value': 'Constants referenced by elaborated values, including automation-generated constants and instances.',
            'commentary': 'Source-authored explanatory or historical relation; not a proof edge.',
            'correspondence': 'Researcher proposal supported by explicit interface/source comparison; not a derivation edge.',
        },
        'verification': {
            'recorded_hash_checks': recorded_hash_checks,
            'run_id': VERIFICATION_RUN,
            'kernel_replayed': verification['kernel_replayed'],
            'independent_kernel_checked': verification['independent_kernel_checked'],
            'statement': verification['statement'],
            'dependency_run_id': DEPENDENCY_RUN,
            'extractor_provenance_statement': dependency_run['artifact_provenance'],
            'artifact_list_comparison': artifact_comparison,
            'scope': 'Prior recorded evidence is reused; no new Lean or Metamath verifier was run.',
        },
        'selection': {
            'requested_roots': sorted(ROOTS),
            'missing_roots': missing_roots,
            'retained_declarations': len(selected),
            'passes': 2,
            'unresolved_first_hop_names': sorted(neighbors - adjacent.keys()),
            'full_closure_computed': False,
            'theorem_list_commutativ_substring_hits': len(
                re.findall('commutativ', list_text, re.I)
            ),
        },
    }


def main(argv: list[str] | None = None) -> int:
    """Write a new independently reproducible cross-corpus research run."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path.cwd())
    parser.add_argument('--run', default='snapshot-v1')
    args = parser.parse_args(argv)
    if not re.fullmatch(r'[a-zA-Z0-9_-]+', args.run):
        parser.error('Use a simple new run name')
    root = args.root.resolve()
    out = (
        root
        / 'exploratory/investigations/mo-010b-cross-corpus-commutativity/runs'
        / args.run
    )
    if out.exists():
        raise FileExistsError('Existing runs are preserved; choose another name')
    start, cpu = time.perf_counter(), time.process_time()
    result = build(root)
    from se_math_ops.visualization.cross_corpus_page import render_html

    result['code_sha256'] = {
        'cross_corpus.py': digest(Path(__file__)),
        'cross_corpus_page.py': digest(
            Path(__file__).parents[1] / 'visualization/cross_corpus_page.py'
        ),
    }
    out.mkdir(parents=True, exist_ok=False)
    (out / 'evidence.json').write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + '\n',
        encoding='utf-8',
        newline='\n',
    )
    (out / 'observatory.html').write_text(
        render_html(result), encoding='utf-8', newline='\n'
    )
    metrics = {
        'wall_seconds': time.perf_counter() - start,
        'cpu_seconds': time.process_time() - cpu,
        'retained_declarations': len(result['lean']),
        'files': {
            p.name: {'bytes': p.stat().st_size, 'sha256': digest(p)}
            for p in out.iterdir()
        },
        'resources': 'Sequential streaming; two passes over existing 705 MB dependency export; no full Mathlib graph, Lean invocation or installation.',
    }
    (out / 'metrics.json').write_text(
        json.dumps(metrics, indent=2) + '\n', encoding='utf-8', newline='\n'
    )
    print(json.dumps(metrics, indent=2))
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
