"""MO-010E: which conclusions survive each interpretation and treatment?

Definitions are fixed in ``BRIEF.md``. The treatments of rules D and C, and
the names used here, are fixed in ``ADDENDUM.md``. Both were written before
this script was run on real data. The brief's hash is checked, and the
addendum's hash is recorded in the evidence.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010e-theorem-families/reach.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d \
        path/to/dependencies.jsonl \
        exploratory/investigations/mo-010e-theorem-families/runs/reach-v1

``--self-test`` checks the settlement logic on invented cases instead.
"""

from collections.abc import Iterable
from itertools import product
import json
from pathlib import Path
import sys
from typing import Any

HERE = Path(__file__).parent
MO_010C = HERE.parent / "mo-010c-basel-two-libraries"
MO_010D = HERE.parent / "mo-010d-statement-or-proof"
sys.path[:0] = [str(HERE), str(MO_010C), str(MO_010D)]
import compare as cp  # noqa: E402
import origins  # noqa: E402
import two_libraries as tl  # noqa: E402

SCHEMA = "se-math-ops/mo-010e-reach/0.1.0"
FIXED = {
    "BRIEF.md": "a34529027baba1c210ca3c8438a360522cca88645e7fca8e277b638812700a62",
    "classification-claude.csv": "81e25688e8c9312af011e14187debc1529932c59676e88dc6734d51e9c990766",
    "classification-claude-supplement.csv": "ebb628c4040f71d6814f9a39152b14f88e61cd2282fa83c554f9df01e15edcb1",
    "reader-2/RESPONSES.csv": "2873132c588dcd7ebf9f3f756851e4bd0cc514fd046c62f180da6033d6415719",
}
LIBRARIES = ("set.mm", "Mathlib")
SOURCES = {
    "4": {
        "set.mm": ["cphpyth"],
        "Mathlib": [
            "EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two"
        ],
    },
    "48": {
        "set.mm": ["dirith"],
        "Mathlib": ["Nat.infinite_setOfPred_prime_and_eq_mod"],
    },
    "67": {"set.mm": ["etransc"], "Mathlib": ["Complex.transcendental_e"]},
    "81": {
        "set.mm": ["prmrec"],
        "Mathlib": [
            "Theorems100.Real.tendsto_sum_one_div_prime_atTop",
            "not_summable_one_div_on_primes",
        ],
    },
}
DESTINATIONS = {
    "11": "infinitude of primes",
    "79": "intermediate value theorem",
}
# WHY: fixed in the brief. A source must not reach itself through its own forms.
OWN_FORMS = {
    "48": {
        "dirith",
        "dirith2",
        "Nat.forall_exists_prime_gt_and_eq_mod",
        "Nat.forall_exists_prime_gt_and_modEq",
        "Nat.forall_exists_prime_gt_and_zmodEq",
        "Nat.infinite_setOfPred_prime_and_eq_mod",
        "Nat.infinite_setOfPred_prime_and_modEq",
    },
    "81": {"prmrec", *SOURCES["81"]["Mathlib"]},
}
# Reader 1's record and Reader 2's record in each treatment, and the top family.
TREATMENTS = {
    "registered": ("1", "2", "I3"),
    "rule D excluded": ("1", "2 without D", "I3"),
    "clipping accepted": ("1 with clipping", "2", "I3"),
    "both adjustments": ("1 with clipping", "2 without D", "I3"),
    "same object only": ("1", "2", "I3-same"),
}
Families = dict[str, set[str]]
Outcome = tuple[bool, bool]
NAMES: dict[Outcome, str] = {
    (True, True): "both",
    (True, False): "set.mm only",
    (False, True): "Mathlib only",
    (False, False): "neither",
}


# --- families ----------------------------------------------------------------


def records() -> dict[str, list[cp.Row]]:
    """Each reader's record, and the adjusted copies the addendum names."""
    first = cp.read("classification-claude.csv")
    supplement = cp.read("classification-claude-supplement.csv")
    for r, s in zip(first, supplement, strict=True):
        r.update({c: s[c] for c in [*cp.LINKS, "object_change"]})
        r["other_relationship"] = r["other_relationship"].replace("; ", ";")
    second = cp.read("reader-2/RESPONSES.csv")
    clipping = {r["id"]: r for r in cp.read("reconsideration-clipping.csv")}
    clipped = [
        {
            **r,
            "changed_to_reference": clipping[r["id"]][
                "reconsidered_changed_to_reference"
            ],
        }
        if r["id"] in clipping
        else r
        for r in first
    ]
    return {
        "1": first,
        "1 with clipping": clipped,
        "2": second,
        "2 without D": [cp.without_down(r) for r in second],
    }


