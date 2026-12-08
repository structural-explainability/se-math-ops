"""MO-010A: replacements named in the `deprecated` attribute.

``@[deprecated new (since := "...")]`` on a declaration names the
declaration that replaces it. Unlike an alias, the old declaration is a
separate statement with its own proof, so the dependency records can say
more than that a name points somewhere:

- resolution: the replacement name, tried in the declaration's namespaces
  (innermost first), then the root, then namespaces named by `open`
  commands above it in the file. This approximates Lean's resolution: it
  ignores where sections end, and the first candidate present is taken;
- value: whether the old declaration's value refers to the replacement;
- type: whether the two types refer to exactly the same constants;
- chain: whether the replacement is itself deprecated.

The attribute may carry ``+typeChanged``. Lean's deprecation linter compares
the two types up to reducible definitional equality when the attribute is
elaborated. It warns when they differ and the marker is absent, and when the
marker is present but not needed (``Lean/Linter/Deprecated.lean``). The
marker is therefore source evidence about the statement, and the type
comparison here can be read against it. Identical types give identical type
references; reducibly equal types may not.

Inputs: ``runs/snapshot-v1/deprecations.jsonl`` from ``deprecations.py`` and
``dependencies.jsonl`` from ``lean/Invoke-MathlibDependencies.ps1``, and
the raw source files (for `open` commands).

Usage (from the repository root, stdlib only):

    uv run python exploratory/investigations/mo-010a-mathlib-deprecations/replacements.py \
        exploratory/investigations/mo-010a-mathlib-deprecations/runs/snapshot-v1/deprecations.jsonl \
        path/to/dependencies.jsonl \
        corpus/raw/mathlib/2026-12-07-6ab08a03 \
        exploratory/investigations/mo-010a-mathlib-deprecations/runs/replacements-v1
"""

from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sys
from typing import Any

SCHEMA = "se-math-ops/mo-010a-replacements/0.1.0"
OPEN = re.compile(r"^\s*open\s+(.*)$")


def sha256(path: Path, lf: bool = False) -> str:
    """SHA-256 of a file; with ``lf``, of its bytes with LF line endings."""
    data = path.read_bytes()
    return hashlib.sha256(data.replace(b"\r\n", b"\n") if lf else data).hexdigest()


def opened(lines: list[str], line: int) -> list[str]:
    """Namespaces named by `open` commands above a line (sections ignored)."""
    out: list[str] = []
    for text in lines[: line - 1]:
        m = OPEN.match(text)
        if not m:
            continue
        for word in m.group(1).split():
            if word in {"in", "hiding", "renaming"} or word.startswith(("(", "--")):
                break
            if word != "scoped":
                out.append(word)
    return list(dict.fromkeys(reversed(out)))


def candidates(old: str, module: str, target: str, opens: list[str]) -> list[str]:
    """Names the target may denote: namespaces, then root, then `open`s."""
    if target.startswith("_root_."):
        scopes = [""]
        target = target.removeprefix("_root_.")
    else:
        parts = old.split(".")[:-1]
        scopes = [".".join(parts[:i]) for i in range(len(parts), -1, -1)]
        scopes += [s for s in opens if s not in scopes]
    out = []
    for scope in scopes:
        name = f"{scope}.{target}" if scope else target
        # WHY: Lean refuses to deprecate a declaration in favor of itself.
        if name == old:
            continue
        # WHY: Lean names a private declaration `_private.<module>.0.<name>`.
        out += [name, f"_private.{module}.0.{name}"]
    return out


