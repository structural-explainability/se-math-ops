"""MO-009D: documented results in set.mm as positive controls.

set.mm records some results about its own axioms in comments: axioms
justified by construction-dependent theorems, axioms shown redundant, and
theorems that "used to be" axioms. This script collects those statements
(source evidence, quoted verbatim) and asks whether the structural records
recover each documented relation:

- identical statement: the axiom and the theorem said to justify it have the
  same formula tokens and essential hypotheses. Disjoint-variable ($d)
  conditions are not in the derived records, so a theorem that differs from
  its axiom only in $d conditions also counts as identical;
- non-circular: the theorem's transitive reference closure does not reach the
  axiom it justifies;
- below the boundary (construction pairs only): the closure reaches none of
  the axioms that the construction justifies.

A comment that mentions an axiom near the word "redundant" is not enough:
a redundancy pair is kept only when the theorem states exactly what the
axiom states, with the same essential hypotheses (weak variants that add
hypotheses are dropped). Pairs whose closure reaches the axiom are reported as
restatements (the source calls some of them aliases), not as derivations.

Reachability follows distinct proof reference-table labels. For compressed
proofs that table lists every non-hypothesis label a proof uses, so axiom
reachability is complete; it says nothing about proof steps or order. No
proof verifier is run.

Usage (from the repository root, stdlib only):

    uv run python exploratory/investigations/mo-009d-documented-results/controls.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        exploratory/investigations/mo-009d-documented-results/runs/snapshot-v1
"""

from collections import deque
import hashlib
import json
from pathlib import Path
import re
import sys

SCHEMA = "se-math-ops/mo-009d-controls/0.1.0"
REF = re.compile(r"~\s+(\S+)")
REDUNDANT = re.compile(r"redundant", re.IGNORECASE)
JUSTIFIED = re.compile(r"justified by (?:Theorem )?~\s+(\S+)", re.IGNORECASE)
ALIAS = re.compile(r"\bAlias for\b")
CONSTRUCTION = re.compile(r"construction-dependent", re.IGNORECASE)
FORMERLY = re.compile(
    r"used to be one of our [^.]*axioms|was (?:formerly|once) an axiom", re.IGNORECASE
)


def code_sha256(path: Path) -> str:
    """SHA-256 of a source file with LF line endings, as Git stores it.

    WHY: checkouts may write CRLF; hashing LF keeps the value the same on
    every machine and checkout.
    """
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def load(derived: Path) -> dict[str, dict]:
    """Read statements.jsonl into a label index."""
    rows = {}
    with (derived / "statements.jsonl").open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            rows[r["label"]] = r
    return rows


def closure(rows: dict[str, dict], start: str) -> set[str]:
    """Labels transitively reachable through proof reference tables."""
    seen: set[str] = set()
    queue = deque(rows.get(start, {}).get("proof_references", []))
    while queue:
        label = queue.popleft()
        if label in seen:
            continue
        seen.add(label)
        queue.extend(rows.get(label, {}).get("proof_references", []))
    seen.discard(start)
    return seen


def shortest_path(rows: dict[str, dict], start: str, goals: set[str]) -> list[str]:
    """One shortest reference path from start to any goal label."""
    prev: dict[str, str | None] = {start: None}
    queue = deque([start])
    while queue:
        label = queue.popleft()
        if label in goals and label != start:
            path = [label]
            step = prev[label]
            while step is not None:
                path.append(step)
                step = prev[step]
            return path[::-1]
        for nxt in rows.get(label, {}).get("proof_references", []):
            if nxt not in prev:
                prev[nxt] = label
                queue.append(nxt)
    return []


def hyps(rows: dict[str, dict], label: str) -> list[str]:
    """Essential hypothesis formulas of a statement, in order."""
    out = []
    for h in rows[label].get("essential_hypotheses", []):
        out.append(rows[h]["math"] if isinstance(h, str) and h in rows else str(h))
    return out