def families(rows: list[cp.Row]) -> Families:
    """Members of each interpretation, for all destinations and libraries."""
    order = ["I1", "I2", "I3-same", "I3", "I4"]
    level = {r["id"]: cp.level(r) for r in rows}
    return {
        top: {i for i, v in level.items() if v in order[: n + 1]}
        for n, top in enumerate(order)
    }


def possible(rows: list[cp.Row]) -> Families:
    """The same with every ``unsure`` counted as ``yes``."""
    return families(
        [
            {k: "yes" if v == "unsure" else v for k, v in r.items()}
            if r["comment"] != "reference"
            else r
            for r in rows
        ]
    )


# --- settlement --------------------------------------------------------------


def outcomes(
    reached: dict[str, set[str]], fams: Families, spaces: Iterable[tuple[str, str]]
) -> dict[tuple[str, str], Outcome]:
    """The outcome for each choice of interpretation in the two libraries."""
    return {
        (a, b): (
            bool(reached["set.mm"] & fams[a]),
            bool(reached["Mathlib"] & fams[b]),
        )
        for a, b in spaces
    }


def shared(tops: list[str]) -> list[tuple[str, str]]:
    """The same interpretation in both libraries."""
    return [(t, t) for t in tops]


def varying(tops: list[str]) -> list[tuple[str, str]]:
    """Any interpretation in each library."""
    return list(product(tops, tops))


def result(one: set[Outcome], two: set[Outcome]) -> str:
    """The four results for two readers."""
    if len(one) == len(two) == 1:
        return "shared settled" if one == two else "conflicting settled"
    if len(one) == 1 or len(two) == 1:
        return "reader-dependent"
    return "unsettled for both"


def verdict(
    reached: dict[str, set[str]], one: Families, two: Families, tops: list[str]
) -> dict[str, Any]:
    """Outcomes, settlement and result in both spaces."""
    out: dict[str, Any] = {}
    for space, combinations in (("shared", shared(tops)), ("varying", varying(tops))):
        a = outcomes(reached, one, combinations)
        b = outcomes(reached, two, combinations)
        out[space] = {
            "reader_1": {"/".join(k): NAMES[v] for k, v in a.items()},
            "reader_2": {"/".join(k): NAMES[v] for k, v in b.items()},
            "result": result(set(a.values()), set(b.values())),
        }
    return out


def without(fams: Families, gone: str) -> Families:
    """The families with one declaration left out."""
    return {k: v - {gone} for k, v in fams.items()}


def responsible(
    reached: dict[str, set[str]], one: Families, two: Families, tops: list[str]
) -> list[str]:
    """Declarations whose removal alone changes some outcome of some reader."""
    base = verdict(reached, one, two, tops)["shared"]
    everything = reached["set.mm"] | reached["Mathlib"]
    return [
        d
        for d in sorted(everything & (one[tops[-1]] | two[tops[-1]]))
        if verdict(reached, without(one, d), without(two, d), tops)["shared"] != base
    ]


def self_test() -> None:
    """The settlement logic on invented cases with known answers."""
    fams = {"I1": {"a", "x"}, "I2": {"a", "b", "x"}, "I3": {"a", "b", "c", "x"}}
    tops = ["I1", "I2", "I3"]
    small = {"I1": {"a", "x"}, "I2": {"a", "x"}, "I3": {"a", "x"}}
    reached = {"set.mm": {"c"}, "Mathlib": {"x"}}
    v = verdict(reached, fams, small, tops)
    assert v["shared"]["result"] == v["varying"]["result"] == "reader-dependent"
    assert v["shared"]["reader_1"]["I3/I3"] == "both"
    assert v["varying"]["reader_1"]["I2/I3"] == "Mathlib only"
    assert responsible(reached, fams, small, tops) == ["c", "x"]
    late = {**fams, "I2": fams["I3"]}
    assert (
        verdict(reached, late, small, ["I2", "I3"])["shared"]["result"]
        == "conflicting settled"
    )
    assert verdict(reached, fams, fams, tops)["shared"]["result"] == (
        "unsettled for both"
    )
    rows = records()
    top = {k: families(v) for k, v in rows.items()}
    ids = {r["declaration"]: r["id"] for r in rows["1"]}
    assert all(d in ids for names in OWN_FORMS.values() for d in names)
    assert len(top["2"]["I3"] - top["2 without D"]["I3"]) == 15
    assert len(top["1 with clipping"]["I3"] - top["1"]["I3"]) == 12
    assert top["1 with clipping"]["I3"] == top["2 without D"]["I3"]
    assert top["1"]["I3-same"] == top["2"]["I3-same"]
    print("self-test passed")


