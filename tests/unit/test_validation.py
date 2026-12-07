from se_math_ops.normalization.metamath import parse
from se_math_ops.verification.metamath import validate


def test_fixture_passes_structural_validation(mini_text):
    report = validate(parse(mini_text))
    assert report.ok
    assert report.checks["duplicate_labels"] == 0
    assert report.checks["incomplete_proofs"] == 1
    assert report.warnings and "unfinished" in report.warnings[0]
    assert "not checked" in report.as_dict()["not_checked"].lower()


def test_forward_reference_is_an_error():
    db = parse("$c |- a $.\nt $p |- a $= later $.\nlater $a |- a $.")
    report = validate(db)
    assert not report.ok
    assert "not defined earlier" in report.errors[0]


def test_duplicate_label_is_an_error():
    report = validate(parse("$c |- a $.\nx $a |- a $.\nx $a |- a $."))
    assert not report.ok
    assert report.checks["duplicate_labels"] == 1
