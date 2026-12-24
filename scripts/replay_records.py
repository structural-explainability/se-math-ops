"""Replay the recorded investigation runs listed in scripts/records.toml.

For each exploratory run, this script regenerates the output into an ignored
folder and compares it with the recorded files. It reports:

- ``ok``: the regenerated output matches the record byte for byte;
- ``hash-only``: the evidence differs only in ``code_sha256`` or
  ``input_sha256`` (for example after ``ruff format`` touched a script),
  so the results are unchanged and the run should be regenerated and
  noted in the changelog;
- ``changed``: results differ, which needs a reading before anything
  is re-recorded;
- ``failed``: the script itself did not finish.

It never starts a Lean run and never writes to a recorded run.

Usage (from the repository root):

    uv run python scripts/replay_records.py              # run and report
    uv run python scripts/replay_records.py --only mo-010e
    uv run python scripts/replay_records.py --jobs 4     # needs more memory
    uv run python scripts/replay_records.py --list       # print the runs
"""

import argparse
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
import filecmp
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tomllib

RECORDS = Path(__file__).with_name("records.toml")
INVESTIGATIONS = Path("exploratory/investigations")
CHECKS = Path("corpus/derived/checks")
HASH_KEYS = ("code_sha256", "input_sha256")


@dataclass(frozen=True)
class Run:
    """One recorded run and the command that regenerates it."""

    name: str
    script: Path
    args: tuple[str, ...]
    recorded: Path | None
    files: tuple[str, ...]

    @property
    def output(self) -> Path:
        """The ignored folder the run is regenerated into."""
        return CHECKS / self.name


def load(path: Path) -> tuple[list[Run], list[Path]]:
    """The runs and the file-hash lists named in the records file."""
    data = tomllib.loads(path.read_text(encoding="utf-8"))
    runs = []
    for r in data["run"]:
        names = data["paths"] | {
            "investigations": INVESTIGATIONS.as_posix(),
            "out": (CHECKS / r["name"]).as_posix(),
        }
        recorded = r.get("recorded")
        runs.append(
            Run(
                name=r["name"],
                script=INVESTIGATIONS / r["script"],
                args=tuple(a.format_map(names) for a in r.get("args", [])),
                recorded=INVESTIGATIONS / recorded if recorded else None,
                files=tuple(r.get("files", ["evidence.json"])),
            )
        )
    return runs, [INVESTIGATIONS / p for p in data["file_hashes"]]


def without_hashes(value: object) -> object:
    """A JSON value with code and input hashes removed, at any depth."""
    if isinstance(value, dict):
        return {k: without_hashes(v) for k, v in value.items() if k not in HASH_KEYS}
    if isinstance(value, list):
        return [without_hashes(v) for v in value]
    return value


def compare(regenerated: Path, recorded: Path, files: tuple[str, ...]) -> str:
    """The status of regenerated files against the recorded ones."""
    pairs = [(regenerated / n, recorded / n) for n in files]
    if not all(a.is_file() and b.is_file() for a, b in pairs):
        return "changed"
    if all(filecmp.cmp(a, b, shallow=False) for a, b in pairs):
        return "ok"
    # WHY: evidence.json holds the results; pages and rows are derived from it.
    a, b = (
        json.loads((d / "evidence.json").read_text(encoding="utf-8"))
        for d in (regenerated, recorded)
    )
    return (
        "hash-only" if a != b and without_hashes(a) == without_hashes(b) else "changed"
    )


def replay(run: Run) -> str:
    """Regenerate one run and return its status."""
    # WHY: a stale file from an earlier replay must never pass as new output,
    # and some scripts refuse to overwrite an existing run.
    if run.output.is_dir():
        shutil.rmtree(run.output)
    # WHY: investigation scripts print non-ASCII names; Windows consoles
    # default to a legacy code page.
    env = os.environ | {"PYTHONIOENCODING": "utf-8"}
    # WHY: commands come from this repository's own records file, not input.
    result = subprocess.run(  # noqa: S603
        [sys.executable, str(run.script), *run.args],
        env=env,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        check=False,
    )
    if result.returncode != 0:
        sys.stderr.write(f"{run.name}:\n{(result.stderr or result.stdout)[-2000:]}\n")
        return "failed"
    if run.recorded is None:
        return "ok"
    return compare(run.output, run.recorded, run.files)


def stale_files(hashes: Path) -> list[str]:
    """Files whose LF hash no longer matches a file-hash list."""
    listed = json.loads(hashes.read_text(encoding="utf-8"))
    return [
        name
        for name, entry in listed.items()
        if hashlib.sha256(Path(name).read_bytes().replace(b"\r\n", b"\n")).hexdigest()
        != entry["sha256"]
    ]


def main(argv: list[str]) -> int:
    """Replay the recorded runs and report each status."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true", help="print the runs")
    parser.add_argument("--only", default="", help="runs whose name starts with this")
    parser.add_argument("--jobs", type=int, default=1, help="runs at the same time")
    args = parser.parse_args(argv)
    runs, hash_lists = load(RECORDS)
    runs = [r for r in runs if r.name.startswith(args.only)]
    if not runs:
        parser.error(f"no recorded run starts with {args.only!r}")
    if args.list:
        for r in runs:
            print(r.name, r.script.as_posix(), *r.args)
        return 0
    statuses = []
    with ThreadPoolExecutor(args.jobs) as pool:
        for run, status in zip(runs, pool.map(replay, runs), strict=True):
            print(f"{status:9} {run.name}", flush=True)
            statuses.append(status)
    if not args.only:
        for path in hash_lists:
            stale = stale_files(path)
            statuses.append("changed" if stale else "ok")
            print(f"{statuses[-1]:9} {path.as_posix()}", *stale)
    print(f"{statuses.count('ok')} of {len(statuses)} ok")
    if "hash-only" in statuses:
        print(
            "hash-only: results unchanged. Regenerate each such run into its "
            "runs/ folder, and note it under Changed."
        )
    return int(any(s != "ok" for s in statuses))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
