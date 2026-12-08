"""MO-010C named: which steps of a proof its sources name.

A recorded reference from u to v is *source-named* when the text of
either end names the other:

- down: u's text names v (a proof citing its step);
- up: v's text names u (a lemma saying what it is for).

The text is, in set.mm, the comment (a ``~ label`` citation); in Mathlib,
the docstring and the ``--`` comments inside the proof, where a backticked
identifier names a declaration if it equals its full name or a dotted
suffix of it (``hasSum_arctan`` names ``Real.hasSum_arctan``). A name in
the text without a recorded reference is not an edge.

For each matched theorem the script records:

- the named closure: what the proof reaches through source-named
  references only, and which listed theorems it contains, with a path;
- for #14 and #26, each step of the witness paths in ``paths.py``'s
  evidence, marked down, up or unnamed.

It also measures, across each whole library, how many recorded references
are named down, as a baseline for the rest.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/named.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1/evidence.json \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/paths-v1/evidence.json \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/named-v1
"""

from collections import Counter, deque
from collections.abc import Callable, Iterable
import json
from pathlib import Path
import re
import sys
from typing import Any

sys.path.insert(0, str(Path(__file__).parent))
import focus  # noqa: E402
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010c-named/0.1.0"
BACKTICKED = re.compile(r"`([^`\s]+)`")
CITED = re.compile(r"~\s+(\S+)")