def quote(comment: str, pattern: re.Pattern[str], width: int = 220) -> str:
    """The comment around the first match, whitespace-normalized."""
    text = " ".join(comment.split())
    m = pattern.search(text)
    if not m:
        return text[:width]
    start = max(0, m.start() - width // 2)
    return text[start : start + width]


def pairs(rows: dict[str, dict]) -> list[dict]:
    """Axiom/theorem pairs that the source documents."""
    found: dict[tuple[str, str], dict] = {}
    for label, r in rows.items():
        if r["keyword"] != "a" or not label.startswith("ax-"):
            continue
        comment = r.get("comment", "")
        for m in JUSTIFIED.finditer(comment):
            found[(label, m.group(1))] = {
                "source": label,
                "quote": quote(comment, JUSTIFIED),
            }
        if REDUNDANT.search(comment):
            for ref in REF.findall(comment):
                t = rows.get(ref)
                if t and t["keyword"] == "p" and t["math"] == r["math"]:
                    found.setdefault(
                        (label, ref),
                        {"source": label, "quote": quote(comment, REDUNDANT)},
                    )
    for label, r in rows.items():
        comment = r.get("comment", "")
        if r["keyword"] != "p" or not REDUNDANT.search(comment):
            continue
        for ref in REF.findall(comment):
            if ref.startswith("ax-") and ref in rows and rows[ref]["keyword"] == "a":
                found.setdefault(
                    (ref, label), {"source": label, "quote": quote(comment, REDUNDANT)}
                )
    out = []
    for (axiom, theorem), ev in sorted(found.items()):
        if theorem not in rows:
            continue
        kind = (
            "construction"
            if CONSTRUCTION.search(rows[theorem].get("comment", ""))
            else "redundancy"
        )
        if kind == "redundancy" and rows[theorem]["math"] != rows[axiom]["math"]:
            continue
        out.append({"axiom": axiom, "theorem": theorem, "kind": kind, **ev})
    return out


def main(derived: Path, out_dir: Path) -> None:
    """Write evidence.json and print the summary."""
    rows = load(derived)
    documented = pairs(rows)
    construction_axioms = {
        p["axiom"] for p in documented if p["kind"] == "construction"
    }
    results = []
    for p in documented:
        a, t = p["axiom"], p["theorem"]
        reach = closure(rows, t)
        row = {
            **p,
            "identical_statement": rows[a]["math"] == rows[t]["math"]
            and hyps(rows, a) == hyps(rows, t),
            "non_circular": a not in reach,
            "reachable": len(reach),
            "theorem_credit": " ".join(rows[t].get("comment", "").split())[-120:],
            "source_calls_alias": bool(ALIAS.search(rows[t].get("comment", ""))),
        }
        if p["kind"] == "redundancy" and not row["identical_statement"]:
            continue  # same formula under extra hypotheses: a weak variant
        row["role"] = "derivation" if row["non_circular"] else "restatement"
        if p["kind"] == "construction":
            hit = sorted(reach & construction_axioms)
            row["below_boundary"] = not hit
            row["construction_axioms_reached"] = hit
        results.append(row)

    formerly = []
    for label, r in sorted(rows.items()):
        comment = r.get("comment", "")
        if r["keyword"] != "p" or not FORMERLY.search(comment):
            continue
        reach = closure(rows, label)
        leaves = sorted(reach & construction_axioms)
        same = sorted(
            x
            for x, s in rows.items()
            if s["keyword"] == "a" and s["math"] == r["math"] and x != label
        )
        formerly.append(
            {
                "label": label,
                "math": r["math"],
                "quote": quote(comment, FORMERLY),
                "current_axiom_with_same_statement": same,
                "reachable": len(reach),
                "construction_axioms_reached": leaves,
                "witness_path_to_ax_mulcom": shortest_path(rows, label, {"ax-mulcom"}),
            }
        )

    def tally(kind: str, key: str) -> list[int]:
        sel = [r for r in results if r["kind"] == kind]
        return [sum(1 for r in sel if r.get(key)), len(sel)]

    summary = {
        "construction_pairs": len([r for r in results if r["kind"] == "construction"]),
        "redundancy_pairs": len([r for r in results if r["kind"] == "redundancy"]),
        "identical_statement": {
            "construction": tally("construction", "identical_statement"),
            "redundancy": tally("redundancy", "identical_statement"),
        },
        "non_circular": {
            "construction": tally("construction", "non_circular"),
            "redundancy": tally("redundancy", "non_circular"),
        },
        "below_boundary": tally("construction", "below_boundary"),
        "redundancy_roles": {
            role: sum(
                1 for r in results if r["kind"] == "redundancy" and r["role"] == role
            )
            for role in ("derivation", "restatement")
        },
        "formerly_axioms": len(formerly),
        "formerly_axioms_without_current_axiom": sum(
            1 for f in formerly if not f["current_axiom_with_same_statement"]
        ),
    }
    inputs = {
        n: hashlib.sha256((derived / n).read_bytes()).hexdigest()
        for n in ("statements.jsonl",)
    }
    evidence = {
        "schema": SCHEMA,
        "semantics": "Distinct proof reference-table labels; complete for axiom reachability, "
        "not decoded proof steps. Comments quoted verbatim. No proof verifier run.",
        "input_sha256": inputs,
        "code_sha256": {"controls.py": code_sha256(Path(__file__))},
        "summary": summary,
        "pairs": results,
        "formerly_axioms": formerly,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",  # WHY: LF on every platform, as Git stores it.
    )
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
