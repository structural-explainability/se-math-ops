"""MO-010C: the same theorems in set.mm and Mathlib, Basel first.

Both libraries record which of Freek Wiedijk's 100 theorems they
formalize. set.mm says it in comments ("This is Metamath 100 proof #14"),
and Mathlib in ``docs/100.yaml``. Joining the two on the list number gives
a correspondence taken from the sources, not from the investigator.

For each list number formalized in both libraries, this script asks which
other matched list theorems the proof reaches:

- set.mm: transitive closure over distinct proof reference-table labels;
- Mathlib: transitive closure over type and value references of the
  elaborated declarations, which include what automation inserted
  (instances, ``simp`` lemmas). A reference cycle, if any, is counted, and
  reach through it may be incomplete.

For Basel (list number 14) it also records each library's stated approach
(quoted), credit, the proof's own lemma family, and where each closure
draws from (set.mm parts, Mathlib areas).

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010c-basel-two-libraries/two_libraries.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010c-basel-two-libraries/runs/snapshot-v1
"""

from array import array
from collections import Counter, deque
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any

from se_math_ops.provenance.lean import parse_theorem_list

SCHEMA = "se-math-ops/mo-010c-two-libraries/0.1.0"
LISTED = re.compile(r"Metamath 100 proofs? #?\s*(\d+)", re.IGNORECASE)
BASEL = 14


def sha256(path: Path, lf: bool = False) -> str:
    """SHA-256 of a file; with ``lf``, of its bytes with LF line endings."""
    data = path.read_bytes()
    return hashlib.sha256(data.replace(b"\r\n", b"\n") if lf else data).hexdigest()


def text(comment: str) -> str:
    """A comment with whitespace normalized."""
    return " ".join(comment.split())


# --- set.mm ------------------------------------------------------------------


def setmm_rows(derived: Path) -> dict[str, dict]:
    """Statements by label."""
    rows = {}
    with (derived / "statements.jsonl").open(encoding="utf-8") as f:
        for line in f:
            r = json.loads(line)
            rows[r["label"]] = r
    return rows


def setmm_listed(rows: dict[str, dict]) -> dict[int, list[str]]:
    """List number -> labels whose comment names it."""
    out: dict[int, list[str]] = {}
    for label, r in rows.items():
        for m in LISTED.finditer(text(r.get("comment", ""))):
            out.setdefault(int(m.group(1)), []).append(label)
    return out


def setmm_closure(rows: dict[str, dict], start: str) -> set[str]:
    """Labels transitively reachable through proof reference tables."""
    seen: set[str] = set()
    queue = deque(rows.get(start, {}).get("proof_references", []))
    while queue:
        label = queue.popleft()
        if label not in seen:
            seen.add(label)
            queue.extend(rows.get(label, {}).get("proof_references", []))
    seen.discard(start)
    return seen


# --- Mathlib -----------------------------------------------------------------


class Graph:
    """Declaration references as integer adjacency arrays."""

    def __init__(self, dependencies: Path) -> None:
        """Read dependencies.jsonl; names seen only as references get ids too."""
        self.ids: dict[str, int] = {}
        self.names: list[str] = []
        self.adj: list[array] = []
        self.module: dict[int, str] = {}
        self.kind: dict[int, str] = {}
        with dependencies.open(encoding="utf-8") as f:
            for line in f:
                d = json.loads(line)
                i = self.id(d["name"])
                refs = set(d["type_refs"]) | set(d["value_refs"])
                refs.discard(d["name"])
                # WHY: sorted, so ids do not depend on string hash order.
                self.adj[i] = array("i", sorted(self.id(r) for r in sorted(refs)))
                self.module[i] = d["module"]
                self.kind[i] = d["kind"]

    def id(self, name: str) -> int:
        """The integer id of a name, assigned on first sight."""
        i = self.ids.get(name)
        if i is None:
            i = self.ids[name] = len(self.names)
            self.names.append(name)
            self.adj.append(array("i"))
        return i

    def reach(self, bits: dict[int, int]) -> tuple[list[int], int]:
        """For every node reached from a target: the OR of target bits below it.

        Iterative depth-first search with memoized masks. Returns the masks
        and the number of back edges (cycles) met.
        """
        n = len(self.names)
        state = bytearray(n)
        mask = [0] * n
        bit = [0] * n
        for i, b in bits.items():
            bit[i] |= b
        back = 0
        for root in bits:
            if state[root]:
                continue
            stack, pos = [root], [0]
            state[root] = 1
            while stack:
                v = stack[-1]
                a = self.adj[v]
                i = pos[-1]
                if i < len(a):
                    pos[-1] = i + 1
                    w = a[i]
                    if state[w] == 0:
                        state[w] = 1
                        stack.append(w)
                        pos.append(0)
                    elif state[w] == 1:
                        back += 1
                else:
                    m = 0
                    for w in a:
                        m |= mask[w] | bit[w]
                    mask[v] = m
                    state[v] = 2
                    stack.pop()
                    pos.pop()
        return mask, back

    def closure(self, start: int) -> set[int]:
        """Ids transitively reachable from one declaration."""
        seen: set[int] = set()
        queue = deque(self.adj[start])
        while queue:
            v = queue.popleft()
            if v not in seen:
                seen.add(v)
                queue.extend(self.adj[v])
        seen.discard(start)
        return seen


