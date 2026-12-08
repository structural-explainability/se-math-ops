"""MO-010C focus: one matched theorem's stated steps, in both libraries.

For one list number, this script collects what each source says about the
proof and checks it against the structure:

- set.mm: the labels the theorem's comment cites (``~ label``), whether
  each is a direct proof reference or lies in the closure, and each one's
  credit;
- Mathlib: the declaration's docstring and the ``--`` comments inside its
  proof (quoted), its direct theorem references outside tactic internals,
  and each one's module and module header authors.

Pairing a set.mm step with a Mathlib step is left to the findings, as
investigator interpretation. Reach through other listed theorems is read
from ``two_libraries.py``'s evidence.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/focus.py 26 \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/focus-26-v1
"""

import json
from pathlib import Path
import re
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-focus/0.1.0"
CITED = re.compile(r"~\s+(\S+)")


def doc_and_steps(lines: list[str], line: int) -> tuple[str, list[str]]:
    """The doc comment above a declaration and the `--` comments in its proof."""
    doc: list[str] = []
    i = line - 2
    if i >= 0 and lines[i].rstrip().endswith("-/"):
        while i >= 0:
            doc.insert(0, lines[i])
            if lines[i].lstrip().startswith("/--"):
                break
            i -= 1
    steps = []
    for text in lines[line:]:
        if text and not text[0].isspace():
            break
        if text.lstrip().startswith("--"):
            steps.append(text.strip().removeprefix("--").strip())
    return tl.text(" ".join(doc).removeprefix("/--").removesuffix("-/")), steps


def main(argv: list[str]) -> None:
    """Write evidence.json and print a short summary."""
    number = int(argv[0])
    mm_dir, ml_dir, ml_raw, deps, reach_path, out_dir = (Path(a) for a in argv[1:7])

    rows = tl.setmm_rows(mm_dir)
    setmm = []
    for label in tl.setmm_listed(rows)[number]:
        r = rows[label]
        close = tl.setmm_closure(rows, label)
        direct = set(r.get("proof_references", []))
        cited = []
        for c in dict.fromkeys(CITED.findall(r.get("comment", ""))):
            if c in rows:
                cited.append(
                    {
                        "label": c,
                        "direct_reference": c in direct,
                        "in_closure": c in close,
                        "credits": rows[c].get("credits", []),
                        "comment_start": tl.text(rows[c].get("comment", ""))[:200],
                    }
                )
        setmm.append(
            {
                "label": label,
                "comment": tl.text(r["comment"]),
                "credits": r.get("credits", []),
                "cited": cited,
            }
        )

    reach = json.loads(reach_path.read_text(encoding="utf-8"))
    row = next(t for t in reach["theorems"] if t["number"] == number)
    graph = tl.Graph(deps)
    authors = {}
    with (ml_dir / "modules.jsonl").open(encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            authors[m["module"]] = m["authors"]
    where = {}
    wanted = {d["decl"] for d in row["mathlib_decls"]}
    with (ml_dir / "declarations.jsonl").open(encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if d["name"] in wanted:
                where[d["name"]] = (d["module"], d["line"])
    mathlib: list[dict[str, Any]] = []
    for name in sorted(wanted):
        i = graph.ids[name]
        module, line = where[name]
        source = (ml_raw / (module.replace(".", "/") + ".lean")).read_text(
            encoding="utf-8"
        )
        doc, steps = doc_and_steps(source.splitlines(), line)
        refs = sorted(
            graph.names[j]
            for j in graph.adj[i]
            if graph.kind.get(j) == "theorem"
            and not graph.module[j].startswith("Mathlib.Tactic")
            and not graph.names[j].startswith("Mathlib.")
        )
        mathlib.append(
            {
                "decl": name,
                "module": module,
                "module_authors": authors.get(module, []),
                "docstring": doc,
                "proof_comments": steps,
                "direct_theorems_outside_tactics": [
                    {
                        "decl": x,
                        "module": graph.module[graph.ids[x]],
                        "module_authors": authors.get(graph.module[graph.ids[x]], []),
                    }
                    for x in refs
                ],
            }
        )

    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "number": number,
        "title": row["title"],
        "semantics": "Source text quoted; set.mm citations checked against proof "
        "reference tables; Mathlib direct references from type and value "
        "references, tactic internals left out by name.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "modules.jsonl": tl.sha256(ml_dir / "modules.jsonl"),
            "declarations.jsonl": tl.sha256(ml_dir / "declarations.jsonl"),
            "dependencies.jsonl": tl.sha256(deps),
            "two_libraries evidence.json": tl.sha256(reach_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True) for n in ("focus.py", "two_libraries.py")
        },
        "setmm": setmm,
        "mathlib": mathlib,
        "reach": {
            k: row[k]
            for k in (
                "setmm_reached_labels",
                "mathlib_reached_decls",
                "setmm_reaches",
                "mathlib_reaches",
                "reached_in_both",
            )
        },
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(
        json.dumps({"setmm": setmm, "mathlib": mathlib}, indent=1, ensure_ascii=False)
    )


if __name__ == "__main__":
    main(sys.argv[1:])
