"""MO-010E: a second computation of the results, sharing no code with reach.py.

It walks backward from each candidate instead of forward from each source,
rebuilds the families from the stored records, and compares reach, outcomes
and results with a saved run. Standard library only.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010e-theorem-families/recheck.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d/statements.jsonl \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010e-theorem-families/runs/reach-v1/evidence.json
"""

import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).parent
STARTS = {
    4: (
        ["cphpyth"],
        ["EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two"],
    ),
    48: (["dirith"], ["Nat.infinite_setOfPred_prime_and_eq_mod"]),
    67: (["etransc"], ["Complex.transcendental_e"]),
    81: (
        ["prmrec"],
        [
            "Theorems100.Real.tendsto_sum_one_div_prime_atTop",
            "not_summable_one_div_on_primes",
        ],
    ),
}
SKIP = {48: "PS03 PS04 PM08 PM09 PM10 PM12 PM13", 81: "PS13 PM18 PM19"}
WORDS = ["neither", "Mathlib only", "set.mm only", "both"]


def table(name: str) -> dict[str, dict[str, str]]:
    """One CSV file by ID."""
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return {r["id"]: r for r in csv.DictReader(f)}


def backward(path: str, name: str, fields: list[str]) -> dict[str, list[str]]:
    """Which records refer to each name."""
    users: dict[str, list[str]] = {}
    with Path(path).open(encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            for ref in {r for k in fields for r in d.get(k) or []}:
                users.setdefault(ref, []).append(d[name])
    return users


def above(users: dict[str, list[str]], target: str) -> set[str]:
    """Every record from which the target can be reached."""
    seen: set[str] = set()
    todo = [target]
    while todo:
        for u in users.get(todo.pop(), []):
            if u not in seen:
                seen.add(u)
                todo.append(u)
    return seen


def step_of(r: dict[str, str], same_only: bool, drop_d: bool, clip: set[str]) -> int:
    """1, 2 or 3 for the first family holding a declaration; 9 for none."""
    if r["comment"] == "reference":
        return 1
    if r["restatement"] == "yes" or r["library_presents_as_form"] == "yes":
        return 2
    to = r["same_to_reference"] == "yes"
    back = r["same_from_reference"] == "yes"
    if not same_only:
        to = to or r["changed_to_reference"] == "yes" or r["id"] in clip
        back = back or (
            r["changed_from_reference"] == "yes"
            and not (drop_d and r["object_change"] == "D")
        )
    return 3 if to and back else 9


def main(argv: list[str]) -> None:
    """Recompute, compare, and print the number of differences."""
    saved = json.loads(Path(argv[2]).read_text(encoding="utf-8"))
    one = table("classification-claude.csv")
    for i, r in table("classification-claude-supplement.csv").items():
        one[i] = {**one[i], **{k: v for k, v in r.items() if "_reference" in k}}
        one[i]["object_change"] = r["object_change"]
    two = table("reader-2/RESPONSES.csv")
    clip = set(table("reconsideration-clipping.csv"))
    users = (
        backward(argv[0], "label", ["proof_references"]),
        backward(argv[1], "name", ["type_refs", "value_refs"]),
    )
    reach = {}
    for i, r in one.items():
        side = 0 if r["library"] == "set.mm" else 1
        reach[i] = (side, above(users[side], r["declaration"]))
    settings = {
        "registered": (False, False, set()),
        "rule D excluded": (False, True, set()),
        "clipping accepted": (False, False, clip),
        "both adjustments": (False, True, clip),
        "same object only": (True, False, set()),
    }
    compared = differences = 0
    for c in saved["conclusions"]:
        s, only = int(c["source"]), c["mathlib_source_alone"]
        letter = "P" if c["destination"] == "11" else "V"
        skip = SKIP.get(s, "").split()
        hit = {}
        for i, (side, start) in reach.items():
            if i[0] != letter or i in skip:
                continue
            starts = [only] if side and only else STARTS[s][side]
            # WHY: a source is not counted as reaching itself around a cycle.
            if any(x in start and x != one[i]["declaration"] for x in starts):
                hit[i] = side
        listed = {x.split()[0] for v in c["reached_candidates"].values() for x in v}
        compared += 1
        differences += listed != set(hit)
        for name, (same_only, drop_d, clipped) in settings.items():
            for analysis, first in (("primary", 1), ("secondary", 2)):
                found = []
                for rows, extra in ((one, clipped), (two, set())):
                    level = {i: step_of(rows[i], same_only, drop_d, extra) for i in hit}
                    found.append(
                        [
                            WORDS[
                                2 * any(hit[i] == 0 and level[i] <= n for i in hit)
                                + any(hit[i] == 1 and level[i] <= n for i in hit)
                            ]
                            for n in range(first, 4)
                        ]
                    )
                a, b = (set(x) for x in found)
                kinds = {
                    (True, True): "shared settled" if a == b else "conflicting settled",
                    (False, False): "unsettled for both",
                }
                answer = kinds.get((len(a) == 1, len(b) == 1), "reader-dependent")
                old = c["treatments"][name][analysis]["shared"]
                compared += 3
                differences += answer != old["result"]
                differences += found[0] != list(old["reader_1"].values())
                differences += found[1] != list(old["reader_2"].values())
    print(f"{compared} comparisons, {differences} differences")
    raise SystemExit(differences > 0)


if __name__ == "__main__":
    main(sys.argv[1:])