# --- main --------------------------------------------------------------------


def main(argv: list[str]) -> None:
    """Write evidence.json and print a summary."""
    if argv == ["--self-test"]:
        self_test()
        return
    mm_dir, deps, out_dir = (Path(a) for a in argv[:3])
    if (out_dir / "evidence.json").exists():
        raise SystemExit("run exists; choose a new run name")
    for name, expected in FIXED.items():
        if tl.sha256(HERE / name) != expected:
            raise SystemExit(f"{name} differs from its recorded hash")
    inputs = {
        "metamath statements.jsonl": tl.sha256(mm_dir / "statements.jsonl"),
        "dependencies.jsonl": tl.sha256(deps),
    }
    earlier = json.loads(
        (MO_010D / "runs" / "pilot-v1" / "evidence.json").read_text(encoding="utf-8")
    )["input_sha256"]
    if any(earlier[k] != v for k, v in inputs.items()):
        raise SystemExit("inputs differ from those of MO-010D")

    rows = tl.setmm_rows(mm_dir)
    with deps.open(encoding="utf-8") as f:
        rec = origins.Records(f)
    follow = {
        "set.mm": lambda n: rows.get(n, {}).get("proof_references", []),
        "Mathlib": rec.follow("library"),
    }
    known = {"set.mm": rows, "Mathlib": rec.rows}
    readings = records()
    fams = {k: families(v) for k, v in readings.items()}
    could = {k: possible(v) for k, v in readings.items()}
    candidates = [
        (r["id"], r["destination"], r["library"], r["declaration"])
        for r in readings["1"]
    ]
    label = {i: d for i, _, _, d in candidates}
    for _, _, library, d in candidates:
        if d not in known[library]:
            raise SystemExit(f"no record: {d}")

    # Every candidate each source declaration reaches, with one shortest path.
    paths: dict[str, dict[str, dict[str, list[str]]]] = {}
    for s, names in SOURCES.items():
        paths[s] = {}
        for library in LIBRARIES:
            for start in names[library]:
                if start not in known[library]:
                    raise SystemExit(f"no record: {start}")
                step = follow[library]
                prev = origins.search(start, step(start), step)
                found = {
                    i: origins.path_to(prev, start, d)
                    for i, _, lib, d in candidates
                    if lib == library and d in prev
                }
                for p in found.values():
                    for v, w in zip(p, p[1:], strict=False):
                        if w not in set(step(v)):
                            raise SystemExit(f"no recorded edge {v} -> {w}")
                paths[s][start] = found

    def reach_of(s: str, d: str, only: str | None = None) -> dict[str, set[str]]:
        """IDs reached for one conclusion, a source's own forms left out."""
        return {
            library: {
                i
                for start in SOURCES[s][library]
                if only is None or library == "set.mm" or start == only
                for i in paths[s][start]
                if i.startswith({"11": "P", "79": "V"}[d])
                and label[i] not in OWN_FORMS.get(s, set())
            }
            for library in LIBRARIES
        }

    cases = [(s, d, None) for s, d in product(SOURCES, DESTINATIONS)]
    cases += [("81", d, x) for d, x in product(DESTINATIONS, SOURCES["81"]["Mathlib"])]
    conclusions: list[dict[str, Any]] = []
    for s, d, only in cases:
        reached = reach_of(s, d, only)
        row: dict[str, Any] = {
            "source": s,
            "destination": d,
            "mathlib_source_alone": only,
            "reached_candidates": {
                k: [f"{i} {label[i]}" for i in sorted(v)] for k, v in reached.items()
            },
            "treatments": {},
        }
        for name, (a, b, top) in TREATMENTS.items():
            entry: dict[str, Any] = {}
            for analysis, tops in (
                ("primary", ["I1", "I2", top]),
                ("secondary", ["I2", top]),
            ):
                one, two = fams[a], fams[b]
                narrow = {t: one[t] & two[t] for t in tops}
                wide = {t: one[t] | two[t] | could[a][t] | could[b][t] for t in tops}
                entry[analysis] = {
                    **verdict(reached, one, two, tops),
                    "responsible": [
                        f"{i} {label[i]}" for i in responsible(reached, one, two, tops)
                    ],
                    "reached_members": {
                        who: {
                            t: [
                                f"{i} {label[i]}"
                                for i in sorted(
                                    (reached["set.mm"] | reached["Mathlib"]) & f[t]
                                )
                            ]
                            for t in tops
                        }
                        for who, f in (("reader_1", one), ("reader_2", two))
                    },
                    "bounds": {
                        n: {
                            "/".join(k): NAMES[v]
                            for k, v in outcomes(reached, f, shared(tops)).items()
                        }
                        for n, f in (("narrow", narrow), ("wide", wide))
                    },
                }
            entry["I4"] = {
                who: NAMES[outcomes(reached, fams[k], [("I4", "I4")])["I4", "I4"]]
                for who, k in (("reader_1", a), ("reader_2", b))
            }
            row["treatments"][name] = entry
        conclusions.append(row)

    checks = check(conclusions)
    evidence = {
        "schema": SCHEMA,
        "semantics": "Reach is a statement about recorded references: Mathlib "
        "type and value references, set.mm proof references. Paths are "
        "shortest, one of possibly several. Interpretations as in BRIEF.md, "
        "treatments as in ADDENDUM.md.",
        "input_sha256": inputs,
        "record_sha256": {
            n: tl.sha256(HERE / n, lf=True)
            for n in [*FIXED, "reconsideration-clipping.csv", "ADDENDUM.md"]
        },
        "code_sha256": {
            "reach.py": tl.sha256(HERE / "reach.py", lf=True),
            "compare.py": tl.sha256(HERE / "compare.py", lf=True),
            "origins.py": tl.sha256(MO_010D / "origins.py", lf=True),
            "two_libraries.py": tl.sha256(MO_010C / "two_libraries.py", lf=True),
        },
        "checks": checks,
        "families": {k: {t: sorted(m) for t, m in v.items()} for k, v in fams.items()},
        "conclusions": conclusions,
        "paths": paths,
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(checks))
    for c in conclusions:
        print(
            f"\n#{c['source']} to #{c['destination']}", c["mathlib_source_alone"] or ""
        )
        print("  reached:", c["reached_candidates"])
        for name, t in c["treatments"].items():
            for analysis in ("primary", "secondary"):
                v = t[analysis]
                print(
                    f"  {name}, {analysis}: {v['shared']['result']} |",
                    list(v["shared"]["reader_1"].values()),
                    list(v["shared"]["reader_2"].values()),
                    "| wide",
                    list(v["bounds"]["wide"].values()),
                    "| responsible",
                    v["responsible"],
                )
            print("    I4", t["I4"])


