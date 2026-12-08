"""MO-010C family: the part of a proof written for it, and what it calls.

Authors decompose a proof into lemmas written for it. This script recovers
that part from what the libraries record, and the references by which it
leaves into the rest of the library.

- **Family.** Start at the theorem and follow its references while they
  stay in the proof's own part:
  - set.mm: into a label whose comment cites the referring label (a lemma
    naming what it is for, "Lemma for ~ basel"), or whose label extends the
    theorem's with ``lem`` (``basellem4``);
  - Mathlib: into a declaration in the theorem's own module.
- **Boundary.** The references from the family to declarations outside it.

For each matched theorem the script records the family with its credits,
the boundary, which boundary theorems the family's own text names, and
which listed theorems the proof uses at its boundary, as against those it
reaches only deeper in the library (from ``two_libraries.py``).

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/family.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/family-v1
"""

from collections import deque
from collections.abc import Callable, Iterable
import json
from pathlib import Path
import re
import statistics
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
import named as nm  # noqa: E402
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-family/0.1.0"
EQUATION = re.compile(r"eq_\d+|eq_def")


def family(
    start: Any,
    refs: Callable[[Any], Iterable[Any]],
    inside: Callable[[Any, Any], bool],
) -> tuple[list[Any], set[tuple[Any, Any]]]:
    """Family reached from start while inside(u, v) holds, and boundary edges."""
    seen = {start}
    order = [start]
    queue = deque([start])
    out: set[tuple[Any, Any]] = set()
    while queue:
        u = queue.popleft()
        for v in refs(u):
            if v in seen:
                continue
            if inside(u, v):
                seen.add(v)
                order.append(v)
                queue.append(v)
            else:
                out.add((u, v))
    # An edge counted as leaving may point to a member found later.
    return order, {(u, v) for u, v in out if v not in seen}


def generated(name: str) -> bool:
    """Lean auxiliary declarations: generated (equation lemmas too) or private."""
    last = name.rsplit(".", 1)[-1]
    return (
        name.startswith("_private.")
        or last.startswith("_")
        or EQUATION.fullmatch(last) is not None
        or "._proof_" in name
        or "._simp_" in name
    )


