"""MO-010C pairs: how one listed theorem is used to prove another.

For each pair (proof, tool) of list numbers, in both libraries, the script
records:

- the proof's own text: the set.mm comment, or the Mathlib docstring and
  proof comments;
- the tool's declarations: the designated ones, plus set.mm's other forms
  from ``variants.py``'s evidence;
- whether a tool declaration lies on the proof's boundary (used by its own
  part, from ``family.py``'s evidence), deeper in its closure, or not at
  all;
- the family members that use it directly, with their text and, in
  Mathlib, the source lines of the proof that name it;
- otherwise one shortest reference path to the nearest tool declaration,
  with the text of each step.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/pairs.py \
        95:55,57:94,35:64,9:15 \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/pairs-v1

The runs folder supplies ``snapshot-v1``, ``family-v1`` and ``variants-v1``.
"""

from collections import deque
from collections.abc import Callable, Iterable
import json
from pathlib import Path
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
import focus  # noqa: E402
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-pairs/0.1.0"


def nearest(start: Any, goals: set[Any], refs: Callable[[Any], Iterable[Any]]) -> list:
    """One shortest reference path from start to any goal."""
    prev: dict[Any, Any] = {start: None}
    queue = deque([start])
    while queue:
        v = queue.popleft()
        if v in goals and v != start:
            path = [v]
            while prev[path[-1]] is not None:
                path.append(prev[path[-1]])
            return path[::-1]
        for w in refs(v):
            if w not in prev:
                prev[w] = v
                queue.append(w)
    return []


