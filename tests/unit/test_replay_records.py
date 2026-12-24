"""Tests for scripts/replay_records.py."""

import importlib.util
import json
from pathlib import Path
import sys

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "replay_records", ROOT / "scripts" / "replay_records.py"
)
assert spec and spec.loader
replay = importlib.util.module_from_spec(spec)
# WHY: dataclasses look the module up by name while the class is created.
sys.modules["replay_records"] = replay
spec.loader.exec_module(replay)


def test_records_name_existing_scripts_and_recorded_files() -> None:
    """Every listed run points at a script and at recorded files in the repo."""
    runs, hash_lists = replay.load(replay.RECORDS)
    assert len({r.name for r in runs}) == len(runs)
    for run in runs:
        assert (ROOT / run.script).is_file(), run.name
        assert not any("{" in a for a in run.args), run.name
        if run.recorded:
            assert run.files[0] == "evidence.json", run.name
            assert run.output.as_posix() in run.args, run.name
            for name in run.files:
                assert (ROOT / run.recorded / name).is_file(), run.name
    assert hash_lists
    assert all((ROOT / p).is_file() for p in hash_lists)


@pytest.mark.parametrize(
    ("recorded", "status"),
    [
        ({"code_sha256": {"a.py": "new"}, "result": 1}, "ok"),
        ({"code_sha256": {"a.py": "old"}, "result": 1}, "hash-only"),
        ({"code_sha256": {"a.py": "new"}, "result": 2}, "changed"),
    ],
)
def test_compare_separates_hash_drift_from_changed_results(
    tmp_path: Path, recorded: dict, status: str
) -> None:
    """Only hash fields differing is reported as hash-only."""
    new, old = tmp_path / "new", tmp_path / "old"
    new.mkdir()
    old.mkdir()
    (new / "evidence.json").write_text(
        json.dumps({"code_sha256": {"a.py": "new"}, "result": 1}), encoding="utf-8"
    )
    (old / "evidence.json").write_text(json.dumps(recorded), encoding="utf-8")
    assert replay.compare(new, old, ("evidence.json",)) == status


def test_compare_never_excuses_other_differences(tmp_path: Path) -> None:
    """A missing file, or rows that differ under equal evidence, is a change."""
    new, old = tmp_path / "new", tmp_path / "old"
    files = ("evidence.json", "rows.jsonl")
    for folder in (new, old):
        folder.mkdir()
        (folder / "evidence.json").write_text("{}", encoding="utf-8")
    assert replay.compare(new, old, files) == "changed"
    (new / "rows.jsonl").write_text("1", encoding="utf-8")
    (old / "rows.jsonl").write_text("2", encoding="utf-8")
    assert replay.compare(new, old, files) == "changed"


def test_replay_ignores_stale_output_and_reports_failure(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """Output left by an earlier replay cannot make a failing script pass."""
    monkeypatch.chdir(tmp_path)
    Path("bad.py").write_text("raise SystemExit(1)", encoding="utf-8")
    run = replay.Run("z", Path("bad.py"), (), Path("old"), ("evidence.json",))
    run.output.mkdir(parents=True)
    (run.output / "evidence.json").write_text("{}", encoding="utf-8")
    assert replay.replay(run) == "failed"
    assert not run.output.exists()
