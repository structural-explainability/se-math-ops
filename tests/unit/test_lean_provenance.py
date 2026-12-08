from pathlib import Path

from se_math_ops.provenance.lean import (
    citations,
    parse_bibliography,
    parse_header,
    parse_theorem_list,
    split_names,
)

MINILIB = Path(__file__).parents[1] / "fixtures" / "minilib"


def test_split_names_variants():
    assert split_names("A B, C D and E F.") == ("A B", "C D", "E F")
    assert split_names("A, B, and C") == ("A", "B", "C")
    assert split_names("A & B") == ("A", "B")
    # WHY: other phrasing is kept verbatim, never interpreted.
    assert split_names("based on code by X") == ("based on code by X",)


def test_parse_header_multiline_authors():
    h = parse_header(
        "\nCopyright (c) 2020 Ada Example, Brook Sample. All rights reserved.\n"
        "Released under Apache 2.0 license as described in the file LICENSE.\n"
        "Authors: Ada Example, Brook Sample,\n  Cy Third & Dee Fourth\n"
    )
    assert h.copyright_years == (2020,)
    assert h.copyright_holders == ("Ada Example", "Brook Sample")
    assert h.authors == ("Ada Example", "Brook Sample", "Cy Third", "Dee Fourth")
    assert h.license == "Apache 2.0"
    assert h.first_year == 2020


def test_parse_header_year_range_and_missing():
    h = parse_header("Copyright (c) 2018-2021 Org Name. All rights reserved.\n")
    assert h.copyright_years == (2018, 2021)
    assert h.copyright_holders == ("Org Name",)
    assert h.authors == ()
    assert parse_header("").first_year is None


def test_bibliography_and_citations():
    bib = parse_bibliography((MINILIB / "docs" / "references.bib").read_text("utf-8"))
    assert set(bib) == {"author2001", "unused2010"}
    assert bib["author2001"].title == "Orders and Lattices"
    assert bib["author2001"].year == "2001"
    assert bib["unused2010"].title == "Unused"
    assert bib["unused2010"].year == "2010"
    resolved, unresolved = citations(
        "See [T][author2001], [author2001], [X][missingKey] and R[X][Y].", set(bib)
    )
    assert resolved == {"author2001"}
    assert unresolved == {"missingKey"}


def test_theorem_list():
    entries = parse_theorem_list((MINILIB / "docs" / "100.yaml").read_text("utf-8"))
    by_key = {e.key: e for e in entries}
    assert list(by_key) == ["1", "2", "3", "4"]
    assert by_key["1"].decls == ["Toy.Order.double_zero"]
    assert by_key["2"].authors == "Brook Sample"
    assert by_key["3"].decls == [] and by_key["3"].has_external_link
    assert by_key["4"].decls == ["Toy.Group.in_group", "Toy.Order.missing"]
    wiki = parse_theorem_list((MINILIB / "docs" / "1000.yaml").read_text("utf-8"))
    assert [(e.key, e.decls) for e in wiki] == [("Q42", ["Global.fact"]), ("Q43", [])]
