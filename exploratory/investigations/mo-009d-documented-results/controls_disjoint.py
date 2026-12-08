"""MO-009D snapshot-v2: the documented pairs again, with `$d` conditions.

Snapshot-v1 (``controls.py``) compared formulas and essential hypotheses
only, because the derived records then held no disjoint-variable (`$d`)
conditions. ``disjoint.jsonl`` now records each assertion's mandatory `$d`
pairs. This script keeps v1's selection of documented pairs (it imports
``controls.py``) and adds:

- identity including `$d`: same formula, same essential hypotheses and the
  same mandatory `$d` pairs;
- weakening: a statement with the axiom's formula and hypotheses and a
  strict superset of its `$d` pairs, so it asserts less;
- derivation through a weakening: the theorem's closure reaches the axiom,
  but every route passes through a weakening of it. This is the shape set.mm
  documents for `ax13`, derived from the weakened `ax13v`;
- `$d` relation of the theorem to the axiom: same, weaker (more pairs),
  stronger (fewer pairs) or incomparable.

Reachability follows distinct proof reference-table labels, as in v1.

Usage (from the repository root, stdlib only):

    uv run python exploratory/investigations/mo-009d-documented-results/controls_disjoint.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        exploratory/investigations/mo-009d-documented-results/runs/snapshot-v2
"""

from collections import defaultdict, deque
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
import controls  # noqa: E402

SCHEMA = "se-math-ops/mo-009d-controls/0.2.0"


def load_disjoint(derived: Path) -> dict[str, frozenset[tuple[str, str]]]:
    """Mandatory `$d` pairs per assertion label (absent means none)."""
    out = {}
    with (derived / "disjoint.jsonl").open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            out[r["label"]] = frozenset(tuple(p) for p in r["pairs"])
    return out


def closure_avoiding(rows: dict[str, dict], start: str, stops: set[str]) -> set[str]:
    """Reachable labels, without expanding the references of ``stops``."""
    seen: set[str] = set()
    queue = deque(rows.get(start, {}).get("proof_references", []))
    while queue:
        label = queue.popleft()
        if label in seen:
            continue
        seen.add(label)
        if label not in stops:
            queue.extend(rows.get(label, {}).get("proof_references", []))
    seen.discard(start)
    return seen


def main(derived: Path, out_dir: Path) -> None:
    """Write evidence.json and print the summary."""
    rows = controls.load(derived)
    dj = load_disjoint(derived)
    none: frozenset[tuple[str, str]] = frozenset()

    by_statement: dict[tuple[str, tuple[str, ...]], list[str]] = defaultdict(list)
    for label, r in rows.items():
        if r["keyword"] in {"a", "p"}:
            key = (r["math"], tuple(controls.hyps(rows, label)))
            by_statement[key].append(label)

    def weakenings(axiom: str) -> list[str]:
        key = (rows[axiom]["math"], tuple(controls.hyps(rows, axiom)))
        base = dj.get(axiom, none)
        return sorted(
            x for x in by_statement[key] if x != axiom and dj.get(x, none) > base
        )

    results = []
    for p in controls.pairs(rows):
        a, t = p["axiom"], p["theorem"]
        same_formula = rows[a]["math"] == rows[t]["math"] and controls.hyps(
            rows, a
        ) == controls.hyps(rows, t)
        if p["kind"] == "redundancy" and not same_formula:
            continue  # as in v1: weak variants with extra hypotheses
        reach = controls.closure(rows, t)
        weak = weakenings(a)
        avoiding = closure_avoiding(rows, t, set(weak))
        da, dt = dj.get(a, none), dj.get(t, none)
        relation = (
            "same"
            if da == dt
            else "weaker"
            if dt > da
            else "stronger"
            if dt < da
            else "incomparable"
        )
        if a not in reach:
            role = "derivation"
        elif a not in avoiding:
            role = "derivation-through-weakening"
        else:
            role = "restatement"
        results.append(
            {
                **p,
                "axiom_disjoint": sorted(map(list, dj.get(a, none))),
                "theorem_disjoint": sorted(map(list, dj.get(t, none))),
                "identical_including_disjoint": same_formula and da == dt,
                "disjoint_relation": relation,
                "weakenings_of_axiom": weak,
                "weakenings_reached": sorted(set(weak) & reach),
                "reachable": len(reach),
                "role": role,
                "witness_path": controls.shortest_path(rows, t, {a}),
            }
        )

    def count(kind: str, pred) -> list[int]:
        sel = [r for r in results if r["kind"] == kind]
        return [sum(1 for r in sel if pred(r)), len(sel)]

    roles = ("derivation", "derivation-through-weakening", "restatement")
    summary = {
        "identical_including_disjoint": {
            k: count(k, lambda r: r["identical_including_disjoint"])
            for k in ("construction", "redundancy")
        },
        "roles": {
            k: {
                role: sum(1 for r in results if r["kind"] == k and r["role"] == role)
                for role in roles
            }
            for k in ("construction", "redundancy")
        },
        "redundancy_disjoint_relation": {
            rel: sum(
                1
                for r in results
                if r["kind"] == "redundancy" and r["disjoint_relation"] == rel
            )
            for rel in ("same", "weaker", "stronger", "incomparable")
        },
        "assertions_with_disjoint_pairs": len(dj),
    }
    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "As snapshot-v1, plus mandatory $d pairs from disjoint.jsonl. "
        "Distinct proof reference-table labels; comments quoted verbatim.",
        "input_sha256": {
            n: hashlib.sha256((derived / n).read_bytes()).hexdigest()
            for n in ("statements.jsonl", "disjoint.jsonl")
        },
        "code_sha256": {
            n: controls.code_sha256(here / n)
            for n in ("controls.py", "controls_disjoint.py")
        },
        "summary": summary,
        "pairs": results,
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
