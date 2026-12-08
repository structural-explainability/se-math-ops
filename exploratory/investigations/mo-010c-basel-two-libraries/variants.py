"""MO-010C variants: listed facts that set.mm states under other labels.

Listed landmarks are the labels set.mm designates for a list number. A
proof may use the same fact under another label (section 8: ``prmunb``
for #11). This script finds other forms of each designated label from the
records, in two ways:

- **restatement**: an assertion whose statement and hypotheses equal the
  designated label's once variables are renamed in order of appearance;
- **cross-reference**: an assertion whose comment cites the designated
  label in a sentence with one of the words in ``RELATING`` ("See ~ infpn2
  for the equinumerosity version"). The sentence is recorded, so a reader
  can judge it; sentences starting "Lemma for" are left out.

Each form is recorded with its relation to the designated label: below
(in its proof closure), above (the label is in the form's closure), or
independent. For each matched theorem, the script then records the list
numbers its set.mm proof reaches only through another form, and whether
the Mathlib proof reaches those numbers.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/variants.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/variants-v1
"""

import json
from pathlib import Path
import re
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-variants/0.1.0"
ASSERTION = {"assertion-theorem", "assertion-axiom"}
RELATING = re.compile(
    r"\b(version|form|see|alternate|alternative|same|equivalent|restat\w*|"
    r"special case|generali[sz]\w*|variant|analog\w*|duplicate|compare)\b",
    re.IGNORECASE,
)
SENTENCE = re.compile(r"[^.]*?~\s+(\S+)[^.]*(?:\.|$)")


def statement_key(rows: dict[str, dict], label: str, variables: set[str]) -> str:
    """Hypotheses and assertion with variables renamed by first appearance."""
    r = rows[label]
    names: dict[str, str] = {}
    parts = []
    for text in [rows[h]["math"] for h in r.get("essential_hypotheses", [])] + [
        r["math"]
    ]:
        out = []
        for tok in text.split():
            if tok in variables:
                tok = names.setdefault(tok, f"${len(names)}")
            out.append(tok)
        parts.append(" ".join(out))
    return " | ".join(parts) + " => " + r.get("typecode", "")


def citing_sentences(comment: str, target: str) -> list[str]:
    """Sentences of a comment that cite the target label."""
    flat = tl.text(comment)
    return [
        m.group(0).strip()
        for m in SENTENCE.finditer(flat)
        if f"~ {target} " in m.group(0) + " " or m.group(0).endswith(f"~ {target}")
    ]


def main(argv: list[str]) -> None:
    """Write evidence.json and print a summary."""
    mm_dir, reach_path, out_dir = (Path(a) for a in argv[:3])
    rows = tl.setmm_rows(mm_dir)
    reach = json.loads(reach_path.read_text(encoding="utf-8"))
    variables = {r["math"] for r in rows.values() if r.get("keyword") == "f"}

    designated: dict[str, int] = {}
    for t in reach["theorems"]:
        for label in t["setmm_labels"]:
            designated[label] = t["number"]

    by_key: dict[str, list[str]] = {}
    for label, r in rows.items():
        if r.get("kind") in ASSERTION:
            by_key.setdefault(statement_key(rows, label, variables), []).append(label)
    cited_by: dict[str, list[str]] = {}
    for label, r in rows.items():
        if r.get("kind") in ASSERTION:
            for x in r.get("cross_references", []):
                if x in designated:
                    cited_by.setdefault(x, []).append(label)

    closures: dict[str, set[str]] = {}

    def closure(label: str) -> set[str]:
        if label not in closures:
            closures[label] = tl.setmm_closure(rows, label)
        return closures[label]

    forms: dict[str, list[dict[str, Any]]] = {}
    for label in designated:
        found: dict[str, dict[str, Any]] = {}
        for x in by_key.get(statement_key(rows, label, variables), []):
            if x != label:
                found[x] = {"label": x, "how": "restatement"}
        for x in cited_by.get(label, []):
            if x == label or x in found:
                continue
            sentences = [
                s
                for s in citing_sentences(rows[x].get("comment", ""), label)
                if RELATING.search(s) and not s.startswith("Lemma for")
            ]
            if sentences:
                found[x] = {
                    "label": x,
                    "how": "cross-reference",
                    "sentences": sentences,
                }
        for x, f in found.items():
            if x in closure(label):
                f["relation"] = "below"
            elif label in closure(x):
                f["relation"] = "above"
            else:
                f["relation"] = "independent"
            f["credits"] = rows[x].get("credits", [])
        forms[label] = sorted(found.values(), key=lambda f: f["label"])

    theorems: list[dict[str, Any]] = []
    for t in reach["theorems"]:
        top = t["setmm_labels"][0]
        close = closure(top)
        reached = {designated[x] for x in t["setmm_reached_labels"]}
        ml = set(t["mathlib_reaches"])
        extra: dict[int, list[str]] = {}
        for label, number in designated.items():
            if number == t["number"] or number in reached:
                continue
            via = [f["label"] for f in forms[label] if f["label"] in close]
            if via:
                extra.setdefault(number, []).extend(via)
        theorems.append(
            {
                "number": t["number"],
                "title": t["title"],
                "reached_only_through_other_forms": [
                    {"number": n, "via": sorted(set(v)), "mathlib_reaches": n in ml}
                    for n, v in sorted(extra.items())
                ],
            }
        )

    with_forms = {k: v for k, v in forms.items() if v}
    added = [x for t in theorems for x in t["reached_only_through_other_forms"]]
    summary = {
        "designated_labels": len(designated),
        "with_other_forms": len(with_forms),
        "forms": sum(len(v) for v in with_forms.values()),
        "forms_by_how": {
            h: sum(1 for v in with_forms.values() for f in v if f["how"] == h)
            for h in ("restatement", "cross-reference")
        },
        "forms_by_relation": {
            r: sum(1 for v in with_forms.values() for f in v if f["relation"] == r)
            for r in ("below", "above", "independent")
        },
        "reach_pairs_added": len(added),
        "added_pairs_also_reached_in_mathlib": sum(
            1 for x in added if x["mathlib_reaches"]
        ),
    }
    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "Other forms of each designated set.mm label: exact "
        "restatements up to variable renaming, and assertions whose comment "
        "cites the label in a sentence with a relating word. Reach pairs "
        "added are list numbers a matched proof's closure reaches only "
        "through another form.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "two_libraries evidence.json": tl.sha256(reach_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True) for n in ("variants.py", "two_libraries.py")
        },
        "summary": summary,
        "forms": {k: with_forms[k] for k in sorted(with_forms)},
        "theorems": theorems,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(summary, indent=1))
    for k in sorted(with_forms, key=lambda k: designated[k]):
        for f in with_forms[k]:
            print(
                f"#{designated[k]} {k}: {f['label']} [{f['how']}, {f['relation']}]",
                (f.get("sentences") or [""])[0][:140],
            )
    for t in theorems:
        for x in t["reached_only_through_other_forms"]:
            print(
                f"#{t['number']} -> #{x['number']} via {x['via']} ml={x['mathlib_reaches']}"
            )


if __name__ == "__main__":
    main(sys.argv[1:])
