"""MO-010C variants, Mathlib side: listed facts under other declarations.

The counterpart of ``variants.py``. The Mathlib records hold reference
sets, not statements, so there is no restatement test. The cross-reference
test carries over: a declaration whose docstring names a listed
declaration (a backticked identifier equal to its full name or a dotted
suffix) in a sentence with one of the relating words of ``variants.py``.
The sentence is recorded, so a reader can judge it.

Each form is recorded with its relation to the listed declaration (below,
above or independent in the reference graph), and for each matched
theorem the list numbers its Mathlib proof reaches only through another
form, with whether the set.mm proof reaches them.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/variants_mathlib.py \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/variants-mathlib-v1
"""

import json
from pathlib import Path
import re
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
import focus  # noqa: E402
import named as nm  # noqa: E402
import two_libraries as tl  # noqa: E402
import variants as va  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-variants-mathlib/0.1.0"
SENTENCE_END = re.compile(r"(?<=[.!?])\s+")


def main(argv: list[str]) -> None:
    """Write evidence.json and print a summary."""
    ml_dir, ml_raw, deps, reach_path, out_dir = (Path(a) for a in argv[:5])
    graph = tl.Graph(deps)
    reach = json.loads(reach_path.read_text(encoding="utf-8"))

    listed: dict[str, int] = {}
    for t in reach["theorems"]:
        for d in t["mathlib_decls"]:
            listed[d["decl"]] = t["number"]

    by_module: dict[str, list[tuple[str, int]]] = {}
    with (ml_dir / "declarations.jsonl").open(encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if d.get("has_doc"):
                by_module.setdefault(d["module"], []).append((d["name"], d["line"]))

    found: dict[str, dict[str, dict[str, Any]]] = {name: {} for name in listed}
    for module in sorted(by_module):
        path = ml_raw / (module.replace(".", "/") + ".lean")
        if not path.exists():
            continue
        lines = path.read_text(encoding="utf-8").splitlines()
        for name, line in by_module[module]:
            if name in listed:
                continue
            doc, _ = focus.doc_and_steps(lines, line)
            if "`" not in doc:
                continue
            for sentence in SENTENCE_END.split(doc):
                toks = nm.BACKTICKED.findall(sentence)
                if not toks or not va.RELATING.search(sentence):
                    continue
                for target in listed:
                    if nm.names(toks, target) is not None:
                        entry = found[target].setdefault(
                            name, {"decl": name, "module": module, "sentences": []}
                        )
                        entry["sentences"].append(sentence.strip())

    closures: dict[int, set[int]] = {}

    def closure(i: int) -> set[int]:
        if i not in closures:
            closures[i] = graph.closure(i)
        return closures[i]

    forms: dict[str, list[dict[str, Any]]] = {}
    for target, entries in found.items():
        out = []
        for name, f in sorted(entries.items()):
            if name not in graph.ids:
                continue
            i, j = graph.ids[name], graph.ids[target]
            if i in closure(j):
                f["relation"] = "below"
            elif j in closure(i):
                f["relation"] = "above"
            else:
                f["relation"] = "independent"
            out.append(f)
        if out:
            forms[target] = out

    theorems: list[dict[str, Any]] = []
    for t in reach["theorems"]:
        start = graph.ids[t["mathlib_decls"][0]["decl"]]
        close = closure(start)
        reached = set(t["mathlib_reaches"])
        mm = set(t["setmm_reaches"])
        extra: dict[int, list[str]] = {}
        for target, fs in forms.items():
            number = listed[target]
            if number == t["number"] or number in reached:
                continue
            via = [f["decl"] for f in fs if graph.ids[f["decl"]] in close]
            if via:
                extra.setdefault(number, []).extend(via)
        theorems.append(
            {
                "number": t["number"],
                "title": t["title"],
                "reached_only_through_other_forms": [
                    {"number": n, "via": sorted(set(v)), "setmm_reaches": n in mm}
                    for n, v in sorted(extra.items())
                ],
            }
        )

    added = [x for t in theorems for x in t["reached_only_through_other_forms"]]
    summary = {
        "listed_declarations": len(listed),
        "with_other_forms": len(forms),
        "forms": sum(len(v) for v in forms.values()),
        "forms_by_relation": {
            r: sum(1 for v in forms.values() for f in v if f["relation"] == r)
            for r in ("below", "above", "independent")
        },
        "reach_pairs_added": len(added),
        "added_pairs_also_reached_in_setmm": sum(
            1 for x in added if x["setmm_reaches"]
        ),
    }
    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "Other forms of each listed Mathlib declaration: "
        "declarations whose docstring names it in a sentence with a relating "
        "word. Reach pairs added are list numbers a matched proof's closure "
        "reaches only through another form.",
        "input_sha256": {
            "declarations.jsonl": tl.sha256(ml_dir / "declarations.jsonl"),
            "dependencies.jsonl": tl.sha256(deps),
            "two_libraries evidence.json": tl.sha256(reach_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True)
            for n in (
                "variants_mathlib.py",
                "variants.py",
                "named.py",
                "focus.py",
                "two_libraries.py",
            )
        },
        "summary": summary,
        "forms": {k: forms[k] for k in sorted(forms)},
        "theorems": theorems,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(summary, indent=1))
    for k in sorted(forms, key=lambda k: listed[k]):
        for f in forms[k]:
            print(
                f"#{listed[k]} {k}: {f['decl']} [{f['relation']}]",
                f["sentences"][0][:150],
            )
    for t in theorems:
        for x in t["reached_only_through_other_forms"]:
            print(
                f"#{t['number']} -> #{x['number']} via {x['via'][:3]} "
                f"setmm={x['setmm_reaches']}"
            )


if __name__ == "__main__":
    main(sys.argv[1:])
