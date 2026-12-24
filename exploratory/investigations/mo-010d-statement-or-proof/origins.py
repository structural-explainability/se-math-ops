"""MO-010D: does a theorem's reach begin in its statement or its proof?

MO-010C merged a Mathlib declaration's type and value references. This
script keeps them apart for the first edge, for five formulations of the
Pythagorean theorem and the Intermediate Value Theorem. Definitions,
destinations and predictions are fixed in ``BRIEF.md``, whose hash is
recorded in the evidence.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010d-statement-or-proof/origins.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010d-statement-or-proof/runs/pilot-v1

``--self-test`` checks the traversal on a small invented graph instead.
"""

from collections import deque
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from itertools import combinations
import json
from pathlib import Path
import sys
from typing import Any

HERE = Path(__file__).parent
MO_010C = HERE.parent / "mo-010c-basel-two-libraries"
sys.path.insert(0, str(MO_010C))
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010d-origins/0.1.0"

MATHLIB = {
    "A1": "EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two",
    "A2": "norm_add_sq_eq_norm_sq_add_norm_sq_iff_real_inner_eq_zero",
    "A2b": "norm_add_sq_eq_norm_sq_add_norm_sq_of_inner_eq_zero",
}
SETMM = {"B1": "cphpyth", "B2": "pythag"}
ML_T1 = "intermediate_value_Icc"
ML_T2 = [
    "intermediate_value_univ₂",
    "IsPreconnected.intermediate_value₂",
    "IsPreconnected.intermediate_value",
    "intermediate_value_univ",
    "mem_range_of_exists_le_of_exists_ge",
    ML_T1,
    "intermediate_value_Icc'",
    "intermediate_value_uIcc",
    "ContinuousOn.surjOn_Icc",
    "ContinuousOn.surjOn_uIcc",
]
MM_T1 = "ivth"
MM_T2 = [MM_T1, "ivth2", "ivthle", "ivthle2", "ivthALT"]
BLOCKS = {
    "arcsine": ["Real.arcsin"],
    "pi": ["Real.pi"],
    "square root": ["Real.sqrt", "NNReal.sqrt"],
}
ORIGINS = {"statement": "type_refs", "proof": "value_refs"}

Next = Callable[[str], Iterable[str]]


class Records:
    """Mathlib's recorded references, kept apart by kind of edge."""

    def __init__(self, lines: Iterable[str]) -> None:
        """Read dependencies.jsonl rows; equal names share one string."""
        self.rows: dict[str, tuple[str, str, tuple, tuple, tuple]] = {}
        pool: dict[str, str] = {}

        def names(xs: list[str]) -> tuple[str, ...]:
            return tuple(pool.setdefault(x, x) for x in xs)

        for line in lines:
            d = json.loads(line)
            self.rows[pool.setdefault(d["name"], d["name"])] = (
                d["kind"],
                d["module"],
                names(d["type_refs"]),
                names(d["value_refs"]),
                names(d.get("constructors", [])),
            )

    def edges(self, name: str, field: str) -> tuple[str, ...]:
        """The references of one kind, in the order recorded."""
        row = self.rows.get(name)
        if row is None:
            return ()
        return row[{"type_refs": 2, "value_refs": 3, "constructors": 4}[field]]

    def fields(self, name: str, rule: str) -> tuple[str, ...]:
        """Which kinds of edge the rule follows from a node."""
        if rule == "library":
            return ("type_refs", "value_refs")
        if rule == "library with constructors":
            return ("type_refs", "value_refs", "constructors")
        if rule == "definition expansion":
            row = self.rows.get(name)
            if row is not None and row[0] in {"def", "opaque"}:
                return ("type_refs", "value_refs", "constructors")
            return ("type_refs", "constructors")
        raise ValueError(rule)

    def follow(self, rule: str) -> Next:
        """The successor function of a rule."""
        return lambda n: (w for f in self.fields(n, rule) for w in self.edges(n, f))


RULES = ("library", "library with constructors", "definition expansion")