class MathlibText:
    """Backticked identifiers in each declaration's docstring and comments."""

    def __init__(self, ml_dir: Path, ml_raw: Path) -> None:
        """Index declaration locations in the pinned source."""
        self.raw = ml_raw
        self.where: dict[str, tuple[str, int]] = {}
        with (ml_dir / "declarations.jsonl").open(encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                self.where[d["name"]] = (d["module"], d["line"])
        self.files: dict[str, list[str]] = {}
        self.cache: dict[str, frozenset[str]] = {}

    def tokens(self, name: str) -> frozenset[str]:
        """The identifiers the declaration's own text names."""
        if name in self.cache:
            return self.cache[name]
        found: set[str] = set()
        if name in self.where:
            module, line = self.where[name]
            if module not in self.files:
                path = self.raw / (module.replace(".", "/") + ".lean")
                self.files[module] = (
                    path.read_text(encoding="utf-8").splitlines()
                    if path.exists()
                    else []
                )
            if self.files[module]:
                doc, steps = focus.doc_and_steps(self.files[module], line)
                for t in (doc, *steps):
                    found.update(BACKTICKED.findall(t))
        self.cache[name] = frozenset(found)
        return self.cache[name]


def names(tokens: Iterable[str], name: str) -> str | None:
    """The token that names a declaration, if any."""
    for t in sorted(tokens):
        if name == t or name.endswith("." + t):
            return t
    return None


def setmm_how(rows: dict[str, dict]) -> Callable[[str, str], str | None]:
    """How a set.mm reference u -> v is named, if it is."""
    cites: dict[str, set[str]] = {}

    def of(label: str) -> set[str]:
        if label not in cites:
            cites[label] = set(CITED.findall(rows.get(label, {}).get("comment", "")))
        return cites[label]

    def how(u: str, v: str) -> str | None:
        if v in of(u):
            return f"down: ~ {v}"
        if u in of(v):
            return f"up: ~ {u}"
        return None

    return how


def mathlib_how(graph: tl.Graph, text: MathlibText) -> Callable[[int, int], str | None]:
    """How a Mathlib reference u -> v is named, if it is."""

    def how(u: int, v: int) -> str | None:
        t = names(text.tokens(graph.names[u]), graph.names[v])
        if t is not None:
            return f"down: `{t}`"
        t = names(text.tokens(graph.names[v]), graph.names[u])
        if t is not None:
            return f"up: `{t}`"
        return None

    return how


def named_bfs(
    start: Any,
    refs: Callable[[Any], Iterable[Any]],
    how: Callable[[Any, Any], str | None],
) -> dict[Any, tuple[Any, str] | None]:
    """Breadth-first search over source-named references; predecessors."""
    prev: dict[Any, tuple[Any, str] | None] = {start: None}
    queue = deque([start])
    while queue:
        u = queue.popleft()
        for v in refs(u):
            if v not in prev and (h := how(u, v)) is not None:
                prev[v] = (u, h)
                queue.append(v)
    return prev


def trace(prev: dict[Any, tuple[Any, str] | None], goal: Any) -> list[tuple[Any, str]]:
    """The path to goal as (node, how the step into it is named) pairs."""
    path: list[tuple[Any, str]] = []
    step: Any = goal
    while (entry := prev[step]) is not None:
        path.append((step, entry[1]))
        step = entry[0]
    path.append((step, ""))
    return path[::-1]


def closure_record(
    prev: dict[Any, tuple[Any, str] | None],
    targets: list[Any],
    show: Callable[[Any], dict[str, Any]],
) -> dict[str, Any]:
    """Named-closure size and named paths to the listed targets inside it."""
    return {
        "named_closure_size": len(prev),
        "listed_reached": len(targets),
        "listed_reached_by_named_path": [
            {
                "target": show(x),
                "named_path": [show(n) | {"named": h} for n, h in trace(prev, x)],
            }
            for x in targets
            if x in prev
        ],
    }


def main(argv: list[str]) -> None:
    """Write evidence.json and print a summary."""
    mm_dir, ml_dir, ml_raw, deps, reach_path, paths_path, out_dir = (
        Path(a) for a in argv[:7]
    )
    rows = tl.setmm_rows(mm_dir)
    graph = tl.Graph(deps)
    text = MathlibText(ml_dir, ml_raw)
    reach = json.loads(reach_path.read_text(encoding="utf-8"))
    paths = json.loads(paths_path.read_text(encoding="utf-8"))
    mm_how = setmm_how(rows)
    ml_how = mathlib_how(graph, text)

    def mm_refs(u: str) -> list[str]:
        return rows.get(u, {}).get("proof_references", [])

    def ml_refs(u: int) -> Iterable[int]:
        return graph.adj[u]

    def mm_show(x: str) -> dict[str, Any]:
        return {"label": x}

    def ml_show(x: int) -> dict[str, Any]:
        return {"decl": graph.names[x], "module": graph.module.get(x)}

    theorems: list[dict[str, Any]] = []
    for t in reach["theorems"]:
        mm_start = t["setmm_labels"][0]
        ml_start = graph.ids[t["mathlib_decls"][0]["decl"]]
        mm_direct = set(mm_refs(mm_start))
        ml_direct = set(ml_refs(ml_start))
        theorems.append(
            {
                "number": t["number"],
                "title": t["title"],
                "setmm": {
                    "start": mm_start,
                    "direct_references": len(mm_direct),
                    "direct_named": sorted(
                        f"{v} [{rows[v].get('kind')}] ({h})"
                        for v in mm_direct
                        if (h := mm_how(mm_start, v)) is not None
                    ),
                }
                | closure_record(
                    named_bfs(mm_start, mm_refs, mm_how),
                    t["setmm_reached_labels"],
                    mm_show,
                ),
                "mathlib": {
                    "start": graph.names[ml_start],
                    "direct_references": len(ml_direct),
                    "direct_named": sorted(
                        f"{graph.names[v]} [{graph.kind.get(v)}] ({h})"
                        for v in ml_direct
                        if (h := ml_how(ml_start, v)) is not None
                    ),
                }
                | closure_record(
                    named_bfs(ml_start, ml_refs, ml_how),
                    [graph.ids[d["decl"]] for d in t["mathlib_reached_decls"]],
                    ml_show,
                ),
            }
        )

    witness = []
    for t in paths["theorems"]:
        witness.append(
            {
                "number": t["number"],
                "setmm": [
                    [
                        {
                            "label": v,
                            "kind": rows[v].get("kind"),
                            "named": mm_how(u, v) if u else None,
                        }
                        for u, v in zip([None, *p["path"]], p["path"], strict=False)
                    ]
                    for p in t["setmm"]
                ],
                "mathlib": [
                    [
                        {
                            "decl": s["decl"],
                            "kind": graph.kind.get(graph.ids[s["decl"]]),
                            "named": ml_how(graph.ids[u["decl"]], graph.ids[s["decl"]])
                            if u
                            else None,
                        }
                        for u, s in zip([None, *p["path"]], p["path"], strict=False)
                    ]
                    for p in t["mathlib"]
                ],
            }
        )

    # Baseline: references named down, across each library.
    mm_edges = mm_named = mm_proofs_citing = 0
    mm_kinds: Counter[str] = Counter()
    for r in rows.values():
        refs = set(r.get("proof_references", []))
        hit = refs & set(CITED.findall(r.get("comment", "")))
        mm_edges += len(refs)
        mm_named += len(hit)
        mm_proofs_citing += bool(hit)
        mm_kinds.update(str(rows[v].get("kind")) for v in hit)
    ml_edges = ml_named = ml_decls_citing = 0
    ml_kinds: Counter[str] = Counter()
    for u in range(len(graph.names)):
        n = graph.names[u]
        if not graph.module.get(u, "").startswith("Mathlib"):
            continue
        toks = text.tokens(n)
        hit = (
            [v for v in graph.adj[u] if names(toks, graph.names[v]) is not None]
            if toks
            else []
        )
        ml_edges += len(graph.adj[u])
        ml_named += len(hit)
        ml_decls_citing += bool(hit)
        ml_kinds.update(str(graph.kind.get(v)) for v in hit)
    baseline = {
        "setmm": {
            "references": mm_edges,
            "named_down": mm_named,
            "labels_naming_a_reference": mm_proofs_citing,
            "named_down_by_target_kind": dict(mm_kinds.most_common()),
        },
        "mathlib_modules": {
            "references": ml_edges,
            "named_down": ml_named,
            "declarations_naming_a_reference": ml_decls_citing,
            "named_down_by_target_kind": dict(ml_kinds.most_common()),
        },
    }

    def tally(lib: str) -> dict[str, int]:
        return {
            "theorems": len(theorems),
            "with_a_named_direct_reference": sum(
                1 for r in theorems if r[lib]["direct_named"]
            ),
            "listed_reached": sum(r[lib]["listed_reached"] for r in theorems),
            "listed_reached_by_named_path": sum(
                len(r[lib]["listed_reached_by_named_path"]) for r in theorems
            ),
        }

    summary = {"setmm": tally("setmm"), "mathlib": tally("mathlib")}
    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "A recorded reference u -> v is source-named down when "
        "u's text names v and up when v's text names u. set.mm text: the "
        "comment's `~ label` citations. Mathlib text: backticked identifiers "
        "in the docstring and proof comments, matching a full name or a "
        "dotted suffix. Baseline counts references named down only; for "
        "Mathlib, declarations in Mathlib modules.",
        "input_sha256": {
            "statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
            "declarations.jsonl": tl.sha256(ml_dir / "declarations.jsonl"),
            "dependencies.jsonl": tl.sha256(deps),
            "two_libraries evidence.json": tl.sha256(reach_path),
            "paths evidence.json": tl.sha256(paths_path),
        },
        "code_sha256": {
            n: tl.sha256(here / n, lf=True)
            for n in ("named.py", "focus.py", "two_libraries.py")
        },
        "baseline": baseline,
        "summary": summary,
        "theorems": theorems,
        "witness_paths": witness,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps({"baseline": baseline, "summary": summary}, indent=1))
    for w in witness:
        print(f"== #{w['number']}")
        for lib, key in (("setmm", "label"), ("mathlib", "decl")):
            for p in w[lib]:
                print(
                    f"  {lib:7}",
                    " ".join(f"{'=' if s['named'] else '-'}> {s[key]}" for s in p[1:]),
                )


if __name__ == "__main__":
    main(sys.argv[1:])
