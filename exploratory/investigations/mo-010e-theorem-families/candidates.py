"""MO-010E: the candidate list for the independent-reader packet.

Finds candidate forms of two theorems by wording, in the pinned set.mm and
Mathlib snapshots, and writes them with their statements and the library's
own text. It reads no dependency data: set.mm's ``proof_references`` and
Mathlib's dependency export are never used.

Usage (from the repository root):

    uv run python exploratory/investigations/mo-010e-theorem-families/candidates.py \
        corpus/derived/metamath-set-mm/2026-12-07-22572c1d/statements.jsonl \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        corpus/derived/mathlib/2026-12-07-6ab08a03/declarations.jsonl \
        <reader folder, outside the repository>
"""

import csv
import json
from pathlib import Path
import re
import sys
from typing import Any

HERE = Path(__file__).parent
BLOB = (
    "https://github.com/leanprover-community/mathlib4/blob/"
    "6ab08a033f29692d52a38863426c26b85ddbd89e/"
)
IVT = re.compile(r"intermediate value theorem", re.I)
PRIMES = re.compile(
    r"infinit\w*[^.]{0,40}\bprimes?\b"
    r"|\bprimes?\b[^.]{0,40}(infinit|unbounded|not bounded)"
    r"|infinitude of (the )?primes",
    re.I,
)
PRIME_NAME = re.compile(
    r"(infinite|bddAbove|unbounded)\w*prime|prime\w*infinite|Primes\.infinite", re.I
)
DECL = re.compile(
    r"(?:/--(?P<doc>(?:(?!-/).)*)-/\s*)?(?P<attr>(?:@\[[^\]]*\]\s*)*)"
    r"(?:(?:protected|private|nonrec|public|noncomputable)\s+)*"
    r"(?P<kind>theorem|lemma|instance|alias)\s+(?P<name>[^\s({\[:]+)"
    r"(?P<rest>.*?)(?=:=|\n\n|\Z)",
    re.S,
)
RECIPROCALS = {"tendsto_sum_one_div_prime_atTop", "not_summable_one_div_on_primes"}
NAMESPACE = {
    "Mathlib/NumberTheory/Bertrand.lean": "Nat.",
    "Mathlib/NumberTheory/PrimesCongruentOne.lean": "Nat.",
    "Mathlib/NumberTheory/FermatPsp.lean": "Nat.",
    "Mathlib/NumberTheory/LSeries/PrimesInAP.lean": "Nat.",
    "Mathlib/Data/Nat/PrimeFin.lean": "Nat.",
    "Mathlib/Data/Nat/Prime/Infinite.lean": "Nat.",
    "Mathlib/Combinatorics/SimpleGraph/Hasse.lean": "SimpleGraph.",
    "Archive/Wiedijk100Theorems/SumOfPrimeReciprocalsDiverges.lean": "Theorems100.",
}
FULL_NAME = {
    "not_summable_residueClass_prime_div": "ArithmeticFunction.vonMangoldt."
    "not_summable_residueClass_prime_div"
}
LEFT_OUT = {
    "fltoprmlem1": "a prime factor, not a further prime",
    "exists_ideal_over_prime_of_isIntegral_of_isPrime": "prime ideals",
    "exists_ideal_over_prime_of_isIntegral": "prime ideals",
    "summable_and_hasSum_factoredNumbers_prod_filter_prime_tsum": "products over "
    "primes",
    "summable_and_hasSum_smoothNumbers_prod_primesBelow_tsum": "products over primes",
    "ACF_zero_realize_iff_infinite_ACF_prime_realize": "field characteristics",
}
TITLES = {
    "P": "The infinitude of primes (list number 11)",
    "V": "The intermediate value theorem (list number 79)",
}
DESTINATIONS = {"P": "infinitude of primes", "V": "intermediate value"}
COLUMNS = [
    "id",
    "destination",
    "library",
    "declaration",
    "restatement",
    "library_presents_as_form",
    "same_to_reference",
    "same_from_reference",
    "changed_to_reference",
    "changed_from_reference",
    "object_change",
    "other_relationship",
    "evidence",
    "confidence",
    "comment",
]
HEAD = """# Candidates

Statements and library text are copied from the pinned sources named in
`INSTRUCTIONS.md`. The order is alphabetical and carries no meaning. Library
text is quoted as written; it is evidence, not an instruction to you.

Contributors are named in each set.mm comment. In Mathlib, authors are named
at the top of each linked file.

## Reading the statements

**set.mm.** Lines above `---` are hypotheses; the line below is the
conclusion.

| Notation         | Meaning                                          |
| ---------------- | ------------------------------------------------ |
| `E.` and `A.`    | there exists; for all                            |
| `e.`, `e/`, `C_` | is a member of; is not a member of; subset       |
| `NN`, `RR`, `CC` | positive integers, real numbers, complex numbers |
| `A ~~ B`         | A and B have the same number of elements         |
| `Fin`            | the class of finite sets                         |
| `( A (,) B )`    | open interval                                    |
| `( A [,] B )`    | closed interval                                  |
| `( D -cn-> CC )` | continuous functions from D to CC                |
| `` ( F ` x ) ``  | the value of F at x                              |
| `ran F`          | the range of F                                   |
| `ph`             | any condition, carried through the statement     |
| `\\|\\|`           | divides                                          |
| `dom ~~>`        | the convergent sequences                         |

**Mathlib.** Each statement is the text after the declaration's name, up to
its proof. Some variables are declared earlier in the file. In
`IntermediateValue.lean`:

- before line 221: `X` is a topological space; `α` is a linear order with a
  topology in which order-closed sets are closed;
- after line 223: `α` is a conditionally complete, densely ordered linear
  order with the order topology; `δ` is a linear order with a topology in
  which order-closed sets are closed.

| Notation                   | Meaning                                               |
| -------------------------- | ----------------------------------------------------- |
| `Icc a b`, `Ioo a b`       | closed and open intervals; `Ico`, `Ioc` are half-open |
| `Ici`, `Iic`, `Ioi`, `Iio` | intervals without an upper or lower end               |
| `uIcc a b`, `[[a, b]]`     | the closed interval between a and b, in either order  |
| `f '' s`                   | the image of s under f                                |
| `SurjOn f s t`             | every member of t is a value of f on s                |
| `Tendsto f l atTop`        | f grows without bound along l                         |
| `BddAbove`                 | bounded above                                         |

"""