def search(
    start: str,
    first: Iterable[str],
    follow: Next,
    banned: frozenset[str] | set[str] = frozenset(),
) -> dict[str, str]:
    """Breadth-first predecessors of everything reached from ``first``.

    The start is never entered again, and banned nodes are never entered.
    """
    prev: dict[str, str] = {}
    queue: deque[str] = deque()

    def enter(w: str, v: str) -> None:
        if w != start and w not in prev and w not in banned:
            prev[w] = v
            queue.append(w)

    for w in first:
        enter(w, start)
    while queue:
        v = queue.popleft()
        for w in follow(v):
            enter(w, v)
    return prev


def path_to(prev: dict[str, str], start: str, goal: str) -> list[str]:
    """The path the search found from start to goal, or an empty list."""
    if goal not in prev:
        return []
    path = [goal]
    while path[-1] != start:
        path.append(prev[path[-1]])
    return path[::-1]


def independent(
    start: str, first: Iterable[str], follow: Next, statement: set[str], goal: str
) -> list[str]:
    """A proof path to ``goal`` whose intermediates avoid the statement's reach."""
    prev = search(start, first, follow, statement - {goal})
    return path_to(prev, start, goal)


def label(statement: bool, proof: bool) -> str:
    """The four-way classification."""
    return {
        (True, False): "Statement only",
        (False, True): "Proof only",
        (True, True): "Both",
        (False, False): "Neither",
    }[statement, proof]


def explain(rec: Records, path: list[str], origin: str, rule: str) -> list[dict]:
    """A path step by step, each edge looked up again in the records."""
    out: list[dict[str, Any]] = []
    for i, name in enumerate(path):
        via: list[str] = []
        if i:
            source = path[i - 1]
            allowed = (ORIGINS[origin],) if i == 1 else rec.fields(source, rule)
            via = [f for f in allowed if name in rec.edges(source, f)]
            if not via:
                raise SystemExit(f"no recorded edge {source} -> {name}")
        row = rec.rows.get(name)
        out.append(
            {
                "decl": name,
                "kind": row[0] if row else None,
                "module": row[1] if row else None,
                "via": via,
            }
        )
    return out


def mathlib_case(rec: Records, start: str, rule: str) -> dict[str, Any]:
    """Reach by origin, member by member, then for the family."""
    follow = rec.follow(rule)
    prev = {o: search(start, rec.edges(start, f), follow) for o, f in ORIGINS.items()}
    statement = set(prev["statement"])
    members = []
    for d in ML_T2:
        route = independent(start, rec.edges(start, "value_refs"), follow, statement, d)
        members.append(
            {
                "destination": d,
                "class": label(d in prev["statement"], d in prev["proof"]),
                "paths": {
                    o: explain(rec, path_to(p, start, d), o, rule)
                    for o, p in prev.items()
                },
                "independent_proof_route": explain(rec, route, "proof", rule),
            }
        )
    t1 = next(m for m in members if m["destination"] == ML_T1)
    return {
        "reached": {o: len(p) for o, p in prev.items()},
        "reached_by_statement_not_proof": len(statement - set(prev["proof"])),
        "reached_by_proof_not_statement": len(set(prev["proof"]) - statement),
        "T1": {
            "class": t1["class"],
            "independent_proof_route": bool(t1["independent_proof_route"]),
        },
        "T2": {
            "class": label(
                *(any(d in prev[o] for d in ML_T2) for o in ("statement", "proof"))
            ),
            "members_with_independent_proof_route": [
                m["destination"] for m in members if m["independent_proof_route"]
            ],
        },
        "members": members,
    }


def blocked(rec: Records, start: str) -> list[dict[str, Any]]:
    """Reach under the library rule with named declarations removed."""
    follow = rec.follow("library")
    out = []
    for size in range(1, len(BLOCKS) + 1):
        for names in combinations(BLOCKS, size):
            banned = frozenset(x for n in names for x in BLOCKS[n])
            row: dict[str, Any] = {"removed": list(names)}
            for o, f in ORIGINS.items():
                prev = search(start, rec.edges(start, f), follow, banned)
                hits = [d for d in ML_T2 if d in prev]
                near = min(
                    (path_to(prev, start, d) for d in hits), key=len, default=[]
                )
                row[o] = {
                    "T1": ML_T1 in prev,
                    "T1_path": explain(
                        rec, path_to(prev, start, ML_T1), o, "library"
                    ),
                    "T2": bool(hits),
                    "T2_members": hits,
                    "nearest_T2_path": explain(rec, near, o, "library"),
                }
            out.append(row)
    return out


