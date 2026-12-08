"""Replay the recorded investigation commands listed in CHANGELOG.md.

The release procedure records, for each exploratory run, a command that
regenerates its output into an ignored folder, followed by a compare with
the recorded run. This script runs them all, in order, and reports:

- ``ok``: the regenerated output matches the record byte for byte;
- ``hash-only``: the evidence differs only in ``code_sha256`` or
  ``input_sha256`` (for example after ``ruff format`` touched a script),
  so the results are unchanged and the run should be regenerated and
  noted in the changelog;
- ``changed``: results differ, which needs a reading before anything
  is re-recorded.

It never starts a Lean run and never writes to a recorded run.

Usage (from the repository root):

    uv run python scripts/replay_records.py          # run and report
    uv run python scripts/replay_records.py --list   # print the commands
"""

import argparse
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys

# WHY: the same pattern the release procedure documents; a recorded
# command is a line that starts an investigation script or a compare.
RECORDED = re.compile(
    r'^uv run python (exploratory/investigations/mo-0[^/]*/|-c "import (filecmp|hashlib))'
)
HASH_KEYS = ("code_sha256", "input_sha256")


def recorded_commands(changelog: Path) -> list[str]:
    """Recorded commands, in the order the changelog lists them."""
    return [
        line.strip()
        for line in changelog.read_text(encoding="utf-8").splitlines()
        if RECORDED.match(line)
    ]


def compared_pairs(command: str) -> list[tuple[Path, Path]]:
    """(regenerated, recorded) evidence.json pairs named by a compare command."""
    pairs = []
    for match in re.finditer(
        r"'(corpus/derived/checks/[^']*?)(?:\{n\})?', f?'(exploratory/[^']*?)(?:\{n\})?'",
        command,
    ):
        left, right = Path(match.group(1)), Path(match.group(2))
        if left.suffix != ".json":
            left, right = left / "evidence.json", right / "evidence.json"
        pairs.append((left, right))
    return pairs


def without_hashes(value: object) -> object:
    """A JSON value with code and input hashes removed, at any depth."""
    if isinstance(value, dict):
        return {k: without_hashes(v) for k, v in value.items() if k not in HASH_KEYS}
    if isinstance(value, list):
        return [without_hashes(v) for v in value]
    return value


def diagnose(command: str) -> str:
    """Why a compare failed: hash-only or changed."""
    pairs = compared_pairs(command)
    if not pairs:
        return "changed"
    for regenerated, recorded in pairs:
        if not (regenerated.is_file() and recorded.is_file()):
            return "changed"
        a = json.loads(regenerated.read_text(encoding="utf-8"))
        b = json.loads(recorded.read_text(encoding="utf-8"))
        if without_hashes(a) != without_hashes(b):
            return "changed"
    return "hash-only"


def main(argv: list[str]) -> int:
    """Run the recorded commands and report each compare."""
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--list", action="store_true", help="print the commands")
    parser.add_argument("--changelog", default="CHANGELOG.md")
    args = parser.parse_args(argv)
    commands = recorded_commands(Path(args.changelog))
    if args.list:
        print(*commands, sep="\n")
        return 0
    # WHY: investigation scripts print non-ASCII names; Windows consoles
    # default to a legacy code page.
    env = os.environ | {"PYTHONIOENCODING": "utf-8"}
    failures: list[tuple[str, str]] = []
    for command in commands:
        # WHY: commands come from this repository's own changelog, not input.
        result = subprocess.run(  # noqa: S603
            shlex.split(command), env=env, capture_output=True, text=True, check=False
        )
        is_compare = command.startswith('uv run python -c "import filecmp')
        if result.returncode == 0:
            status = "ok"
        elif is_compare:
            status = diagnose(command)
        else:
            status = "failed"
            sys.stderr.write(result.stderr[-2000:])
        print(f"{status:9} {command[:110]}")
        if status != "ok":
            failures.append((status, command))
    print(f"{len(commands) - len(failures)} of {len(commands)} ok")
    if any(s == "hash-only" for s, _ in failures):
        print(
            "hash-only: results unchanged. Regenerate each such run into its "
            "runs/ folder with the command above it, and note it under Changed."
        )
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
