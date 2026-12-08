"""Tests for scripts/replay_records.py."""

import importlib.util
import json
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
spec = importlib.util.spec_from_file_location(
    "replay_records", ROOT / "scripts" / "replay_records.py"
)
assert spec and spec.loader
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)


def test_changelog_lists_recorded_commands_in_pairs() -> None:
    """Every investigation run in the changelog is followed by a check."""
    commands = replay.recorded_commands(ROOT / "CHANGELOG.md")
    assert commands
    runs = [c for c in commands if c.startswith("uv run python exploratory/")]
    checks = [c for c in commands if c.startswith('uv run python -c "import')]
    assert len(runs) == len(checks)


def test_compared_pairs_reads_both_compare_forms() -> None:
    """Single-file and per-name compares both yield evidence.json pairs."""
    single = (
        "uv run python -c \"import filecmp, sys; sys.exit(not filecmp.cmp("
        "'corpus/derived/checks/x/evidence.json', "
        "'exploratory/investigations/x/runs/v1/evidence.json', shallow=False))\""
    )
    per_name = (
        "uv run python -c \"import filecmp, sys; sys.exit(not all(filecmp.cmp("
        "f'corpus/derived/checks/y/{n}', "
        "f'exploratory/investigations/y/runs/v1/{n}', shallow=False) "
        "for n in ('evidence.json', 'y.html')))\""
    )
    for command in (single, per_name):
        ((left, right),) = replay.compared_pairs(command)
        assert left.name == "evidence.json" and right.name == "evidence.json"
        assert left.parts[0] == "corpus" and right.parts[0] == "exploratory"


@pytest.mark.parametrize(
    ("recorded", "status"),
    [
        ({"code_sha256": {"a.py": "old"}, "result": 1}, "hash-only"),
        ({"code_sha256": {"a.py": "new"}, "result": 2}, "changed"),
    ],
)
def test_diagnose_separates_hash_drift_from_changed_results(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, recorded: dict, status: str
) -> None:
    """Only hash fields differing is reported as hash-only."""
    monkeypatch.chdir(tmp_path)
    regen = tmp_path / "corpus/derived/checks/z"
    rec = tmp_path / "exploratory/z/runs/v1"
    regen.mkdir(parents=True)
    rec.mkdir(parents=True)
    (regen / "evidence.json").write_text(
        json.dumps({"code_sha256": {"a.py": "new"}, "result": 1}), encoding="utf-8"
    )
    (rec / "evidence.json").write_text(json.dumps(recorded), encoding="utf-8")
    command = (
        "uv run python -c \"import filecmp, sys; sys.exit(not filecmp.cmp("
        "'corpus/derived/checks/z/evidence.json', "
        "'exploratory/z/runs/v1/evidence.json', shallow=False))\""
    )
    assert replay.diagnose(command) == status


def test_diagnose_unparsed_compare_is_not_hash_only() -> None:
    """A compare the script cannot read is never excused as hash-only."""
    assert replay.diagnose("uv run python -c \"import filecmp; ...\"") == "changed"