# --- main --------------------------------------------------------------------


def main(argv: list[str]) -> None:
    """Write evidence.json and print the summary."""
    mm_dir, ml_dir, ml_raw, deps, out_dir = (Path(a) for a in argv[:5])

    rows = setmm_rows(mm_dir)
    mm_listed = setmm_listed(rows)
    entries = parse_theorem_list(
        (ml_raw / "docs" / "100.yaml").read_text(encoding="utf-8")
    )
    graph = Graph(deps)
    ml_listed = {
        # WHY: only declarations with records (in the extracted roots).
        int(e.key): [d for d in e.decls if graph.ids.get(d, -1) in graph.module]
        for e in entries
        if e.key.isdigit()
    }
    ml_entry = {int(e.key): e for e in entries if e.key.isdigit()}
    both = sorted(k for k in mm_listed if ml_listed.get(k))

    # set.mm: the other matched list labels each proof reaches.
    mm_label_number = {lab: k for k in both for lab in mm_listed[k]}
    mm_reached: dict[int, list[str]] = {}
    for k in both:
        labels: set[str] = set()
        for lab in mm_listed[k]:
            labels |= {
                x
                for x in setmm_closure(rows, lab)
                if x in mm_label_number and mm_label_number[x] != k
            }
        mm_reached[k] = sorted(labels)

    # Mathlib: the same, one bit per listed declaration, by memoized masks.
    listed = [(k, d) for k in both for d in ml_listed[k]]
    bits: dict[int, int] = {}
    for j, (_, d) in enumerate(listed):
        i = graph.ids[d]
        bits[i] = bits.get(i, 0) | 1 << j
    mask, back_edges = graph.reach(bits)
    ml_reached: dict[int, list[str]] = {}
    for k in both:
        m = sum_or(mask[graph.ids[d]] for d in ml_listed[k])
        ml_reached[k] = sorted(
            {d for j, (n, d) in enumerate(listed) if m >> j & 1 and n != k}
        )
    decl_number = {d: k for k, d in listed}

    def kind(d: str) -> str:
        return graph.kind[graph.ids[d]]

    theorems: list[dict[str, Any]] = []
    for k in both:
        e = ml_entry[k]
        mm = {mm_label_number[x] for x in mm_reached[k]}
        ml = {decl_number[d] for d in ml_reached[k]}
        # WHY: a list entry may name a class or definition; reaching it means
        # using the notion, not necessarily the theorem.
        ml_thm = {decl_number[d] for d in ml_reached[k] if kind(d) == "theorem"}
        theorems.append(
            {
                "number": k,
                "title": e.title,
                "setmm_labels": mm_listed[k],
                "setmm_credit": [
                    c for lab in mm_listed[k] for c in rows[lab].get("credits", [])
                ],
                "mathlib_decls": [{"decl": d, "kind": kind(d)} for d in ml_listed[k]],
                "mathlib_list_authors": e.authors,
                "setmm_reached_labels": mm_reached[k],
                "mathlib_reached_decls": [
                    {"decl": d, "kind": kind(d)} for d in ml_reached[k]
                ],
                "setmm_reaches": sorted(mm),
                "mathlib_reaches": sorted(ml),
                "mathlib_reaches_by_theorem": sorted(ml_thm),
                "reached_in_both": sorted(mm & ml),
                "reached_in_both_by_theorem": sorted(mm & ml_thm),
            }
        )

    # Basel in detail.
    sections = json.loads((mm_dir / "sections.json").read_text(encoding="utf-8"))
    part_title = {s["index"]: s["title"] for s in sections}
    module_area = {}
    module_authors = {}
    with (ml_dir / "modules.jsonl").open(encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            module_area[m["module"]] = m["area"]
            module_authors[m["module"]] = m["authors"]

    mm_basel = mm_listed[BASEL][0]
    mm_close = setmm_closure(rows, mm_basel)
    mm_assert = {x for x in mm_close if rows.get(x, {}).get("keyword") in {"a", "p"}}
    family = sorted(
        x
        for x, r in rows.items()
        if x.startswith(mm_basel + "lem") and r["keyword"] == "p"
    )
    ml_basel = ml_listed[BASEL][0]
    bi = graph.ids[ml_basel]
    ml_close = graph.closure(bi)
    ml_in_roots = {i for i in ml_close if i in graph.module}
    basel: dict[str, Any] = {
        "setmm": {
            "label": mm_basel,
            "comment": text(rows[mm_basel]["comment"]),
            "credits": rows[mm_basel].get("credits", []),
            "lemma_family": family,
            "lemma_family_in_closure": sum(1 for x in family if x in mm_close),
            "lemma_family_credits": {x: rows[x].get("credits", []) for x in family},
            "closure_labels": len(mm_close),
            "closure_assertions": len(mm_assert),
            "closure_by_part": dict(
                Counter(
                    part_title[rows[x]["section"][0]]
                    for x in mm_assert
                    if rows[x].get("section")
                ).most_common()
            ),
        },
        "mathlib": {
            "decl": ml_basel,
            "module": graph.module[bi],
            "module_authors": module_authors.get(graph.module[bi], []),
            "list_authors": ml_entry[BASEL].authors,
            "direct_references_in_roots": sum(
                1 for i in graph.adj[bi] if i in graph.module
            ),
            # WHY: tactic internals (`ring`, `norm_num`) left out, by name.
            "direct_theorems_outside_tactics": sorted(
                graph.names[i]
                for i in graph.adj[bi]
                if graph.kind.get(i) == "theorem"
                and not graph.module[i].startswith("Mathlib.Tactic")
                and not graph.names[i].startswith("Mathlib.")
            ),
            "closure_declarations": len(ml_close),
            "closure_in_extracted_roots": len(ml_in_roots),
            "closure_by_kind": dict(
                Counter(graph.kind[i] for i in ml_in_roots).most_common()
            ),
            "closure_by_area": dict(
                Counter(
                    module_area.get(graph.module[i], "?") for i in ml_in_roots
                ).most_common()
            ),
        },
    }

    def edges(key: str) -> int:
        return sum(len(t[key]) for t in theorems)

    b14 = next(t for t in theorems if t["number"] == BASEL)
    summary = {
        "setmm_list_numbers": len(mm_listed),
        "mathlib_list_numbers_with_decl": sum(1 for v in ml_listed.values() if v),
        "in_both": len(both),
        "mathlib_reference_cycles_met": back_edges,
        "reach_edges": {
            "setmm": edges("setmm_reaches"),
            "mathlib": edges("mathlib_reaches"),
            "mathlib_by_theorem": edges("mathlib_reaches_by_theorem"),
            "both": edges("reached_in_both"),
            "both_by_theorem": edges("reached_in_both_by_theorem"),
        },
        "basel": {
            "setmm_reaches": b14["setmm_reaches"],
            "mathlib_reaches": b14["mathlib_reaches"],
            "mathlib_reaches_by_theorem": b14["mathlib_reaches_by_theorem"],
            "setmm_closure_assertions": basel["setmm"]["closure_assertions"],
            "mathlib_closure_in_roots": basel["mathlib"]["closure_in_extracted_roots"],
        },
    }
    here = Path(__file__).parent
    evidence = {
        "schema": SCHEMA,
        "semantics": "List numbers from set.mm comments and Mathlib docs/100.yaml. "
        "set.mm reach: distinct proof reference-table labels. Mathlib reach: "
        "type and value references, including automation-inserted ones.",
        "input_sha256": {
            "statements.jsonl": sha256(mm_dir / "statements.jsonl"),
            "sections.json": sha256(mm_dir / "sections.json"),
            "modules.jsonl": sha256(ml_dir / "modules.jsonl"),
            "docs/100.yaml": sha256(ml_raw / "docs" / "100.yaml"),
            "dependencies.jsonl": sha256(deps),
        },
        "code_sha256": {"two_libraries.py": sha256(here / "two_libraries.py", lf=True)},
        "summary": summary,
        "basel": basel,
        "theorems": theorems,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(summary, indent=1))


def sum_or(masks) -> int:
    """Bitwise OR of masks."""
    out = 0
    for m in masks:
        out |= m
    return out


if __name__ == "__main__":
    main(sys.argv[1:])
