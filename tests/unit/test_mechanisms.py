import pytest

from se_math_ops.exploration.mechanisms import (
    boolean_check,
    constructions,
    interface_signature,
    main,
    parse_boolean,
    reachable,
)
from se_math_ops.visualization.mechanisms_page import render_html


def record(label, math='ph', refs=(), hyps=(), keyword='p'):
    return {
        'label': label,
        'math': math,
        'proof_references': list(refs),
        'essential_hypotheses': list(hyps),
        'keyword': keyword,
        'kind': 'assertion-theorem',
        'typecode': '|-',
        'section': [0],
        'line': 1,
        'comment': '',
    }


def test_boolean_entailment_counterexample_and_vacuity():
    result = boolean_check(['ph', '( ph -> ps )'], 'ps')
    assert result['valuations'] == 4
    assert result['satisfying_hypotheses'] == 1
    assert not result['vacuous']
    assert not result['counterexamples']
    failed = boolean_check(['( ph -> ps )'], '( ps -> ph )')
    assert failed['counterexamples'] == [{'ph': False, 'ps': True}]
    assert boolean_check(['ph', '-. ph'], 'ps')['vacuous']


def test_parser_bounds_unsupported_and_associative_conjunction():
    assert boolean_check([], '( ph /\\ ps /\\ ch )')['valuations'] == 8
    assert boolean_check([], '( ph /\\ ps )', limit=1)['status'] == 'bounded-out'
    for text in ('A. x ph', '( A e. B )', '( ph -> ps', 'ph ps'):
        assert boolean_check([], text)['status'] == 'unsupported'
    with pytest.raises(ValueError):
        parse_boolean('')


def test_truth_matching_generic_transport_and_xor():
    assert not boolean_check(
        ['( ph <-> F. )', '( ps <-> T. )', '( ch <-> F. )', '( th <-> T. )'],
        '( ( ch <-> ph ) /\\ ( th <-> ps ) )',
    )['counterexamples']
    result = boolean_check(['( ph <-> ze )', '( ch <-> ph )'], '( ch <-> ze )')
    assert not result['counterexamples']
    assert not boolean_check(['( ph \\/_ ze )', '( ch <-> ph )'], '( ch \\/_ ze )')[
        'counterexamples'
    ]
    assert boolean_check(['( ph \\/_ ze )', '( ch <-> ph )'], '( ch <-> ze )')[
        'counterexamples'
    ]


def test_displayed_composition_and_quantifier_countermodel():
    result = boolean_check(['( T. -> ph )', '( ph -> ( T. -> ch ) )'], 'ch')
    assert result['satisfying_hypotheses'] == 1
    assert not result['counterexamples']
    gamma, p, q = [True, False], [True, True], [True, False]
    assert all(not gamma[i] or p[i] == q[i] for i in range(2))
    assert not (not gamma[0] or all(p) == all(q))


def test_typed_renaming_preserves_joint_variable_correspondence():
    rows = {'h1': record('h1', '( ph -> ps )'), 'h2': record('h2', '( ch -> th )')}
    a = record('a', '( ps -> ph )', hyps=['h1'])
    b = record('b', '( th -> ch )', hyps=['h2'])
    types = dict.fromkeys(['ph', 'ps', 'ch', 'th'], 'wff')
    assert interface_signature(a, rows, types, rename=True) == interface_signature(
        b, rows, types, rename=True
    )
    b['math'] = '( ch -> th )'
    assert interface_signature(a, rows, types, rename=True) != interface_signature(
        b, rows, types, rename=True
    )


def test_all_family_members_preserved_and_cycle_safe_path():
    rows = {
        x: record(x, refs=refs)
        for x, refs in [
            ('a', []),
            ('b', []),
            ('x', ['a', 'b']),
            ('y', ['b', 'a']),
            ('z', ['a', 'b']),
        ]
    }
    result = constructions(rows, {0: 'Fixture'})
    assert result['families'][0]['members'] == ['x', 'y', 'z']
    assert result['member_count'] == 3
    rows['a']['proof_references'] = ['x']
    assert reachable('x', rows, 'b')['witness_path'] == ['x', 'b']
    assert reachable('x', rows)['reachable_count'] == 2


def test_script_escape_and_refusal_to_replace_runs(tmp_path):
    html = render_html({'comment': '</script><script>oops</script>'}, 0)
    assert '</script><script>oops' not in html
    assert '\\u003c/script>' in html
    destination = (
        tmp_path
        / 'exploratory/investigations/mo-009a-recurring-constructions/runs/existing'
    )
    destination.mkdir(parents=True)
    with pytest.raises(FileExistsError):
        main(['--root', str(tmp_path), '--run', 'existing'])
    with pytest.raises(SystemExit):
        main(['--root', str(tmp_path), '--run', '../unsafe'])
