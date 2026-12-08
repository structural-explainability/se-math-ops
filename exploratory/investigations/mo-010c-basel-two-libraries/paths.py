"""MO-010C paths: how a proof reaches each listed theorem.

``two_libraries.py`` records which other listed theorems a proof reaches.
This script gives one shortest reference path to each of them, in both
libraries, so a reach can be read step by step. A path is a witness, not
the only route; in Mathlib it may pass through instances and lemmas that
automation inserted.

Each Mathlib step carries its module, so a reader can see where the route
crosses from one area of the library to another.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/paths.py 14,26 \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/paths-v1
"""

from collections import deque
import json
from pathlib import Path
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-paths/0.1.0"


def setmm_path(rows: dict[str, dict], start: str, goal: str) -> list[str]:
    """One shortest proof-reference path from start to goal."""
    prev: dict[str, str | None] = {start: None}
    queue = deque([start])
    while queue:
        v = queue.popleft()
        if v == goal:
            path = [v]
            step = prev[v]
            while step is not None:
                path.append(step)
                step = prev[step]
            return path[::-1]
        for w in rows.get(v, {}).get("proof_references", []):
            if w not in prev:
                prev[w] = v
                queue.append(w)
    return []


def mathlib_path(graph: tl.Graph, start: int, goal: int) -> list[int]:
    """One shortest reference path from start to goal."""
    prev = {start: -1}
    queue = deque([start])
    while queue:
        v = queue.popleft()
        if v == goal:
            path = [v]
            while prev[v] != -1:
                v = prev[v]
                path.append(v)
            return path[::-1]
        for w in graph.adj[v]:
            if w not in prev:
                prev[w] = v
                queue.append(w)
    return []


def main(argv: list[str]) -> None:
    """Write evidence.json and print the paths."""
    wanted = [int(x) for x in argv[0].split(",")]
    mm_dir, deps, reach_path, out_dir = (Path(a) for a in argv[1:5])
    rows = tl.setmm_rows(mm_dir)
    graph = tl.Graph(deps)
    reach = json.loads(reach_path.read_text(encoding="utf-8"))
    by_number = {t["number"]: t for t in reach["theorems"]}

    results: list[dict[str, Any]] = []
    for k in wanted:
        t = by_number[k]
        mm_start = t["setmm_labels"][0]
        ml_start = graph.ids[t["mathlib_decls"][0]["decl"]]
        setmm = [
            {
                "target": x,
                "path": setmm_path(rows, mm_start, x),
            }
            for x in t["setmm_reached_labels"]
        ]
        mathlib = []
        for d in t["mathlib_reached_decls"]:
            ids = mathlib_path(graph, ml_start, graph.ids[d["decl"]])
            mathlib.append(
                {
                    "target": d["decl"],
                    "path": [
                        {"decl": graph.names[i], "module": graph.module.get(i)}
                        for i in ids
                    ],
                }
            )
        results.append(
            {
                "number": k,
                "title": t["title"],
                "setmm": setmm,
                "mathlib": mathlib,
            }
        )

    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "One shortest reference path per reached listed theorem; "
        "set.mm proof reference tables, Mathlib type and value references.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "dependencies.jsonl": tl.sha256(deps),
            "two_libraries evidence.json": tl.sha256(reach_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True) for n in ("paths.py", "two_libraries.py")
        },
        "theorems": results,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    for r in results:
        print(f"== #{r['number']} {r['title']}")
        for p in r["setmm"]:
            print("  set.mm ", " -> ".join(p["path"]))
        for p in r["mathlib"]:
            print("  Mathlib", " -> ".join(s["decl"] for s in p["path"]))


if __name__ == "__main__":
    main(sys.argv[1:])
