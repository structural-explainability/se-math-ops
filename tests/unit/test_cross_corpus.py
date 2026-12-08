import hashlib
import json

import pytest

from se_math_ops.exploration.cross_corpus import (
    candidates,
    compare_artifact_lists,
    main,
    select_named,
    source_excerpt,
)
from se_math_ops.visualization.cross_corpus_page import render_html


def test_select_hashes_all_bytes_but_retains_only_selected_declarations(tmp_path):
    path = tmp_path / 'records.jsonl'
    path.write_text(
        '\n'.join(
            json.dumps(x)
            for x in [
                {'name': 'wanted', 'value_refs': ['other']},
                {'name': 'other', 'value_refs': []},
                {'name': 'Generated._proof_1', 'value_refs': []},
            ]
        )
        + '\n',
        encoding='utf-8',
    )
    rows, checksum = select_named(path, {'wanted'}, prefixes=('Generated.',))
    assert set(rows) == {'wanted', 'Generated._proof_1'}
    assert checksum == hashlib.sha256(path.read_bytes()).hexdigest()
    path.write_text('{"name":"same"}\n{"name":"same"}\n')
    with pytest.raises(ValueError, match='Duplicate'):
        select_named(path, {'same'})


def test_artifact_list_comparison_distinguishes_missing_and_changed(tmp_path):
    left, right = tmp_path / 'a.tsv', tmp_path / 'b.tsv'
    left.write_text('path\tbytes\tsha256\na\t1\tx\nb\t2\ty\nc\t3\tz\n')
    right.write_text('path\tbytes\tsha256\na\t1\tx\nb\t2\tw\nd\t4\tv\n')
    result = compare_artifact_lists(left, right)
    assert result['shared_artifacts'] == 2
    assert result['different'] == ['b']
    assert result['only_in_verification_run'] == ['c']
    assert result['only_in_dependency_run'] == ['d']


def test_source_excerpt_preserves_numbered_evidence(tmp_path):
    (tmp_path / 'example.lean').write_text('one\ntwo\nthree\n')
    result = source_excerpt(tmp_path, 'example.lean', [(2, 3)])
    assert result['excerpts'] == [
        {'first_line': 2, 'last_line': 3, 'text': 'two\nthree'}
    ]
    assert len(result['sha256']) == 64


def test_candidates_keep_correspondence_distinct_from_equivalence():
    proposals = candidates()
    assert len({p['id'] for p in proposals}) == 5
    assert all(p['metamath'] and p['lean'] and p['differences'] for p in proposals)
    assert 'formal translation' in proposals[0]['status']
    assert 'function type' in proposals[3]['title']


def test_html_escaping_and_existing_run_preservation(tmp_path):
    html = render_html({'text': '</script><script>alert(1)</script>'})
    assert '</script><script>alert' not in html
    assert '\\u003c/script>' in html
    (
        tmp_path
        / 'exploratory/investigations/mo-010b-cross-corpus-commutativity/runs/x'
    ).mkdir(parents=True)
    with pytest.raises(FileExistsError):
        main(['--root', str(tmp_path), '--run', 'x'])
