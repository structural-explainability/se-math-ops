from se_math_ops.provenance.metamath import Credit, parse_attribution


def test_credits_roles_names_and_dates():
    a = parse_attribution(
        "Modus ponens.  (Contributed by TO, 3-Mar-2003.)  (Revised by Second\n"
        "     Person and Third Person, 4-Apr-2014.)"
    )
    assert a.credits == (
        Credit("contributed", "TO", "2003-03-03"),
        Credit("revised", "Second Person", "2014-04-04"),
        Credit("revised", "Third Person", "2014-04-04"),
    )


def test_proof_shortened_role():
    a = parse_attribution("(Proof shortened by Wolf Lammen, 6-Nov-2012.)")
    assert a.credits == (Credit("proof shortened", "Wolf Lammen", "2012-11-06"),)


def test_invalid_date_is_kept_without_iso():
    a = parse_attribution("(Contributed by NM, 31-Feb-1999.)")
    assert a.credits == (Credit("contributed", "NM", ""),)


def test_tags_cross_references_and_flags():
    a = parse_attribution(
        "Axiom [Lukasiewicz] p. 1.  See ~ mp and ~ ax-1 .  [Lukasiewicz] again. "
        "(New usage is discouraged.) (Proof modification is discouraged.)"
    )
    assert a.bibliography_tags == ("Lukasiewicz",)
    assert a.cross_references == ("mp", "ax-1")
    assert a.new_usage_discouraged
    assert a.proof_modification_discouraged


def test_empty_comment():
    a = parse_attribution("")
    assert a.credits == ()
    assert not a.new_usage_discouraged
