"""End-to-end: registry -> acquisition -> inventory -> observatory page."""

import hashlib
import json
import re

import pytest

from se_math_ops import cli
from se_math_ops.acquisition import acquire as acq
from se_math_ops.acquisition.registry import load_registry
from se_math_ops.paths import Layout

REGISTRY = """
registry_version = "test"

[[corpus]]
id = "metamath-set-mm"
title = "Fixture Metamath"
status = "implemented"
representation = "formal proofs"
adapter = "metamath"
upstream = "https://example.org/fixture"
license = "CC0-1.0"
license_evidence = "fixture"
redistribution = "permitted"

[[corpus.version]]
id = "fixture-v1"
revision = "0000000000000000000000000000000000000000"
revision_date = "2026-12-07T00:00:00Z"

[[corpus.version.file]]
path = "set.mm"
url = "https://example.org/set.mm"
bytes = {size}
git_blob_sha1 = "{blob}"
role = "source"
"""


@pytest.fixture
def repo(tmp_path, mini_bytes):
    blob = hashlib.sha1(
        b"blob %d\0" % len(mini_bytes) + mini_bytes, usedforsecurity=False
    ).hexdigest()
    (tmp_path / "configs").mkdir()
    (tmp_path / "configs" / "corpora.toml").write_text(
        REGISTRY.format(size=len(mini_bytes), blob=blob), encoding="utf-8"
    )
    layout = Layout(tmp_path)
    corpus = load_registry(layout.registry).get("metamath-set-mm")
    acq.acquire(
        layout, corpus, corpus.version(), fetcher=lambda url: iter([mini_bytes])
    )
    return tmp_path


def test_inventory_and_observatory(repo, capsys):
    root = str(repo)
    assert cli.main(["--root", root, "corpus", "verify", "metamath-set-mm"]) == 0
    assert cli.main(["--root", root, "metamath", "inventory"]) == 0
    derived = repo / "corpus" / "derived" / "metamath-set-mm" / "fixture-v1"
    summary = json.loads((derived / "inventory.json").read_text(encoding="utf-8"))

    assert (
        summary["source"]["sha256"]
        == hashlib.sha256(
            (
                repo / "corpus" / "raw" / "metamath-set-mm" / "fixture-v1" / "set.mm"
            ).read_bytes()
        ).hexdigest()
    )
    kinds = summary["counts"]["by_kind"]
    assert kinds == {
        "assertion-axiom": 2,
        "assertion-theorem": 3,
        "hypothesis": 7,
        "syntax-axiom": 1,
    }
    top = {r["label"]: r["references"] for r in summary["most_referenced"]}
    assert top["a1i"] == 1  # cited by the compressed proof of a1ii
    assert top["mp"] == 1
    a = summary["attribution"]
    names = {c["name"] for c in a["contributors"]}
    assert names == {"TO", "Tester One", "Second Person", "Third Person"}
    assert a["bibliography_tags"] == [["Lukasiewicz", 1]]
    assert a["timeline"]["2016"] == {"revised or shortened": 1}

    records = [
        json.loads(line)
        for line in (derived / "statements.jsonl")
        .read_text(encoding="utf-8")
        .splitlines()
    ]
    # Disjoint-variable pairs go to their own file; the fixture declares none.
    assert (derived / "disjoint.jsonl").read_text(encoding="utf-8") == ""
    a1i = next(r for r in records if r["label"] == "a1i")
    assert a1i["cross_references"] == ["ax-1"]
    assert a1i["new_usage_discouraged"] is True
    assert a1i["section"] == [0, 2]

    assert cli.main(["--root", root, "observatory", "build"]) == 0
    explore = repo / "docs" / "en" / "explore" / "metamath"
    html = (explore / "inventory.html").read_text(encoding="utf-8")
    assert '"label":"a1i"' in html
    assert "<script src" not in html  # self-contained, no external scripts
    md = (explore / "index.md").read_text(encoding="utf-8")
    assert "Proofs were **not** re-verified" in md
    # Every table row has exactly two cells (unescaped "|" would split one).
    for row in (line for line in md.splitlines() if line.startswith("| ")):
        cells = re.split(r"(?<!\\)\|", row.strip())[1:-1]
        assert len(cells) == 2, row
    out = capsys.readouterr().out
    assert "Structural validation: passed" in out


def test_inventory_refuses_unverified_bytes(repo, capsys):
    raw = repo / "corpus" / "raw" / "metamath-set-mm" / "fixture-v1" / "set.mm"
    raw.write_bytes(raw.read_bytes() + b"\n")
    assert cli.main(["--root", str(repo), "metamath", "inventory"]) == 1
    assert "Acquire and verify" in capsys.readouterr().err


def test_status_and_list(repo, capsys):
    assert cli.main(["status"]) == 0
    assert cli.main(["--root", str(repo), "corpus", "list"]) == 0
    assert cli.main(["--root", str(repo), "corpus", "plan", "metamath-set-mm"]) == 0
    out = capsys.readouterr().out
    assert "planned" in out and "implemented" in out
    assert "Would download 0 bytes" in out


def test_unknown_corpus_is_reported(repo, capsys):
    assert cli.main(["--root", str(repo), "corpus", "plan", "nope"]) == 2
    assert "Unknown corpus" in capsys.readouterr().err