def main(argv: list[str]) -> None:
    """Write evidence.json and print a summary."""
    pairs = [tuple(int(x) for x in p.split(":")) for p in argv[0].split(",")]
    mm_dir, ml_dir, ml_raw, deps, runs, out_dir = (Path(a) for a in argv[1:7])
    rows = tl.setmm_rows(mm_dir)
    graph = tl.Graph(deps)
    snap_path = runs / "snapshot-v1" / "evidence.json"
    family_path = runs / "family-v1" / "evidence.json"
    variants_path = runs / "variants-v1" / "evidence.json"
    snap = {
        t["number"]: t for t in json.loads(snap_path.read_text("utf-8"))["theorems"]
    }
    family = {
        t["number"]: t for t in json.loads(family_path.read_text("utf-8"))["theorems"]
    }
    forms = json.loads(variants_path.read_text("utf-8"))["forms"]
    where: dict[str, tuple[str, int]] = {}
    with (ml_dir / "declarations.jsonl").open(encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            where[d["name"]] = (d["module"], d["line"])
    files: dict[str, list[str]] = {}

    def lines_of(name: str) -> tuple[list[str], int]:
        module, line = where[name]
        if module not in files:
            path = ml_raw / (module.replace(".", "/") + ".lean")
            files[module] = path.read_text(encoding="utf-8").splitlines()
        return files[module], line

    def ml_text(name: str) -> dict[str, Any]:
        if name not in where:
            return {"decl": name, "module": None}
        lines, line = lines_of(name)
        doc, steps = focus.doc_and_steps(lines, line)
        return {
            "decl": name,
            "module": where[name][0],
            "docstring": doc,
            "proof_comments": steps,
        }

    def ml_mentions(user: str, target: str) -> list[str]:
        """Source lines of the user's declaration that name the target."""
        if user not in where:
            return []
        lines, line = lines_of(user)
        short = target.rsplit(".", 1)[-1]
        out = []
        for i, text in enumerate(lines[line - 1 :]):
            if i and text and not text[0].isspace():
                break
            if short in text:
                out.append(text.strip())
        return out

    def mm_text(label: str) -> dict[str, Any]:
        r = rows[label]
        return {
            "label": label,
            "comment": tl.text(r.get("comment", "")),
            "credits": r.get("credits", []),
        }

    results: list[dict[str, Any]] = []
    for proof, tool in pairs:
        p, q = snap[proof], snap[tool]
        fam = family[proof]

        # --- set.mm ---
        mm_targets = set(q["setmm_labels"])
        for label in q["setmm_labels"]:
            mm_targets |= {f["label"] for f in forms.get(label, [])}
        mm_start = p["setmm_labels"][0]
        mm_family = set(fam["setmm"]["family"])
        mm_users = sorted(
            u for u in mm_family if mm_targets & set(rows[u]["proof_references"])
        )
        mm_close = tl.setmm_closure(rows, mm_start)
        mm_reached = sorted(mm_targets & mm_close)
        mm_path = (
            nearest(mm_start, mm_targets, lambda u: rows[u]["proof_references"])
            if mm_reached and not mm_users
            else []
        )
        setmm = {
            "proof": mm_text(mm_start),
            "tool_declarations": sorted(mm_targets),
            "reached": mm_reached,
            "at_boundary": bool(mm_users),
            "users": [
                mm_text(u)
                | {"uses": sorted(mm_targets & set(rows[u]["proof_references"]))}
                for u in mm_users
            ],
            "path": [mm_text(x) for x in mm_path],
        }

        # --- Mathlib ---
        ml_targets = {graph.ids[d["decl"]] for d in q["mathlib_decls"]}
        ml_start = graph.ids[p["mathlib_decls"][0]["decl"]]
        ml_family = {graph.ids[x] for x in fam["mathlib"]["family"]}
        ml_users = sorted(
            (u for u in ml_family if ml_targets & set(graph.adj[u])),
            key=lambda u: graph.names[u],
        )
        ml_close = graph.closure(ml_start)
        ml_reached = sorted(graph.names[i] for i in ml_targets & ml_close)
        ml_path = (
            nearest(ml_start, ml_targets, lambda u: graph.adj[u])
            if ml_reached and not ml_users
            else []
        )
        mathlib = {
            "proof": ml_text(graph.names[ml_start]),
            "tool_declarations": sorted(graph.names[i] for i in ml_targets),
            "reached": ml_reached,
            "at_boundary": bool(ml_users),
            "users": [
                ml_text(graph.names[u])
                | {
                    "uses": sorted(
                        graph.names[i] for i in ml_targets & set(graph.adj[u])
                    ),
                    "lines_naming_it": sorted(
                        {
                            s
                            for i in ml_targets & set(graph.adj[u])
                            for s in ml_mentions(graph.names[u], graph.names[i])
                        }
                    ),
                }
                for u in ml_users
            ],
            "path": [ml_text(graph.names[x]) for x in ml_path],
        }
        results.append(
            {
                "proof": proof,
                "proof_title": p["title"],
                "tool": tool,
                "tool_title": q["title"],
                "setmm": setmm,
                "mathlib": mathlib,
            }
        )

    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "For each (proof, tool) pair of list numbers: whether the "
        "tool's declarations (set.mm: designated labels and their other forms; "
        "Mathlib: listed declarations) are used by the proof's own part, lie "
        "deeper in its closure, or are not reached; the users or a shortest "
        "path, with source text.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "declarations.jsonl": tl.sha256(ml_dir / "declarations.jsonl"),
            "dependencies.jsonl": tl.sha256(deps),
            "snapshot-v1 evidence.json": tl.sha256(snap_path),
            "family-v1 evidence.json": tl.sha256(family_path),
            "variants-v1 evidence.json": tl.sha256(variants_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True)
            for n in ("pairs.py", "focus.py", "two_libraries.py")
        },
        "pairs": results,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    for r in results:
        print(f"== #{r['proof']} {r['proof_title']} / #{r['tool']} {r['tool_title']}")
        for lib, key in (("setmm", "label"), ("mathlib", "decl")):
            s = r[lib]
            print(
                f"  {lib}: reached {s['reached']} boundary {s['at_boundary']} "
                f"users {[u[key] for u in s['users']]} "
                f"path {[x[key] for x in s['path']]}"
            )


if __name__ == "__main__":
    main(sys.argv[1:])