def self_test() -> None:
    """Traversal rules on an invented graph with known answers."""

    def row(name: str, kind: str, t: str = "", v: str = "", c: str = "") -> str:
        return json.dumps(
            {
                "name": name,
                "kind": kind,
                "module": "M",
                "type_refs": t.split(),
                "value_refs": v.split(),
                "constructors": c.split(),
            }
        )

    rec = Records(
        [
            row("t", "theorem", "angle", "angle lemma t"),
            row("angle", "def", "R", "existence"),
            row("existence", "theorem", "R", "goal"),
            row("lemma", "theorem", "R", "goal"),
            row("R", "inductive", "", "", "R.mk"),
            row("R.mk", "constructor", "field"),
            row("field", "def"),
            row("goal", "theorem", "R"),
        ]
    )
    lib, full, dfn = (rec.follow(r) for r in RULES)
    s = search("t", rec.edges("t", "type_refs"), lib)
    assert path_to(s, "t", "goal") == ["t", "angle", "existence", "goal"]
    assert "field" not in s
    assert "field" in search("t", rec.edges("t", "type_refs"), full)
    d = search("t", rec.edges("t", "type_refs"), dfn)
    assert {"existence", "field"} <= set(d)
    assert "goal" not in d
    p = rec.edges("t", "value_refs")
    # The destination is exempt; "lemma" lies outside the statement's reach.
    assert independent("t", p, lib, set(s), "goal") == ["t", "lemma", "goal"]
    assert independent("t", ("angle", "t"), lib, set(s), "goal") == []
    assert "goal" not in search("t", ("angle",), lib, {"existence"})
    assert "t" not in search("t", p, lib)
    assert [label(a, b) for a in (True, False) for b in (True, False)] == [
        "Both",
        "Statement only",
        "Proof only",
        "Neither",
    ]
    print("self-test passed")