def main(argv: list[str]) -> None:
    """Write evidence.json and replacements.jsonl; print the summary."""
    deprecations, dependencies, raw, out_dir = (Path(a) for a in argv[:4])
    with deprecations.open(encoding="utf-8") as f:
        all_rows = [json.loads(line) for line in f]
    deprecated_names = {r["name"] for r in all_rows if r["name"]}
    rows = [r for r in all_rows if r["replacement_from"] == "attribute" and r["name"]]
    wanted = {r["name"] for r in rows}
    wanted |= {f"_private.{r['module']}.0.{r['name']}" for r in rows}

    # Pass 1: every declaration's module and kind; full rows for the old names.
    # Also every referenced constant: declarations outside the extracted
    # roots (Lean core, Batteries) appear only as references.
    index: dict[str, tuple[str, str]] = {}
    referenced: set[str] = set()
    old_rows: dict[str, dict] = {}
    with dependencies.open(encoding="utf-8") as f:
        for line in f:
            d = json.loads(line)
            index[d["name"]] = (d["module"], d["kind"])
            referenced.update(d["type_refs"], d["value_refs"])
            if d["name"] in wanted:
                old_rows[d["name"]] = d

    sources: dict[str, list[str]] = {}
    results: list[dict[str, Any]] = []
    for r in rows:
        if r["module"] not in sources:
            path = raw / (r["module"].replace(".", "/") + ".lean")
            sources[r["module"]] = path.read_text(encoding="utf-8").splitlines()
        opens = opened(sources[r["module"]], r["line"])
        old = old_rows.get(r["name"]) or old_rows.get(
            f"_private.{r['module']}.0.{r['name']}"
        )
        names = candidates(r["name"], r["module"], r["replacement"], opens)
        # WHY: scope order decides, whether or not a candidate has a record.
        present = [c for c in names if c in index or c in referenced]
        results.append(
            {
                "module": r["module"],
                "line": r["line"],
                "kind": r["kind"],
                "name": r["name"],
                "attribute": r["attribute"],
                "since": r["since"],
                "replacement": r["replacement"],
                "type_changed_marker": "+typeChanged" in r["attribute"],
                "old_found": old is not None,
                "old_elaborated_name": old["name"] if old else None,
                "resolved": present[0] if present else None,
                "resolved_outside_roots": bool(present) and present[0] not in index,
                "resolution_candidates_present": len(present),
                "_old": old,
            }
        )

    # Pass 2: the references of each resolved replacement.
    targets = {x["resolved"] for x in results if x["resolved"]}
    new_rows: dict[str, dict] = {}
    with dependencies.open(encoding="utf-8") as f:
        for line in f:
            start = line.find('"name":"') + 8
            if line[start : line.find('"', start)] in targets:
                d = json.loads(line)
                new_rows[d["name"]] = d

    for x in results:
        old, new = x.pop("_old"), new_rows.get(x["resolved"] or "")
        x["replacement_module"] = new["module"] if new else None
        x["replacement_kind"] = new["kind"] if new else None
        x["same_module"] = bool(new) and new["module"] == x["module"]
        resolved = x["resolved"] or ""
        x["replacement_deprecated"] = (
            resolved.removeprefix(f"_private.{x['replacement_module']}.0.")
            in deprecated_names
        )
        x["value_refers_to_replacement"] = (
            old is not None and bool(resolved) and resolved in old["value_refs"]
        )
        # WHY: types are compared only where both declarations have records.
        x["type_refs_identical"] = (
            sorted(old["type_refs"]) == sorted(new["type_refs"])
            if old is not None and new is not None
            else None
        )

    checked = [x for x in results if x["old_found"] and x["resolved"]]

    def crosstab(marker: bool) -> dict:
        sel = [x for x in checked if x["type_changed_marker"] == marker]
        typed = [x for x in sel if x["type_refs_identical"] is not None]
        return {
            "pairs": len(sel),
            "value_refers_to_replacement": sum(
                1 for x in sel if x["value_refers_to_replacement"]
            ),
            "types_compared": len(typed),
            "type_refs_identical": sum(1 for x in typed if x["type_refs_identical"]),
        }

    summary = {
        "attribute_replacements": len(results),
        "old_found_in_dependencies": sum(1 for x in results if x["old_found"]),
        "replacement_resolved": sum(1 for x in results if x["resolved"]),
        "resolved_outside_roots": sum(
            1 for x in results if x["resolved_outside_roots"]
        ),
        "resolved_with_several_candidates": sum(
            1 for x in results if x["resolution_candidates_present"] > 1
        ),
        "checked_pairs": len(checked),
        "without_type_changed_marker": crosstab(False),
        "with_type_changed_marker": crosstab(True),
        "same_module": sum(1 for x in checked if x["same_module"]),
        "replacement_itself_deprecated": sum(
            1 for x in checked if x["replacement_deprecated"]
        ),
        "replacement_kinds": dict(
            Counter(x["replacement_kind"] for x in checked).most_common()
        ),
    }
    out_dir.mkdir(parents=True, exist_ok=True)
    rows_path = out_dir / "replacements.jsonl"
    with rows_path.open("w", encoding="utf-8", newline="\n") as f:
        for x in results:
            f.write(json.dumps(x, ensure_ascii=False, separators=(",", ":")) + "\n")
    evidence = {
        "schema": SCHEMA,
        "semantics": "Replacements named in @[deprecated] attributes, resolved "
        "through namespaces, root, then `open` commands of the pinned source "
        "(verified by `corpus verify mathlib`); references of the elaborated "
        "declarations. Type comparison is by referenced constants, not by type.",
        "input_sha256": {
            "deprecations.jsonl": sha256(deprecations),
            "dependencies.jsonl": sha256(dependencies),
        },
        "code_sha256": {"replacements.py": sha256(Path(__file__), lf=True)},
        "summary": summary,
        "rows_file": rows_path.name,
        "rows_sha256": sha256(rows_path),
    }
    (out_dir / "evidence.json").write_text(
        json.dumps(evidence, indent=1, ensure_ascii=False) + "\n",
        encoding="utf-8",
        newline="\n",
    )
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