def main(argv: list[str]) -> None:
    """Write evidence.json and print a summary."""
    mm_dir, ml_dir, ml_raw, deps, reach_path, out_dir = (Path(a) for a in argv[:6])
    rows = tl.setmm_rows(mm_dir)
    graph = tl.Graph(deps)
    text = nm.MathlibText(ml_dir, ml_raw)
    reach = json.loads(reach_path.read_text(encoding="utf-8"))
    authors = {}
    with (ml_dir / "modules.jsonl").open(encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            authors[m["module"]] = m["authors"]
    mm_how = nm.setmm_how(rows)
    ml_how = nm.mathlib_how(graph, text)

    def mm_refs(u: str) -> list[str]:
        return rows.get(u, {}).get("proof_references", [])

    theorems: list[dict[str, Any]] = []
    for t in reach["theorems"]:
        # --- set.mm ---
        top = t["setmm_labels"][0]

        def mm_inside(u: str, v: str, top: str = top) -> bool:
            if v.startswith(top) and "lem" in v[len(top) :]:
                return True
            h = mm_how(u, v)
            return h is not None and h.startswith("up:")

        mm_fam, mm_out = family(top, mm_refs, mm_inside)
        mm_targets = sorted({v for _, v in mm_out})
        mm_thm = [v for v in mm_targets if rows[v].get("kind") == "assertion-theorem"]
        mm_named = sorted(
            {v for u, v in mm_out if (h := mm_how(u, v)) and h.startswith("down:")}
        )
        mm_listed = set(t["setmm_reached_labels"])
        credits = sorted(
            {c["name"] for x in mm_fam for c in rows[x].get("credits", [])}
        )

        # --- Mathlib ---
        start = graph.ids[t["mathlib_decls"][0]["decl"]]
        home = graph.module.get(start, "")

        def ml_inside(u: int, v: int, home: str = home) -> bool:
            return graph.module.get(v) == home

        ml_fam, ml_out = family(start, lambda u: graph.adj[u], ml_inside)
        ml_targets = sorted({v for _, v in ml_out})
        ml_thm = [
            v
            for v in ml_targets
            if graph.kind.get(v) == "theorem"
            and not graph.module.get(v, "").startswith("Mathlib.Tactic")
            and not graph.names[v].startswith("Mathlib.")
            and not generated(graph.names[v])
        ]
        ml_named = sorted(
            {
                graph.names[v]
                for u, v in ml_out
                if (h := ml_how(u, v)) and h.startswith("down:")
            }
        )
        ml_listed = {d["decl"] for d in t["mathlib_reached_decls"]}

        theorems.append(
            {
                "number": t["number"],
                "title": t["title"],
                "setmm": {
                    "start": top,
                    "family": mm_fam,
                    "family_credits": credits,
                    "boundary_targets": len(mm_targets),
                    "boundary_theorems": mm_thm,
                    "boundary_named_by_family_text": mm_named,
                    "listed_at_boundary": sorted(mm_listed & set(mm_targets)),
                    "listed_reached": sorted(mm_listed),
                },
                "mathlib": {
                    "start": graph.names[start],
                    "module": home,
                    "module_authors": authors.get(home, []),
                    "family": [graph.names[v] for v in ml_fam],
                    "family_outside_generated": sum(
                        1 for v in ml_fam if not generated(graph.names[v])
                    ),
                    "boundary_targets": len(ml_targets),
                    "boundary_theorems": [graph.names[v] for v in ml_thm],
                    "boundary_named_by_family_text": ml_named,
                    "listed_at_boundary": sorted(
                        ml_listed & {graph.names[v] for v in ml_targets}
                    ),
                    "listed_reached": sorted(ml_listed),
                },
            }
        )

    def stats(lib: str) -> dict[str, Any]:
        sizes = [len(r[lib]["family"]) for r in theorems]
        thms = [len(r[lib]["boundary_theorems"]) for r in theorems]
        return {
            "theorems": len(theorems),
            "family_size_median": statistics.median(sizes),
            "family_size_max": max(sizes),
            "families_of_one": sum(1 for s in sizes if s == 1),
            "boundary_theorems_median": statistics.median(thms),
            "listed_reached": sum(len(r[lib]["listed_reached"]) for r in theorems),
            "listed_at_boundary": sum(
                len(r[lib]["listed_at_boundary"]) for r in theorems
            ),
        }

    summary = {"setmm": stats("setmm"), "mathlib": stats("mathlib")}
    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "Family: declarations reached from the theorem while "
        "staying in its own part (set.mm: a lemma whose comment cites its "
        "referrer, or whose label extends the theorem's with 'lem'; Mathlib: "
        "the theorem's module). Boundary: references from the family to "
        "declarations outside it. Mathlib boundary theorems leave out "
        "tactic modules and generated or private declarations.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "declarations.jsonl": tl.sha256(ml_dir / "declarations.jsonl"),
            "modules.jsonl": tl.sha256(ml_dir / "modules.jsonl"),
            "dependencies.jsonl": tl.sha256(deps),
            "two_libraries evidence.json": tl.sha256(reach_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True)
            for n in ("family.py", "named.py", "focus.py", "two_libraries.py")
        },
        "summary": summary,
        "theorems": theorems,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(summary, indent=1))
    for r in theorems:
        if r["number"] in (14, 26, 55):
            print(f"== #{r['number']} {r['title']}")
            for lib in ("setmm", "mathlib"):
                s = r[lib]
                print(f"  {lib}: family {len(s['family'])}: {s['family'][:12]}")
                print(f"    boundary theorems {len(s['boundary_theorems'])}")
                print(f"    named by family text: {s['boundary_named_by_family_text']}")
                print(
                    f"    listed at boundary {s['listed_at_boundary']} "
                    f"of {len(s['listed_reached'])}"
                )


if __name__ == "__main__":
    main(sys.argv[1:])