def main(argv: list[str]) -> None:
    """Write evidence.json and print a summary."""
    if argv == ["--self-test"]:
        self_test()
        return
    mm_dir, ml_dir, deps, out_dir = (Path(a) for a in argv[:4])
    if (out_dir / "evidence.json").exists():
        raise SystemExit("run exists; choose a new run name")
    snapshot = MO_010C / "runs" / "snapshot-v1" / "evidence.json"
    inputs = {
        "metamath statements.jsonl": mm_dir / "statements.jsonl",
        "mathlib modules.jsonl": ml_dir / "modules.jsonl",
        "dependencies.jsonl": deps,
        "MO-010C snapshot-v1 evidence.json": snapshot,
    }
    with ThreadPoolExecutor(4) as pool:
        hashes = {k: pool.submit(tl.sha256, v) for k, v in inputs.items()}
        with deps.open(encoding="utf-8") as f:
            rec = Records(f)
        input_sha256 = {k: h.result() for k, h in hashes.items()}
    rows = tl.setmm_rows(mm_dir)
    for n in [*MATHLIB.values(), *ML_T2, *(x for b in BLOCKS.values() for x in b)]:
        if n not in rec.rows:
            raise SystemExit(f"no Mathlib record: {n}")
    for n in [*SETMM.values(), *MM_T2]:
        if n not in rows:
            raise SystemExit(f"no set.mm record: {n}")
    authors = {}
    with (ml_dir / "modules.jsonl").open(encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            authors[m["module"]] = m["authors"]

    # Checks fixed in the brief.
    listed = json.loads(snapshot.read_text(encoding="utf-8"))["theorems"]
    four = next(t for t in listed if t["number"] == 4)
    lib = rec.follow("library")
    merged = search(MATHLIB["A1"], lib(MATHLIB["A1"]), lib)
    ml_numbers = sorted(
        t["number"]
        for t in listed
        if t["number"] != 4 and any(d["decl"] in merged for d in t["mathlib_decls"])
    )

    def refs(n: str) -> list[str]:
        return rows.get(n, {}).get("proof_references", [])

    mm_prev = {i: search(x, refs(x), refs) for i, x in SETMM.items()}
    mm_numbers = sorted(
        t["number"]
        for t in listed
        if t["number"] != 4 and any(x in mm_prev["B1"] for x in t["setmm_labels"])
    )
    checks = {
        "surjOn_sin_refers_directly_to_T1": ML_T1
        in rec.edges("Real.surjOn_sin", "value_refs"),
        "mathlib_4_reach_as_recorded": ml_numbers == four["mathlib_reaches"],
        "setmm_4_reach_as_recorded": mm_numbers == four["setmm_reaches"],
    }

    mathlib: dict[str, Any] = {}
    for i, start in MATHLIB.items():
        module = rec.rows[start][1]
        mathlib[i] = {
            "decl": start,
            "module": module,
            "module_authors": authors.get(module, []),
            "direct_type_refs": list(rec.edges(start, "type_refs")),
            "direct_value_refs": list(rec.edges(start, "value_refs")),
            "rules": {r: mathlib_case(rec, start, r) for r in RULES},
            "library_rule_with_declarations_removed": blocked(rec, start),
        }

    pi = search("Real.pi", lib("Real.pi"), lib)
    # P2: is each named declaration on every statement path, and on every
    # shortest one? Removing it answers both.
    a1 = MATHLIB["A1"]
    first = rec.edges(a1, "type_refs")
    base = path_to(search(a1, first, lib), a1, ML_T1)
    cuts = {}
    for x in ("Real.arcsin", "Real.surjOn_sin"):
        rest = path_to(search(a1, first, lib, {x}), a1, ML_T1)
        cuts[x] = {
            "on_reported_shortest_path": x in base,
            "on_every_path": bool(base) and not rest,
            "on_every_shortest_path": bool(base)
            and (not rest or len(rest) > len(base)),
            "shortest_path_without_it": explain(rec, rest, "statement", "library"),
        }

    setmm = {}
    for i, x in SETMM.items():
        paths = {d: path_to(mm_prev[i], x, d) for d in MM_T2}
        for p in paths.values():
            for v, w in zip(p, p[1:], strict=False):
                if w not in refs(v):
                    raise SystemExit(f"no recorded edge {v} -> {w}")
        setmm[i] = {
            "label": x,
            "statement": rows[x]["math"],
            "credits": rows[x].get("credits", []),
            "statement_origin": "not measurable from this record",
            "reached_by_proof": len(mm_prev[i]),
            "T1": bool(paths[MM_T1]),
            "T2": any(paths.values()),
            "members": [{"destination": d, "path": p} for d, p in paths.items()],
        }

    evidence = {
        "schema": SCHEMA,
        "semantics": "First edge from a Mathlib theorem's type (statement) or "
        "value (proof); rules, destinations and classes as defined in BRIEF.md. "
        "set.mm: proof reference tables only. Paths are shortest, one of "
        "possibly several.",
        "input_sha256": input_sha256,
        "code_sha256": {
            "origins.py": tl.sha256(HERE / "origins.py", lf=True),
            "two_libraries.py": tl.sha256(MO_010C / "two_libraries.py", lf=True),
        },
        "brief_sha256": tl.sha256(HERE / "BRIEF.md", lf=True),
        "checks": checks,
        "destinations": {
            "mathlib": {"T1": ML_T1, "T2": ML_T2},
            "setmm": {"T1": MM_T1, "T2": MM_T2},
        },
        "mathlib": mathlib,
        "pi_alone": {
            "T1": ML_T1 in pi,
            "T2_members": [d for d in ML_T2 if d in pi],
            "paths": {d: path_to(pi, "Real.pi", d) for d in ML_T2 if d in pi},
        },
        "p2_named_declarations": cuts,
        "setmm": setmm,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(checks))
    for i, case in mathlib.items():
        for r, c in case["rules"].items():
            print(i, r, c["reached"], "T1", c["T1"], "T2", c["T2"])
    for i, c in setmm.items():
        print(i, c["label"], c["reached_by_proof"], "T1", c["T1"], "T2", c["T2"])


if __name__ == "__main__":
    main(sys.argv[1:])
