import json
from pathlib import Path
import re

from se_math_ops.exploration import lean_inventory
from se_math_ops.visualization import mathlib_page

MINILIB = Path(__file__).parents[1] / "fixtures" / "minilib"
SOURCE = {
    "corpus_id": "mathlib",
    "corpus_title": "Mini",
    "version_id": "v1",
    "upstream": "https://example.org",
    "revision": "0123456789abcdef0123456789abcdef01234567",
    "revision_date": "2026-12-07T00:00:00Z",
    "license": "Apache-2.0",
    "retrieved_at": "2026-12-07T00:00:00Z",
    "files": 9,
    "bytes": 1,
    "pins_sha256": "0" * 64,
    "checksums_sha256": "0" * 64,
    "lean_toolchain": "leanprover/lean4:v0.0.0",
}


def build():
    paths = sorted(p.relative_to(MINILIB).as_posix() for p in MINILIB.rglob("*.lean"))
    return lean_inventory.build_inventory(MINILIB, paths, SOURCE)


def test_inventory_on_fixture(tmp_path):
    summary, modules, declarations, report = build()
    assert report.ok, report.errors
    c = summary["counts"]
    assert c["modules"] == 6
    assert c["deprecated_module_stubs"] == 1
    assert c["external_imports_by_package"] == {"Batteries": 1, "Aesop": 1}
    assert c["cited_bibliography_entries"] == 1
    assert summary["validation"]["checks"]["modules_reachable_from_roots"] == 6
    assert summary["validation"]["checks"]["sorry_or_admit_tokens"] == 1
    assert any("missingKey" in w for w in summary["validation"]["warnings"])

    authors = {a["name"]: a for a in summary["attribution"]["authors"]}
    assert authors["Ada Example"]["files"] == 2
    assert authors["Ada Example"]["first"] == "2018"
    assert "Dee Fourth" in authors

    t100 = summary["theorem_lists"]["100"]
    assert (t100["entries"], t100["with_mathlib_decl"], t100["located_in_scan"]) == (
        4,
        3,
        2,
    )
    assert t100["external_only"] == 1
    located = {r["key"]: r["decls"] for r in t100["rows"]}
    assert located["2"][0]["path"] == "Archive/Toy.lean"
    assert located["4"][1] == {
        "name": "Toy.Order.missing",
        "module": "",
        "path": "",
        "line": 0,
    }
    assert summary["theorem_lists"]["1000"]["located_in_scan"] == 1

    areas = {a["name"] for a in summary["areas"]}
    assert {"Order", "Algebra", "Archive", "(root)"} <= areas
    chain = [m for m, _ in summary["longest_chain"]]
    assert chain[0] not in {"Mathlib", "Archive"}
    assert chain[-1] == "Mathlib.Order.Basic"
    by_path = {d["path"]: d for d in summary["directories"]}
    assert by_path["Mathlib/Order"]["modules"] == 2

    assert {m["module"] for m in modules} == {
        "Mathlib",
        "Archive",
        "Mathlib.Order.Basic",
        "Mathlib.Order.Old",
        "Mathlib.Algebra.Group.Defs",
        "Archive.Toy",
    }
    assert any(d["name"] == "Toy.Order.double" and d["has_doc"] for d in declarations)

    written = lean_inventory.write_inventory(tmp_path, summary, modules, declarations)
    assert {p.name for p in written} == {
        "modules.jsonl",
        "declarations.jsonl",
        "inventory.json",
        "validation.json",
    }
    assert (
        json.loads((tmp_path / "inventory.json").read_text("utf-8"))["schema"]
        == lean_inventory.SCHEMA
    )


def test_pages_on_fixture(tmp_path):
    summary, *_ = build()
    md, html = mathlib_page.write_pages(tmp_path, summary)
    text = md.read_text(encoding="utf-8")
    # Every Markdown table row has exactly two cells (no stray pipes).
    for line in text.splitlines():
        if line.startswith("| ") and not line.startswith("| ---"):
            assert len(re.findall(r"(?<!\\)\|", line)) == 3, line
    assert "not** elaborated" in text
    page = html.read_text(encoding="utf-8")
    assert "/*DATA*/" not in page and "/*CSS*/" not in page
    assert (
        "</script>"
        not in page.split('type="application/json">', 1)[1].split("</script>", 1)[0]
    )
    data = json.loads(
        page.split('type="application/json">', 1)[1].split("</script>", 1)[0]
    )
    assert data["source_url"].endswith("/{path}#L{line}")
    assert SOURCE["revision"] in data["source_url"]
