from pathlib import Path

import pytest

from se_math_ops.normalization.lean import LeanScanError, module_name, scan, strip

MINILIB = Path(__file__).parents[1] / "fixtures" / "minilib"


def scan_fixture(rel: str):
    return scan(rel, (MINILIB / rel).read_text(encoding="utf-8"))


def test_module_name():
    assert module_name("Mathlib/Order/Basic.lean") == "Mathlib.Order.Basic"
    with pytest.raises(LeanScanError):
        module_name("README.md")


def test_strip_keeps_offsets_and_blanks_comments_and_strings():
    text = 'a -- c\n/- x /- y -/ z -/ b "s -- t" \'"\' h\'\n'
    code, docs, header = strip(text)
    assert len(code) == len(text)
    assert code.count("\n") == text.count("\n")
    assert "c" not in code.split("\n")[0][1:]
    assert "y" not in code and "z" not in code
    assert "t" not in code.split("b", 1)[1].split("h")[0]
    assert "h'" in code  # identifier prime survives
    assert docs == []
    assert header == ""


def test_strip_collects_docs_and_header():
    text = "/-\nCopyright\n-/\n/-! # Title -/\n/-- doc -/\ndef x := 1\n"
    _, docs, header = strip(text)
    assert "Copyright" in header
    assert [d.kind for d in docs] == ["module", "doc"]
    assert docs[0].line == 4


def test_unterminated_comment_raises():
    with pytest.raises(LeanScanError, match="unterminated block comment"):
        strip("/- never closed")
    with pytest.raises(LeanScanError, match="unterminated string"):
        strip('def s := "open')


def test_scan_order_basic():
    f = scan_fixture("Mathlib/Order/Basic.lean")
    assert f.module == "Mathlib.Order.Basic"
    assert f.uses_module_system
    assert f.title == "Basic order facts"
    assert [(i.module, i.public, i.meta) for i in f.imports] == [
        ("Batteries.Tactic.Basic", True, False),
        ("Aesop", True, True),
    ]
    decls = {(d.kind, d.name) for d in f.declarations}
    assert ("def", "Toy.Order.double") in decls
    assert ("theorem", "Toy.Order.double_zero") in decls
    assert ("lemma", "Toy.Order.string_lemma") in decls
    assert ("theorem", "Toy.Order.char_lemma") in decls
    assert ("instance", "Toy.Order.instNamed") in decls
    assert ("instance", None) in decls
    assert ("example", None) in decls
    assert ("theorem", "Global.fact") in decls
    names = {d.name for d in f.declarations}
    assert "Toy.Order.commented_out" not in names
    assert "Toy.Order.still_comment" not in names
    by_name = {d.name: d for d in f.declarations if d.name}
    assert by_name["Toy.Order.double"].has_doc
    assert not by_name["Toy.Order.double_zero"].has_doc
    assert by_name["Toy.Order.double_zero"].attributes == "@[simp]"
    assert by_name["Toy.Order.hidden"].modifiers == ("private", "noncomputable")
    assert by_name["Toy.Order.double"].line == 22
    assert f.sorry_count == 0


def test_scan_partial_end_keeps_outer_namespace():
    f = scan_fixture("Mathlib/Algebra/Group/Defs.lean")
    names = {d.name: d for d in f.declarations if d.name}
    assert "Toy.Group.Inner.MyGroup" in names
    assert names["Toy.Group.Inner.MyGroup"].kind == "class"
    assert names["Toy.Group.Inner.MyGroup"].has_doc
    assert "Toy.Group.Inner.Pair" in names
    assert "Toy.Group.in_group" in names
    assert "uses_sorry" in names
    assert f.sorry_count == 1


def test_deprecated_module_stub():
    f = scan_fixture("Mathlib/Order/Old.lean")
    assert f.deprecated_module
    assert f.header_comment == ""
    assert f.declarations == []
