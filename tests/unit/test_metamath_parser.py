import pytest

from se_math_ops.normalization.metamath import (
    MetamathSyntaxError,
    iter_assertions,
    parse,
    section_path,
)


def by_label(db):
    return {s.label: s for s in db.statements}


def test_counts_declarations_and_statements(mini_text):
    db = parse(mini_text)
    assert db.constants == 5
    assert db.variables == 3
    labels = [s.label for s in db.statements]
    assert labels == [
        "wph",
        "wps",
        "wch",
        "wi",
        "ax-1",
        "mp.min",
        "mp.maj",
        "mp",
        "a1i.1",
        "a1i",
        "a1ii.1",
        "a1ii",
        "unfinished",
    ]
    assert db.max_scope_depth == 1


def test_sections_are_nested_by_marker(mini_text):
    db = parse(mini_text)
    titles = [(s.level, s.title, s.parent) for s in db.sections]
    assert titles == [
        ("part", "PROPOSITIONAL FRAGMENT", None),
        ("section", "Axioms", 0),
        ("section", "Theorems", 0),
    ]
    s = by_label(db)
    assert section_path(db, s["wi"]) == ["PROPOSITIONAL FRAGMENT"]
    assert section_path(db, s["mp"]) == ["PROPOSITIONAL FRAGMENT", "Axioms"]
    assert section_path(db, s["a1i"]) == ["PROPOSITIONAL FRAGMENT", "Theorems"]


def test_statement_fields(mini_text):
    s = by_label(parse(mini_text))
    assert s["wi"].keyword == "a"
    assert s["wi"].typecode == "wff"
    assert s["ax-1"].math == "( ph -> ( ps -> ph ) )"
    assert s["mp"].essential_hypotheses == ("mp.min", "mp.maj")
    assert s["a1i"].essential_hypotheses == ("a1i.1",)
    assert "Modus ponens." in s["mp"].comment
    assert s["wph"].comment == ""  # hypotheses carry no description


def test_normal_and_compressed_proofs(mini_text):
    s = by_label(parse(mini_text))
    assert s["a1i"].proof_format == "normal"
    assert s["a1i"].proof_references == ("wph", "wps", "wi", "a1i.1", "ax-1", "mp")
    assert s["a1i"].proof_steps == 9
    assert s["a1ii"].proof_format == "compressed"
    assert s["a1ii"].proof_references == ("a1i",)
    assert s["a1ii"].proof_steps == 4
    assert s["unfinished"].proof_incomplete
    assert not s["a1i"].proof_incomplete


def test_iter_assertions(mini_text):
    labels = [s.label for s in iter_assertions(parse(mini_text))]
    assert labels == ["wi", "ax-1", "mp", "a1i", "a1ii", "unfinished"]


@pytest.mark.parametrize(
    ("text", "message"),
    [
        ("$( never closed", "Unterminated comment"),
        ("$c a $.\n${\n", "not closed"),
        ("$}", "Unmatched"),
        ("x $a |- a", "Unterminated statement"),
        ("$a |- a $.", "without a label"),
        ("x y $a |- a $.", "not followed"),
        ("x $p |- a $.", r"has no '\$='"),
        ("x $q a $.", "Unknown keyword"),
        ("dangling", "Dangling label"),
    ],
)
def test_syntax_errors(text, message):
    with pytest.raises(MetamathSyntaxError, match=message):
        parse(text)


def test_line_numbers(mini_text):
    s = by_label(parse(mini_text))
    lines = mini_text.splitlines()
    for label in ("wi", "mp", "a1ii", "unfinished"):
        assert lines[s[label].line - 1].lstrip().startswith(label + " ")


DISJOINT_DB = """
$c wff |- -> ( ) $.
$v x y z w $.
wx $f wff x $.
wy $f wff y $.
wz $f wff z $.
ww $f wff w $.
$d x w $.
${
  $d x y z $.
  ax-a $a |- ( x -> y ) $.
  ${
    h1 $e |- z $.
    ax-b $a |- x $.
  $}
$}
ax-c $a |- ( x -> y ) $.
ax-d $a |- ( x -> w ) $.
"""


def test_mandatory_disjoint_pairs_follow_scope_and_variables():
    db = parse(DISJOINT_DB)
    # Only pairs among the assertion's own variables; the global (x, w)
    # does not apply because w does not occur.
    assert db.disjoint["ax-a"] == (("x", "y"),)
    # A variable of an essential hypothesis is mandatory too.
    assert db.disjoint["ax-b"] == (("x", "z"),)
    # The scoped $d ends with its scope; the global one stays active.
    assert "ax-c" not in db.disjoint
    assert db.disjoint["ax-d"] == (("w", "x"),)
    assert db.disjoint_declarations == 2
