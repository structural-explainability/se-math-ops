import hashlib
import json

import pytest

from se_math_ops.cli import main
from se_math_ops.verification import lean_evidence as ev


def step(sid, tier, status="succeeded"):
    return {"id": sid, "tier": tier, "kind": "k", "status": status, "exit_code": 0}


def manifest(selected=("A", "B"), steps=None, **overrides):
    steps = (
        steps
        if steps is not None
        else [step("setup.elan", "setup"), step("A.x", "A"), step("B.y", "B")]
    )
    planned = {"A": ["A.x"], "B": ["B.y"], "C": ["C.z"], "D": ["D.w"]}
    tiers = []
    for tid, name in ev.TIER_NAMES.items():
        mine = [s for s in steps if s["tier"] == tid]
        status = ev._expected_tier_status(tid in selected, mine, len(planned[tid]))
        tiers.append(
            {
                "id": tid,
                "name": name,
                "selected": tid in selected,
                "status": status,
                "steps": planned[tid],
            }
        )
    data = {
        "schema": ev.SCHEMA,
        "run_id": "20261207T000000Z",
        "state": "finished",
        "corpus": {"id": "mathlib", "version": "v", "revision": "6ab08a03" * 5},
        "tiers_selected": list(selected),
        "tiers": tiers,
        "kernel_replayed": "B" in selected
        and next(t for t in tiers if t["id"] == "B")["status"] == "succeeded",
        "independent_kernel_checked": False,
        "axioms": {
            "cached": {
                "declarations_audited": 3,
                "expected_axioms": ["propext"],
                "unexpected_axiom_count": 1,
                "unexpected_axioms": [{"name": "X.bad", "unexpected": ["sorryAx"]}],
                "recorded_recomputed_difference_count": 0,
            }
        },
        "steps": steps,
        "files_sha256": {},
    }
    data.update(overrides)
    return data


def test_consistent_manifest_summarizes_tiers_apart():
    s = ev.summarize(manifest())
    assert s.ok, s.problems
    text = "\n".join(s.lines)
    assert (
        "Tier A (artifact-check): succeeded: cached build artifacts checked; "
        "proofs not re-checked by the kernel" in text
    )
    assert "Kernel replay: performed and passed (tier B)." in text
    assert "X.bad: sorryAx" in text


def test_axiom_differences_are_scoped_to_the_declarations_lean_checked():
    old = "\n".join(ev.summarize(manifest()).lines)
    assert "0 differences between recorded and recomputed axioms." in old
    data = manifest()
    data["axioms"]["cached"]["lean_api_checked"] = 2
    new = "\n".join(ev.summarize(data).lines)
    assert "0 differences in 2 declarations checked with Lean.collectAxioms." in new


def test_tier_a_alone_is_never_called_kernel_checked():
    data = manifest(selected=("A",), steps=[step("A.x", "A")])
    s = ev.summarize(data)
    assert s.ok, s.problems
    assert any("nothing in this run is kernel-checked" in line for line in s.lines)
    # A manifest claiming kernel replay without tier B is inconsistent.
    data["kernel_replayed"] = True
    assert "kernel_replayed disagrees with the tier B status" in ev.check(data)


def test_tier_status_must_follow_steps():
    data = manifest(steps=[step("A.x", "A", "failed"), step("B.y", "B")])
    assert ev.check(data) == []
    assert next(t for t in data["tiers"] if t["id"] == "A")["status"] == "failed"
    data["tiers"][0]["status"] = "succeeded"
    assert any("steps imply 'failed'" in p for p in ev.check(data))
    incomplete = manifest(steps=[step("A.x", "A")])
    assert (
        next(t for t in incomplete["tiers"] if t["id"] == "B")["status"] == "incomplete"
    )
    assert incomplete["kernel_replayed"] is False


def test_steps_of_unselected_tiers_and_bad_schema_are_reported():
    data = manifest(selected=("A",), steps=[step("A.x", "A"), step("B.y", "B")])
    data["schema"] = "other"
    problems = ev.check(data)
    assert any("unselected tier B" in p for p in problems)
    assert any("schema" in p for p in problems)


def test_file_checksums_are_confirmed(tmp_path):
    (tmp_path / "logs").mkdir()
    log = tmp_path / "logs" / "a.log"
    log.write_bytes(b"ok\n")
    data = manifest(files_sha256={"logs/a.log": hashlib.sha256(b"ok\n").hexdigest()})
    assert ev.check(data, tmp_path) == []
    log.write_bytes(b"changed\n")
    assert ev.check(data, tmp_path) == [
        "logs/a.log: checksum differs from the manifest"
    ]


def test_cli_reads_latest_run(tmp_path, capsys):
    root = tmp_path
    (root / "configs").mkdir()
    (root / "configs" / "corpora.toml").write_text(
        """
[[corpus]]
id = "mathlib"
title = "Mathlib"
status = "implemented"
representation = "r"
upstream = "u"
license = "Apache-2.0"
license_evidence = "e"
redistribution = "permitted"
[[corpus.version]]
id = "v1"
revision = "r"
[corpus.version.archive]
url = "https://example.org/a.tar.gz"
format = "tar.gz"
[corpus.version.pins]
path = "p.tsv"
source = "github:o/r"
include = [{ pattern = "*", role = "source" }]
""",
        encoding="utf-8",
    )
    assert main(["--root", str(root), "mathlib", "evidence"]) == 1
    assert "No verification evidence" in capsys.readouterr().out
    for run_id in ("20261206T000000Z", "20261207T000000Z"):
        run = root / "corpus" / "derived" / "mathlib" / "v1" / "verification" / run_id
        run.mkdir(parents=True)
        (run / ev.MANIFEST_NAME).write_text(
            json.dumps(manifest(run_id=run_id)), encoding="utf-8"
        )
    assert main(["--root", str(root), "mathlib", "evidence"]) == 0
    assert "Run 20261207T000000Z" in capsys.readouterr().out
    with pytest.raises(SystemExit):
        main(["--root", str(root), "mathlib", "evidence", "--bogus"])
