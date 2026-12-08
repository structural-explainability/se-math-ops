import json

import pytest

from se_math_ops.exploration.structural import Graph, analyze, load_snapshot, main
from se_math_ops.visualization.structural_page import render_html


def record(label, refs=(), *, section=0, keyword='p'):
    return {
        'label': label,
        'keyword': keyword,
        'kind': 'assertion-theorem',
        'typecode': '|-',
        'math': 'ph',
        'line': 1,
        'section': [section],
        'proof_references': list(refs),
    }


def test_counts_pairs_and_stars_use_distinct_proofs():
    graph = Graph(
        [
            record('a', keyword='a'),
            record('b', keyword='a'),
            record('x', ['a', 'b', 'a'], section=1),
            record('y', ['b', 'a'], section=1),
            record('z', ['x']),
        ]
    )
    result = analyze(graph, vocabulary=2)
    assert result['counts']['edges'] == 5
    assert result['counts']['cross_section_edges'] == 5
    assert result['frequent_pairs'][0]['labels'] == ('a', 'b')
    assert result['frequent_pairs'][0]['proofs'] == 2
    assert result['frequent_pairs'][0]['lift'] == 1.5
    assert result['counts']['rare_observed_pairs_in_vocabulary'] == 1
    assert result['counts']['absent_pairs_in_vocabulary'] == 0
    assert result['repeated_stars'][0]['examples'] == ['x', 'y']
    assert result['dependency_distribution']['histogram'] == [[1, 1], [2, 2]]
    assert 'ordered_execution_subsequences' in result['unavailable']


def test_traversal_cycles_diamonds_reverse_and_limits():
    graph = Graph(
        [
            record('a', ['b', 'c']),
            record('b', ['d']),
            record('c', ['d']),
            record('d', ['a']),
        ]
    )
    assert graph.traverse('a')['distances'] == {'b': 1, 'c': 1, 'd': 2}
    assert graph.traverse('a', reverse=True)['distances'] == {'d': 1, 'b': 2, 'c': 2}
    result = graph.traverse('a', limit=2)
    assert len(result['distances']) == 2
    assert result['truncated']
    assert not graph.traverse('a', limit=3)['truncated']
    with pytest.raises(ValueError, match='positive'):
        graph.traverse('a', limit=0)


def test_invalid_graph_and_empty_analysis():
    with pytest.raises(ValueError, match='Duplicate'):
        Graph([record('a'), record('a')])
    with pytest.raises(ValueError, match='Unresolved'):
        Graph([record('a', ['missing'])])
    assert analyze(Graph([]))['counts']['proofs'] == 0


def test_even_median_and_absent_pairs():
    graph = Graph(
        [
            record('a', keyword='a'),
            record('b', keyword='a'),
            record('x', ['a']),
            record('y', ['b']),
            record('z', ['a', 'x']),
            record('w', ['b', 'y']),
        ]
    )
    result = analyze(graph, vocabulary=2)
    assert result['dependency_distribution']['median'] == 1.5
    assert result['counts']['absent_pairs_in_vocabulary'] == 1
    assert result['frequent_pairs'] == []


def test_report_deterministic_under_record_and_reference_order():
    records = [
        record('a', keyword='a'),
        record('b', keyword='a'),
        record('x', ['b', 'a']),
        record('y', ['a', 'b']),
    ]
    assert analyze(Graph(records)) == analyze(Graph(list(reversed(records))))


def test_script_embedding_cannot_escape_data():
    r = record('x')
    r['comment'] = '</script><script>alert(1)</script>'
    html = render_html(Graph([r]), {}, [])
    assert r['comment'] not in html
    assert '\\u003c/script>' in html
    assert '<script src' not in html


def test_cli_manifest_binding_output_preservation_and_query(tmp_path, capsys):
    source = {
        'corpus_id': 'fixture',
        'version_id': 'v1',
        'revision': 'abc',
        'file': 'set.mm',
        'sha256': '123',
    }
    snapshot = tmp_path / 'input'
    snapshot.mkdir()
    (snapshot / 'statements.jsonl').write_text(json.dumps(record('x')) + '\n')
    (snapshot / 'sections.json').write_text('[]')
    (snapshot / 'inventory.json').write_text(
        json.dumps(
            {
                'schema': 'se-math-ops/metamath-inventory/0.1.0',
                'source': source,
                'validation': {'not_checked': 'Proof correctness'},
            }
        )
    )
    manifest = tmp_path / 'manifest.toml'
    manifest.write_text(
        'corpus_id="fixture"\nversion_id="v1"\nrevision="abc"\n'
        '[[file]]\npath="set.mm"\nsha256="123"\n'
    )
    output = tmp_path / 'output'
    args = [
        '--input',
        str(snapshot),
        '--manifest',
        str(manifest),
        '--output',
        str(output),
    ]
    assert main(args) == 0
    assert (output / 'observatory.html').is_file()
    report = json.loads((output / 'analysis.json').read_text())
    assert len(report['input_sha256']['statements.jsonl']) == 64
    with pytest.raises(FileExistsError):
        main(args)
    assert main(['--input', str(snapshot), '--label', 'x']) == 0
    assert 'distances' in capsys.readouterr().out
    manifest.write_text(manifest.read_text().replace('abc', 'different'))
    with pytest.raises(ValueError, match='identity'):
        main([*args[:-1], str(tmp_path / 'other')])
    assert not (tmp_path / 'other').exists()
    inventory = snapshot / 'inventory.json'
    inventory.write_text('{"schema":"other-corpus"}')
    with pytest.raises(ValueError, match='adapter'):
        load_snapshot(snapshot)