def check(conclusions: list[dict[str, Any]]) -> dict[str, bool]:
    """The checks fixed in the brief."""
    listed = json.loads(
        (MO_010C / "runs" / "snapshot-v1" / "evidence.json").read_text(encoding="utf-8")
    )["theorems"]
    saved = {str(t["number"]): t for t in listed}
    main_cases = [c for c in conclusions if c["mathlib_source_alone"] is None]
    entries = [t[a] for c in conclusions for t in c["treatments"].values() for a in t]
    entries = [e for e in entries if "shared" in e]

    def settled(e: dict[str, Any], space: str, reader: str) -> bool:
        return len(set(e[space][reader].values())) == 1

    def grows(values: list[str]) -> bool:
        pairs = {v: k for k, v in NAMES.items()}
        seen = [pairs[v] for v in values]
        return all(
            a <= b
            for x, y in zip(seen, seen[1:], strict=False)
            for a, b in zip(x, y, strict=True)
        )

    return {
        "I1_equals_MO_010C": all(
            c["treatments"]["registered"]["primary"]["shared"]["reader_1"]["I1/I1"]
            == NAMES[
                (
                    int(c["destination"]) in saved[c["source"]]["setmm_reaches"],
                    int(c["destination"]) in saved[c["source"]]["mathlib_reaches"],
                )
            ]
            for c in main_cases
        ),
        "shared_settled_iff_varying_settled": all(
            settled(e, "shared", r) == settled(e, "varying", r)
            for e in entries
            for r in ("reader_1", "reader_2")
        ),
        "no_conflict_in_primary": all(
            t["primary"]["shared"]["result"] != "conflicting settled"
            for c in conclusions
            for t in c["treatments"].values()
        ),
        "reach_grows_with_the_family": all(
            grows(list(e["shared"][r].values()))
            for e in entries
            for r in ("reader_1", "reader_2")
        ),
        "settled_for_both_implies_settled_when_narrow": all(
            len(set(t["primary"]["bounds"]["narrow"].values())) == 1
            for c in conclusions
            for t in c["treatments"].values()
            if t["primary"]["shared"]["result"] == "shared settled"
        ),
    }


if __name__ == "__main__":
    main(sys.argv[1:])