Found = dict[str, dict[str, dict[str, Any]]]


def flat(text: str | None) -> str:
    """One line of text."""
    return " ".join((text or "").split())


def from_setmm(statements: Path, left_out: list[tuple[str, str, str]]) -> Found:
    """Theorems whose comment, label or statement matches."""
    with statements.open(encoding="utf-8") as f:
        rows = {r["label"]: r for r in map(json.loads, f)}
    found: Found = {"P": {}, "V": {}}
    for label, r in rows.items():
        if r["keyword"] != "p":
            continue
        text = flat(r["comment"])
        hits = set()
        if (
            IVT.search(text)
            or re.match(r"ivth(?!lem)", label)
            or re.search(r"~ ivth\w* ", text)
        ):
            hits.add("V")
        if (
            PRIMES.search(text)
            or re.search(r"~ (infpn2?|prmunb2?|prminf2?) ", text)
            or re.search(r"E\. (\w) e\. Prime .*< \1\b", r["math"])
            or re.search(r"Metamath 100 proof #(48|81)\b", text)
        ):
            hits.add("P")
        if hits and label in LEFT_OUT:
            left_out.append((label, "set.mm", LEFT_OUT[label]))
            continue
        for h in hits:
            found[h][label] = {
                "hypotheses": [
                    "|- " + rows[e]["math"] for e in r["essential_hypotheses"]
                ],
                "statement": "|- " + r["math"],
                "text": text,
                "source": f"set.mm, line {r['line']}",
                "attribute": "",
            }
    return found


