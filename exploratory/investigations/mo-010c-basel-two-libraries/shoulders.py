"""MO-010C shoulders: whose work each matched proof stands on.

For each matched theorem, the script counts who is credited across its
proof closure, as each library records credit:

- set.mm: each assertion's contribution notes (axioms, definitions and
  theorems; hypotheses and syntax are left out). ``contributed`` is counted
  separately from other roles (revised, proof shortened, proposed, …).
- Mathlib: the authors in each module header, for every declaration in
  the closure that has a module in the extracted roots. A header names the
  module's authors, not the author of each declaration, so a declaration
  counts once for each author of its module.

Names are kept as each source writes them (set.mm uses initials for some
contributors, such as NM and AV). Counts are of credited declarations; they
are not a measure of contribution.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/shoulders.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/shoulders-v1
"""

from collections import Counter
import json
from pathlib import Path
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-shoulders/0.1.0"
TOP = 10
ASSERTION = {"assertion-theorem", "assertion-axiom"}


def ranked(c: Counter[str]) -> list[list[Any]]:
    """Counts, largest first, ties by name."""
    return [[n, k] for n, k in sorted(c.items(), key=lambda x: (-x[1], x[0]))]


def main(argv: list[str]) -> None:
    """Write evidence.json and print a summary."""
    mm_dir, ml_dir, deps, reach_path, out_dir = (Path(a) for a in argv[:5])
    rows = tl.setmm_rows(mm_dir)
    graph = tl.Graph(deps)
    reach = json.loads(reach_path.read_text(encoding="utf-8"))
    authors: dict[str, list[str]] = {}
    with (ml_dir / "modules.jsonl").open(encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            authors[m["module"]] = m["authors"]

    theorems: list[dict[str, Any]] = []
    mm_people: Counter[str] = Counter()
    ml_people: Counter[str] = Counter()
    for t in reach["theorems"]:
        top = t["setmm_labels"][0]
        labels = {
            x
            for x in tl.setmm_closure(rows, top) | {top}
            if rows[x].get("kind") in ASSERTION
        }
        contributed: Counter[str] = Counter()
        other: Counter[str] = Counter()
        uncredited = 0
        for x in labels:
            cs = rows[x].get("credits", [])
            if not cs:
                uncredited += 1
            for c in cs:
                (contributed if c["role"] == "contributed" else other)[c["name"]] += 1
        start = graph.ids[t["mathlib_decls"][0]["decl"]]
        decls = graph.closure(start) | {start}
        by_author: Counter[str] = Counter()
        modules: set[str] = set()
        outside = without = 0
        for i in decls:
            module = graph.module.get(i)
            if module is None:
                outside += 1
                continue
            modules.add(module)
            names = authors.get(module, [])
            if not names:
                without += 1
            for a in names:
                by_author[a] += 1
        mm_people.update(set(contributed) | set(other))
        ml_people.update(by_author.keys())
        theorems.append(
            {
                "number": t["number"],
                "title": t["title"],
                "setmm": {
                    "start": top,
                    "closure_assertions": len(labels),
                    "labels_without_credit": uncredited,
                    "contributors": len(contributed),
                    "people_in_any_role": len(set(contributed) | set(other)),
                    "top_contributed": ranked(contributed)[:TOP],
                    "top_other_roles": ranked(other)[:TOP],
                },
                "mathlib": {
                    "start": graph.names[start],
                    "closure_declarations": len(decls),
                    "outside_extracted_roots": outside,
                    "modules": len(modules),
                    "declarations_in_modules_without_authors": without,
                    "module_authors": len(by_author),
                    "top_module_authors": ranked(by_author)[:TOP],
                },
            }
        )

    summary = {
        "theorems": len(theorems),
        "setmm_people_across_all": len(mm_people),
        "mathlib_module_authors_across_all": len(ml_people),
        "setmm_people_in_every_closure": sorted(
            n for n, k in mm_people.items() if k == len(theorems)
        ),
        "mathlib_authors_in_every_closure": sorted(
            n for n, k in ml_people.items() if k == len(theorems)
        ),
        "setmm_people_by_closures": ranked(mm_people)[:TOP],
        "mathlib_authors_by_closures": ranked(ml_people)[:TOP],
    }
    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "Credit across each matched proof's closure: set.mm "
        "contribution notes by role; Mathlib module header authors, one count "
        "per declaration per author of its module. Names as the sources "
        "write them. Counts of credited declarations, not of contribution.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "modules.jsonl": tl.sha256(ml_dir / "modules.jsonl"),
            "dependencies.jsonl": tl.sha256(deps),
            "two_libraries evidence.json": tl.sha256(reach_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True)
            for n in ("shoulders.py", "two_libraries.py")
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
    print(json.dumps(summary, indent=1, ensure_ascii=False))
    for r in theorems:
        if r["number"] in (14, 26, 67):
            print(f"== #{r['number']}", json.dumps(r, ensure_ascii=False)[:1500])


if __name__ == "__main__":
    main(sys.argv[1:])
