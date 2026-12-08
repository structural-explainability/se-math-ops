"""MO-010A: Mathlib's deprecations as documented renames.

Mathlib marks a renamed or replaced declaration with ``@[deprecated]``,
usually with the date of the change (``since := "YYYY-MM-DD"``) and either
an ``alias old := new`` line or the replacement's name in the attribute.
Each is a result Mathlib documents about itself: the old name and the new
one denote the same, or a replacing, declaration.

This script collects them from source text (source evidence, quoted) and,
given the dependency records extracted from the built library, checks each
deprecated ``alias``: does the elaborated old name refer to the documented
new one?

Inputs: the source scanner's ``declarations.jsonl`` and ``modules.jsonl``
(which already resolve namespaces), the raw source files, and optionally
``dependencies.jsonl`` from ``lean/Invoke-MathlibDependencies.ps1``.

Credit: Mathlib source records no author for a deprecation. Each row
carries its module's header authors, labelled as such.

Usage (from the repository root, stdlib only):

    uv run python exploratory/investigations/mo-010a-mathlib-deprecations/deprecations.py \
        corpus/derived/mathlib/2026-12-07-6ab08a03 \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        exploratory/investigations/mo-010a-mathlib-deprecations/runs/snapshot-v1 \
        [path/to/dependencies.jsonl]
"""

from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys

SCHEMA = "se-math-ops/mo-010a-deprecations/0.1.0"
ATTR = re.compile(r"@\[[^\]]*\bdeprecated\b[^\]]*\]", re.DOTALL)
SINCE = re.compile(r'since\s*:=\s*"([^"]*)"')
DEPRECATED_ARGS = re.compile(
    r'\bdeprecated\b\s*(?P<target>[^\s("\],+][^\s("\],]*)?\s*(?P<message>"[^"]*")?'
)
ALIAS = re.compile(r"\balias\s+(?P<old>[^\s:]+)\s*:=\s*(?P<new>[^\s]+)")
LOOKBACK = 12


def sha256(path: Path) -> str:
    """SHA-256 of a file's bytes."""
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect(derived: Path, raw: Path) -> list[dict]:
    """Deprecated declarations with date, target and message from source."""
    authors = {}
    with (derived / "modules.jsonl").open(encoding="utf-8") as f:
        for line in f:
            m = json.loads(line)
            authors[m["module"]] = m.get("authors", [])
    rows = []
    cache: dict[str, list[str]] = {}
    with (derived / "declarations.jsonl").open(encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            if "deprecated" not in d["attributes"]:
                continue
            mod = d["module"]
            if mod not in cache:
                path = raw / (mod.replace(".", "/") + ".lean")
                cache = {mod: path.read_text(encoding="utf-8").splitlines()}
            lines = cache[mod]
            i = d["line"] - 1
            before = "\n".join(lines[max(0, i - LOOKBACK) : i + 1])
            attrs = ATTR.findall(before)
            attr = " ".join(attrs[-1].split()) if attrs else ""
            since = SINCE.search(attr)
            args = DEPRECATED_ARGS.search(attr)
            target = args.group("target") if args else None
            message = args.group("message") if args else None
            alias_new = None
            if d["kind"] == "alias":
                a = ALIAS.search(" ".join(lines[i : i + 2]))
                alias_new = a.group("new") if a else None
            rows.append(
                {
                    "module": mod,
                    "line": d["line"],
                    "kind": d["kind"],
                    "name": d["name"],
                    "attribute": attr,
                    "since": since.group(1) if since else None,
                    "replacement": alias_new or target,
                    "replacement_from": "alias"
                    if alias_new
                    else "attribute"
                    if target
                    else None,
                    "message": message.strip('"') if message else None,
                    "module_authors": authors.get(mod, []),
                }
            )
    return rows


def check_aliases(rows: list[dict], dependencies: Path) -> dict:
    """Does each deprecated alias's elaborated value refer to its target?"""
    selected = [
        r for r in rows if r["kind"] == "alias" and r["name"] and r["replacement"]
    ]
    wanted = {r["name"]: r for r in selected}
    # WHY: Lean names a private declaration `_private.<module>.0.<name>`.
    wanted.update({f"_private.{r['module']}.0.{r['name']}": r for r in selected})
    found = 0
    with dependencies.open(encoding="utf-8") as f:
        for line in f:
            # WHY: cheap prefilter; most of the ~600k rows are not wanted.
            start = line.find('"name":"') + 8
            name = line[start : line.find('"', start)]
            if name not in wanted:
                continue
            d = json.loads(line)
            r = wanted[name]
            # WHY: `_root_.X` names X from the root namespace, as Lean does.
            target = r["replacement"].removeprefix("_root_.")
            hits = [
                x for x in d["value_refs"] if x == target or x.endswith("." + target)
            ]
            r["elaborated_name"] = name
            r["elaborated_kind"] = d["kind"]
            r["value_refs"] = d["value_refs"]
            r["refers_to_replacement"] = bool(hits)
            r["replacement_resolved"] = hits
            found += 1
    checked = [r for r in selected if "refers_to_replacement" in r]
    return {
        "aliases_with_replacement": len(selected),
        "found_in_dependencies": found,
        "found_as_private": sum(
            1 for r in checked if r["elaborated_name"].startswith("_private.")
        ),
        "refers_to_replacement": sum(1 for r in checked if r["refers_to_replacement"]),
    }


def main(argv: list[str]) -> None:
    """Write evidence.json and deprecations.jsonl; print the summary."""
    derived, raw, out_dir = Path(argv[0]), Path(argv[1]), Path(argv[2])
    dependencies = Path(argv[3]) if len(argv) > 3 else None
    rows = collect(derived, raw)
    summary: dict = {
        "deprecated_declarations": len(rows),
        "by_kind": dict(Counter(r["kind"] for r in rows).most_common()),
        "with_since_date": sum(1 for r in rows if r["since"]),
        "by_year": dict(
            sorted(Counter((r["since"] or "none")[:4] for r in rows).items())
        ),
        "replacement_named": dict(
            Counter(r["replacement_from"] or "none" for r in rows).most_common()
        ),
        "with_message": sum(1 for r in rows if r["message"]),
        "aliases_without_resolved_name": sum(
            1 for r in rows if r["kind"] == "alias" and not r["name"]
        ),
    }
    inputs = {n: sha256(derived / n) for n in ("declarations.jsonl", "modules.jsonl")}
    if dependencies:
        summary["alias_check"] = check_aliases(rows, dependencies)
        inputs["dependencies.jsonl"] = sha256(dependencies)
    out_dir.mkdir(parents=True, exist_ok=True)
    with (out_dir / "deprecations.jsonl").open(
        "w", encoding="utf-8", newline="\n"
    ) as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False, separators=(",", ":")) + "\n")
    evidence = {
        "schema": SCHEMA,
        "semantics": "Source text of @[deprecated] attributes and alias lines; "
        "namespaces resolved by the source scanner. Alias check reads "
        "references of the elaborated declarations.",
        "input_sha256": inputs,
        # WHY: LF line endings, as Git stores the file, so the value is the
        # same on every checkout.
        "code_sha256": {
            "deprecations.py": hashlib.sha256(
                Path(__file__).read_bytes().replace(b"\r\n", b"\n")
            ).hexdigest()
        },
        "summary": summary,
        "rows_file": "deprecations.jsonl",
        "rows_sha256": sha256(out_dir / "deprecations.jsonl"),
    }
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