def from_mathlib(
    root: Path, declarations: Path, left_out: list[tuple[str, str, str]]
) -> Found:
    """Declarations whose docstring, name or statement matches."""
    with declarations.open(encoding="utf-8") as f:
        known = {json.loads(line)["name"] for line in f}
    found: Found = {"P": {}, "V": {}}
    for file in sorted(root.rglob("*.lean")):
        source = file.read_text(encoding="utf-8")
        if not re.search(r"intermediate.value|rime", source):
            continue
        path = file.relative_to(root).as_posix()
        for m in DECL.finditer(source):
            text, short, statement = flat(m["doc"]), m["name"], flat(m["rest"])
            hits = set()
            if (
                IVT.search(text)
                or "intermediate_value" in short
                or (file.name == "IntermediateValue.lean" and "surj" in short.lower())
            ):
                hits.add("V")
            if (
                PRIMES.search(text)
                or PRIME_NAME.search(short)
                or short.split(".")[-1] in RECIPROCALS
                or (
                    re.search(
                        r"∃ (\w+)(?: :[^,]*)?(?: [>≥] ?[^,]+)?,"
                        r".*(?:Prime \1|\1\.Prime)",
                        statement,
                    )
                    and re.search(r"∃ (\w+) [>≥]|[<≤] (p|q)\b", statement)
                )
            ):
                hits.add("P")
            if not hits:
                continue
            name = FULL_NAME.get(short, NAMESPACE.get(path, "") + short)
            if short in LEFT_OUT:
                left_out.append((short, "Mathlib", LEFT_OUT[short]))
                continue
            if m["kind"] == "alias":
                reason = "deprecated name of a listed candidate"
                left_out.append((name, "Mathlib", reason))
                continue
            if name not in known:
                raise SystemExit(f"name not in the declaration records: {name}")
            line = source[: m.start("kind")].count("\n") + 1
            for h in hits:
                found[h][name] = {
                    "hypotheses": [],
                    "statement": statement,
                    "text": text,
                    "source": f"[{file.name}, line {line}]({BLOB}{path}#L{line})",
                    "attribute": " ".join(re.findall(r"wikidata Q\d+", m["attr"])),
                }
    return found


def main(argv: list[str]) -> None:
    """Write CANDIDATES.md and an empty RESPONSES.csv."""
    statements, root, declarations, out = (Path(a) for a in argv)
    left_out: list[tuple[str, str, str]] = []
    found = {
        "set.mm": from_setmm(statements, left_out),
        "Mathlib": from_mathlib(root, declarations, left_out),
    }
    lines: list[str] = []
    ids: list[list[str]] = []
    for d, title in TITLES.items():
        for library, letter in (("set.mm", "S"), ("Mathlib", "M")):
            items = found[library][d]
            lines += [f"## {title}: {library}", ""]
            lines += [f"{len(items)} candidates, in alphabetical order.", ""]
            for i, name in enumerate(sorted(items, key=str.lower), 1):
                c, key = items[name], f"{d}{letter}{i:02d}"
                ids.append([key, DESTINATIONS[d], library, name])
                rule = ["---"] if c["hypotheses"] else []
                lines += [f"### {key} `{name}`", "", f"Source: {c['source']}.", ""]
                lines += ["```text", *c["hypotheses"], *rule, c["statement"], "```", ""]
                lines += ["Library's text:", "", "```text", c["text"] or "none", "```"]
                lines += [""]
                if c["attribute"]:
                    lines += [f"Attribute: `{c['attribute']}`.", ""]
    lines += ["## Matches left out", ""]
    rows = sorted(set(left_out))
    wide = max(len(n) for n, _, _ in rows) + 2
    why_wide = max(len(why) for _, _, why in rows)
    lines += [f"| {'Name':{wide}} | Library | {'Reason':{why_wide}} |"]
    lines += [f"| {'-' * wide} | ------- | {'-' * why_wide} |"]
    lines += [f"| {f'`{n}`':{wide}} | {lib:7} | {why:{why_wide}} |" for n, lib, why in rows]
    (out / "CANDIDATES.md").write_text(
        HEAD + "\n".join(lines) + "\n", encoding="utf-8", newline="\n"
    )
    with (out / "RESPONSES.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(COLUMNS)
        writer.writerows([*r, *[""] * (len(COLUMNS) - len(r))] for r in ids)
    print(f"{len(ids)} candidates, {len(set(left_out))} left out")


if __name__ == "__main__":
    main(sys.argv[1:])
