import pytest

from se_math_ops.exploration import lean_graph
from se_math_ops.normalization.lean import scan
from se_math_ops.provenance.lean import parse_header
from se_math_ops.verification.lean import validate


def library(sources: dict[str, str]):
    files = {}
    for path, text in sources.items():
        f = scan(path, text)
        files[f.module] = f
    return files


CHAIN = {
    "L.lean": "import L.C\nimport L.B\n",
    "L/A.lean": "/-\nCopyright (c) 2020 X. All rights reserved.\nAuthors: X\n-/\nimport Ext.Thing\n",
    "L/B.lean": "/-\nCopyright (c) 2021 Y. All rights reserved.\nAuthors: Y\n-/\nimport L.A\n",
    "L/C.lean": "/-\nCopyright (c) 2022 Z. All rights reserved.\nAuthors: Z\n-/\nimport L.B\nimport L.A\n",
}


def test_graph_metrics():
    graph = lean_graph.build(library(CHAIN), ("L",))
    assert graph.edges == 5
    assert graph.external == {"Ext": 1}
    assert not graph.cyclic and not graph.unresolved
    m = lean_graph.metrics(graph, chain_excludes=frozenset({"L"}))
    assert m.transitive_importers["L.A"] == 3
    assert m.transitive_imports["L.C"] == 2
    assert m.depth == {"L.A": 0, "L.B": 1, "L.C": 2, "L": 3}
    assert m.longest_chain == ["L.C", "L.B", "L.A"]


def test_validation_passes_on_clean_library():
    files = library(CHAIN)
    headers = {k: parse_header(f.header_comment) for k, f in files.items()}
    graph = lean_graph.build(files, ("L",))
    report = validate(
        files, headers, graph, root_modules=("L",), unresolved_citations={}
    )
    assert report.ok
    assert report.checks["modules_reachable_from_roots"] == 4
    assert report.checks["files_with_authors"] == 3
    # The aggregator root has no header and is reported, not failed.
    assert any("without a copyright header: L" in w for w in report.warnings)


def test_validation_reports_cycle_and_unresolved_import():
    files = library(
        {"L/A.lean": "import L.B\n", "L/B.lean": "import L.A\nimport L.Gone\n"}
    )
    graph = lean_graph.build(files, ("L",))
    assert set(graph.cyclic) == {"L.A", "L.B"}
    report = validate(
        files,
        {k: parse_header("") for k in files},
        graph,
        root_modules=("L",),
        unresolved_citations={"L.A": {"nowhere"}},
    )
    assert not report.ok
    assert any("do not resolve: L.B -> L.Gone" in e for e in report.errors)
    assert any("import cycle" in e for e in report.errors)
    assert any("root module L not in snapshot" in w for w in report.warnings)
    assert report.checks["unresolved_reference_links"] == 1
    with pytest.raises(ValueError, match="cycle"):
        lean_graph.metrics(graph)
