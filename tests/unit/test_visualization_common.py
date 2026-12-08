"""Tests for the shared observatory page helpers."""

from se_math_ops.visualization.common import THEME_SCRIPT, with_theme


def test_with_theme_adds_script_once_to_head() -> None:
    """The theme script goes in the head, once, before the body."""
    page = "<html><head><title>t</title></head><body></head></body></html>"
    out = with_theme(page)
    assert out.count(THEME_SCRIPT) == 1
    assert out.index(THEME_SCRIPT) < out.index("<body>")


def test_theme_script_reads_site_palette_and_follows_system_otherwise() -> None:
    """The script reads the site's stored palette and loads nothing external."""
    assert ".__palette" in THEME_SCRIPT
    assert '"slate"' in THEME_SCRIPT and '"default"' in THEME_SCRIPT
    assert "(prefers-color-scheme)" in THEME_SCRIPT
    assert "src=" not in THEME_SCRIPT
