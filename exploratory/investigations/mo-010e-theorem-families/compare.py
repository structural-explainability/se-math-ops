"""MO-010E: validate and compare the two assessments.

Reads the stored records only. It computes no dependency reach and reads no
dependency data.

Usage (from this folder):

    uv run python compare.py
"""

from collections import Counter
import csv
from pathlib import Path

HERE = Path(__file__).parent
ANSWERS = {"yes", "no", "unsure"}
CHANGED = {*ANSWERS, "not needed"}
RELATIONSHIPS = {
    "alternative",
    "part",
    "generalization",
    "specialization",
    "stronger",
    "weaker",
    "step",
    "different",
}
LINKS = [
    "same_to_reference",
    "same_from_reference",
    "changed_to_reference",
    "changed_from_reference",
]
TEXT = ["restatement", "library_presents_as_form"]
Row = dict[str, str]


def read(name: str) -> list[Row]:
    """Rows of one CSV file."""
    with (HERE / name).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def problems(rows: list[Row], original: list[Row]) -> list[str]:
    """Departures from the schema in INSTRUCTIONS.md."""
    found = []
    fixed = ["id", "destination", "library", "declaration"]
    if [[r[c] for c in fixed] for r in rows] != [
        [r[c] for c in fixed] for r in original
    ]:
        found.append("IDs, names or order differ from the packet")
    for r in rows:
        if None in r or None in r.values():
            found.append(f"{r['id']}: wrong number of columns")
            continue
        if r["comment"] == "reference":
            if any(
                r[c] for c in [*TEXT, *LINKS, "object_change", "other_relationship"]
            ):
                found.append(f"{r['id']}: reference row is not blank")
            continue
        for c in [*TEXT, *LINKS[:2]]:
            if r[c] not in ANSWERS:
                found.append(f"{r['id']}: {c} is {r[c]!r}")
        for c in LINKS[2:]:
            if r[c] not in CHANGED:
                found.append(f"{r['id']}: {c} is {r[c]!r}")
            same = r[c.replace("changed", "same")]
            if (r[c] == "not needed") != (same == "yes"):
                found.append(
                    f"{r['id']}: {c} is {r[c]!r} where same object is {same!r}"
                )
        if not set(r["other_relationship"].split(";")) <= RELATIONSHIPS:
            found.append(f"{r['id']}: relationship {r['other_relationship']!r}")
        plain = r["other_relationship"] == "different"
        if not plain and not (r["evidence"] and r["confidence"]):
            found.append(f"{r['id']}: evidence or confidence missing")
        if "yes" in (r[LINKS[2]], r[LINKS[3]]) and r["object_change"] in ("", "none"):
            found.append(f"{r['id']}: no change of object described")
    return found


def link(r: Row, way: str) -> str:
    """The answer for one direction by either kind of link."""
    pair = {r[f"same_{way}_reference"], r[f"changed_{way}_reference"]}
    return "yes" if "yes" in pair else "unsure" if "unsure" in pair else "no"


def level(r: Row) -> str:
    """The first family that holds the declaration, as answered."""
    if r["comment"] == "reference":
        return "I1"
    if "yes" in (r["restatement"], r["library_presents_as_form"]):
        return "I2"
    to, back = link(r, "to"), link(r, "from")
    if to == back == "yes":
        same = r["same_to_reference"] == r["same_from_reference"] == "yes"
        return "I3-same" if same else "I3"
    if to == "yes" or "generalization" in r["other_relationship"]:
        return "I4"
    return "none"


def without_down(r: Row) -> Row:
    """The row with changed-object answers resting on rule D set aside."""
    if r["object_change"] != "D":
        return r
    return {**r, "changed_from_reference": "no"}


def family(rows: list[Row], top: str) -> set[str]:
    """IDs of the members of I2 or I3."""
    held = {"I2": {"I1", "I2"}, "I3": {"I1", "I2", "I3-same", "I3"}}[top]
    return {r["id"] for r in rows if level(r) in held}


def main() -> None:
    """Print validation, agreement and disagreements."""
    second = read("reader-2/RESPONSES.csv")
    first = read("classification-claude.csv")
    for r, s in zip(first, read("classification-claude-supplement.csv"), strict=True):
        r.update({c: s[c] for c in [*LINKS, "object_change"]})
        r["other_relationship"] = r["other_relationship"].replace("; ", ";")
    found = problems(second, first)
    print(
        f"{len(second)} rows, {len(found)} departures from the schema", *found, sep="\n"
    )
    pairs = [
        (a, b)
        for a, b in zip(first, second, strict=True)
        if a["comment"] != "reference"
    ]
    groups = sorted({(a["destination"], a["library"]) for a, _ in pairs})
    print(f"\n{len(pairs)} compared, references left out")
    for group in groups:
        chosen = [p for p in pairs if (p[0]["destination"], p[0]["library"]) == group]
        print("\n==", *group, len(chosen))
        for c in [*TEXT, *LINKS]:
            same = sum(a[c] == b[c] for a, b in chosen)
            table = Counter((a[c], b[c]) for a, b in chosen if a[c] != b[c])
            print(f"{c}: {same}/{len(chosen)}", dict(table))
        for way in ("to", "from"):
            same = sum(link(a, way) == link(b, way) for a, b in chosen)
            table = Counter((link(a, way), link(b, way)) for a, b in chosen)
            print(f"either kind, {way}: {same}/{len(chosen)}", dict(table))
        sets = [
            [set(r["other_relationship"].split(";")) for r in pair] for pair in chosen
        ]
        exact = sum(a == b for a, b in sets)
        shared = sum(bool(a & b) for a, b in sets)
        print(f"relationship: exact {exact}, overlapping {shared} of {len(chosen)}")
    print("\nFamilies, as answered")
    for group in groups:
        for who, rows in (("Reader 1", first), ("Reader 2", second)):
            count = Counter(
                level(r) for r in rows if (r["destination"], r["library"]) == group
            )
            print(
                *group,
                who,
                {k: count[k] for k in ("I1", "I2", "I3-same", "I3", "I4", "none")},
            )
    reduced = [without_down(r) for r in second]
    unsure = {
        r["id"]
        for r in second
        if "unsure" in (link(r, "to"), link(r, "from"))
        and "no" not in (link(r, "to"), link(r, "from"))
    }
    print("\nMembers held by one reader only")
    for top in ("I2", "I3"):
        for name, rows in (("as answered", second), ("rule D set aside", reduced)):
            one, two = family(first, top), family(rows, top)
            print(
                top,
                name,
                "| Reader 1:",
                *sorted(one - two),
                "| Reader 2:",
                *sorted(two - one),
            )
    extra = unsure - family(first, "I3") - family(second, "I3")
    print("Added by unsure answers to the wide I3:", len(extra), *sorted(extra))
    print("\nRows that differ (Reader 1 > Reader 2)")
    for a, b in pairs:
        parts = [f"{c}: {a[c]} > {b[c]}" for c in [*TEXT, *LINKS] if a[c] != b[c]]
        if parts or level(a) != level(b):
            move = f"[{level(a)} > {level(b)}]" if level(a) != level(b) else ""
            print(a["id"], a["declaration"], move, "; ".join(parts))


if __name__ == "__main__":
    main()
