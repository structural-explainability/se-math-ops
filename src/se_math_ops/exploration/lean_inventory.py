"""Inventory of a Lean library snapshot (Mathlib), computed from source text.

The inventory records what the source states and how its modules import
each other. Directory names are the library's own organization; they are
used for grouping and are not treated as a classification of mathematics.
Author names are recorded exactly as written in file headers.
"""

from collections import Counter, defaultdict
from dataclasses import asdict
import json
from pathlib import Path

from se_math_ops.exploration import lean_graph
from se_math_ops.normalization.lean import LeanFile, scan
from se_math_ops.provenance.lean import (
    BibEntry,
    Header,
    TheoremEntry,
    citations,
    parse_bibliography,
    parse_header,
    parse_theorem_list,
)
from se_math_ops.verification.lean import LeanValidationReport, validate

SCHEMA = "se-math-ops/lean-inventory/0.1.0"
THEOREM_KINDS = frozenset({"theorem", "lemma"})
DEFINITION_KINDS = frozenset(
    {
        "def",
        "abbrev",
        "structure",
        "class",
        "class inductive",
        "inductive",
        "coinductive",
        "opaque",
        "irreducible_def",
    }
)
# WHY: Directories that hold tooling (tactics, metaprogramming, linters)
# rather than mathematics. Used only for an optional display filter.
TOOLING_AREAS = frozenset({"Tactic", "Lean", "Util", "Deprecated", "Testing"})
TOP_AUTHORS = 80
TOP_FOUNDATIONAL = 400
TOP_CITED = 60


LIBRARY_ROOTS = ("Mathlib", "Archive", "Counterexamples")


def area_of(module: str) -> str:
    """Return the grouping used for areas.

    For Mathlib this is the first directory (``Algebra``); companion
    libraries in the same snapshot (``Archive``, ``Counterexamples``) are
    each one area.
    """
    parts = module.split(".")
    if parts[0] != "Mathlib":
        return parts[0]
    return parts[1] if len(parts) > 1 else "(root)"


def scan_library(raw_dir: Path, paths: list[str]) -> dict[str, LeanFile]:
    """Scan every listed Lean source file under ``raw_dir``."""
    files: dict[str, LeanFile] = {}
    for path in paths:
        text = (raw_dir / path).read_text(encoding="utf-8")
        scanned = scan(path, text)
        files[scanned.module] = scanned
    return files


def _read_optional(raw_dir: Path, path: str) -> str:
    target = raw_dir / path
    return target.read_text(encoding="utf-8") if target.is_file() else ""


def _kind_counts(file: LeanFile) -> Counter[str]:
    return Counter(d.kind for d in file.declarations)


def _tally(kinds: Counter[str]) -> dict[str, int]:
    return {
        "declarations": sum(kinds.values()),
        "theorems": sum(kinds[k] for k in THEOREM_KINDS),
        "definitions": sum(kinds[k] for k in DEFINITION_KINDS),
        "instances": kinds["instance"],
    }


def _directories(
    files: dict[str, LeanFile],
    headers: dict[str, Header],
    importers: dict[str, int],
) -> list[dict]:
    index: dict[str, int] = {}
    nodes: list[dict] = []
    members: dict[int, list[str]] = defaultdict(list)
    for module in sorted(files):
        parts = files[module].path.split("/")[:-1]
        parent = None
        for depth in range(1, len(parts) + 1):
            path = "/".join(parts[:depth])
            if path not in index:
                index[path] = len(nodes)
                nodes.append(
                    {
                        "index": len(nodes),
                        "name": parts[depth - 1],
                        "path": path,
                        "parent": parent,
                        "depth": depth - 1,
                    }
                )
            parent = index[path]
            members[parent].append(module)
    for node in nodes:
        modules = members[node["index"]]
        kinds: Counter[str] = Counter()
        authors: Counter[str] = Counter()
        documented = 0
        for module in modules:
            kinds += _kind_counts(files[module])
            documented += sum(1 for d in files[module].declarations if d.has_doc)
            authors.update(headers[module].authors)
        # WHY: Tooling modules (linters, tactics) are imported almost
        # everywhere; rank them after mathematical modules in a summary.
        top = sorted(
            modules,
            key=lambda m: (area_of(m) in TOOLING_AREAS, -importers.get(m, 0), m),
        )[:6]
        node.update(
            {
                "modules": len(modules),
                **_tally(kinds),
                "documented": documented,
                "top_authors": authors.most_common(5),
                "top_modules": [[m, files[m].title, importers.get(m, 0)] for m in top],
            }
        )
    return nodes


def _theorem_list(
    entries: list[TheoremEntry],
    locations: dict[str, tuple[str, int]],
    files: dict[str, LeanFile],
) -> dict:
    rows: list[dict] = []
    for entry in entries:
        decls = []
        for name in entry.decls:
            module, line = locations.get(name, ("", 0))
            decls.append(
                {
                    "name": name,
                    "module": module,
                    "path": files[module].path if module else "",
                    "line": line,
                }
            )
        rows.append(
            {
                "key": entry.key,
                "title": entry.title,
                "authors": entry.authors,
                "date": entry.date,
                "decls": decls,
                "external_only": not entry.decls and entry.has_external_link,
            }
        )
    with_decl = [r for r in rows if r["decls"]]
    return {
        "entries": len(rows),
        "with_mathlib_decl": len(with_decl),
        "located_in_scan": sum(
            1 for r in with_decl if all(d["module"] for d in r["decls"])
        ),
        "external_only": sum(1 for r in rows if r["external_only"]),
        "rows": with_decl,
    }


def build_inventory(
    raw_dir: Path,
    source_paths: list[str],
    source: dict,
    *,
    roots: tuple[str, ...] = LIBRARY_ROOTS,
) -> tuple[dict, list[dict], list[dict], LeanValidationReport]:
    """Scan, validate and summarize a Lean library snapshot.

    Args:
        raw_dir: Directory holding the acquired files.
        source_paths: Repository-relative ``.lean`` paths to scan.
        source: Identity of the acquired snapshot (corpus, revision, hashes).
        roots: Top-level modules of the libraries in the snapshot.

    Returns:
        Summary, module records, declaration records and the validation report.
    """
    files = scan_library(raw_dir, source_paths)
    headers = {m: parse_header(f.header_comment) for m, f in files.items()}
    bibliography: dict[str, BibEntry] = parse_bibliography(
        _read_optional(raw_dir, "docs/references.bib")
    )
    keys = set(bibliography)
    cited: dict[str, set[str]] = {}
    dangling: dict[str, set[str]] = {}
    for module, f in files.items():
        text = "\n".join(d.text for d in f.module_docs)
        resolved, unresolved = citations(text, keys)
        if resolved:
            cited[module] = resolved
        if unresolved:
            dangling[module] = unresolved

    graph = lean_graph.build(files, roots)
    report = validate(
        files, headers, graph, root_modules=roots, unresolved_citations=dangling
    )
    measures = (
        lean_graph.metrics(graph, chain_excludes=frozenset(roots))
        if not graph.cyclic
        else None
    )
    importers = measures.transitive_importers if measures else {}

    locations: dict[str, tuple[str, int]] = {}
    for module, f in files.items():
        for d in f.declarations:
            if d.name and d.name not in locations:
                locations[d.name] = (module, d.line)

    kinds_total: Counter[str] = Counter()
    documented_by_kind: Counter[str] = Counter()
    for f in files.values():
        for d in f.declarations:
            kinds_total[d.kind] += 1
            if d.has_doc:
                documented_by_kind[d.kind] += 1

    # --- attribution -------------------------------------------------------
    author_files: Counter[str] = Counter()
    author_years: dict[str, Counter[str]] = defaultdict(Counter)
    author_areas: dict[str, Counter[str]] = defaultdict(Counter)
    timeline: Counter[str] = Counter()
    holders: Counter[str] = Counter()
    authors_per_file: Counter[int] = Counter()
    for module, h in headers.items():
        year = str(h.first_year) if h.first_year else ""
        if year:
            timeline[year] += 1
        holders.update(h.copyright_holders)
        if h.authors:
            authors_per_file[min(len(h.authors), 8)] += 1
        for name in h.authors:
            author_files[name] += 1
            author_areas[name][area_of(module)] += 1
            if year:
                author_years[name][year] += 1
    authors = []
    for name, count in author_files.most_common(TOP_AUTHORS):
        years = sorted(author_years[name])
        authors.append(
            {
                "name": name,
                "files": count,
                "first": years[0] if years else "",
                "last": years[-1] if years else "",
                "years": dict(sorted(author_years[name].items())),
                "areas": author_areas[name].most_common(3),
            }
        )

    # --- areas and the area import matrix ---------------------------------
    area_modules: Counter[str] = Counter(area_of(m) for m in files)
    area_kinds: dict[str, Counter[str]] = defaultdict(Counter)
    for module, f in files.items():
        area_kinds[area_of(module)] += _kind_counts(f)
    area_names = [a for a, _ in area_modules.most_common()]
    area_index = {a: i for i, a in enumerate(area_names)}
    matrix: Counter[tuple[int, int]] = Counter()
    for module, targets in graph.imports.items():
        for target in targets:
            matrix[(area_index[area_of(module)], area_index[area_of(target)])] += 1
    areas = [
        {
            "name": a,
            "modules": area_modules[a],
            "tooling": a in TOOLING_AREAS,
            **_tally(area_kinds[a]),
        }
        for a in area_names
    ]

    # --- foundational modules ---------------------------------------------
    foundational = []
    if measures:
        ranked = sorted(files, key=lambda m: (-importers[m], m))[:TOP_FOUNDATIONAL]
        for module in ranked:
            h = headers[module]
            foundational.append(
                {
                    "module": module,
                    "path": files[module].path,
                    "area": area_of(module),
                    "title": files[module].title,
                    "importers": importers[module],
                    "direct_importers": len(graph.importers[module]),
                    "imports": measures.transitive_imports[module],
                    "depth": measures.depth[module],
                    "authors": list(h.authors[:3]),
                    "year": h.first_year or "",
                    "declarations": len(files[module].declarations),
                }
            )
    depth_hist: Counter[int] = Counter()
    if measures:
        for depth in measures.depth.values():
            depth_hist[depth // 10 * 10] += 1

    # --- cited works --------------------------------------------------------
    citing: dict[str, list[str]] = defaultdict(list)
    for module, ks in cited.items():
        for key in ks:
            citing[key].append(module)
    cited_works = []
    for key, modules in sorted(citing.items(), key=lambda kv: (-len(kv[1]), kv[0]))[
        :TOP_CITED
    ]:
        entry = bibliography[key]
        cited_works.append(
            {
                "key": key,
                "title": entry.title,
                "author": entry.author,
                "year": entry.year,
                "modules": len(modules),
                "areas": Counter(area_of(m) for m in modules).most_common(3),
            }
        )

    theorem_lists = {
        name: _theorem_list(
            parse_theorem_list(_read_optional(raw_dir, f"docs/{name}.yaml")),
            locations,
            files,
        )
        for name in ("100", "1000")
    }

    named = sum(1 for f in files.values() for d in f.declarations if d.name)
    documented = sum(documented_by_kind.values())
    summary = {
        "schema": SCHEMA,
        "source": source,
        "counts": {
            "modules": len(files),
            "lines": sum(f.lines for f in files.values()),
            "bytes": sum(f.bytes for f in files.values()),
            "declarations": sum(kinds_total.values()),
            "named_declarations": named,
            "documented_declarations": documented,
            "by_kind": dict(kinds_total.most_common()),
            "documented_by_kind": dict(documented_by_kind.most_common()),
            "modules_with_module_doc": sum(1 for f in files.values() if f.module_docs),
            "internal_import_edges": graph.edges,
            "external_imports_by_package": dict(graph.external.most_common()),
            "distinct_author_names": len(author_files),
            "bibliography_entries": len(bibliography),
            "cited_bibliography_entries": len(citing),
            "deprecated_module_stubs": sum(
                1 for f in files.values() if f.deprecated_module
            ),
        },
        "attribution": {
            "authors": authors,
            "timeline": dict(sorted(timeline.items())),
            "copyright_holders": holders.most_common(20),
            "authors_per_file": {
                str(k): v for k, v in sorted(authors_per_file.items())
            },
        },
        "areas": areas,
        "area_matrix": [[i, j, n] for (i, j), n in sorted(matrix.items())],
        "directories": _directories(files, headers, importers),
        "foundational": foundational,
        "depth_histogram": {str(k): v for k, v in sorted(depth_hist.items())},
        "longest_chain": [
            [m, files[m].title] for m in (measures.longest_chain if measures else [])
        ],
        "cited_works": cited_works,
        "theorem_lists": theorem_lists,
        "validation": {
            "ok": report.ok,
            "checks": report.checks,
            "errors": report.errors,
            "warnings": report.warnings,
            "not_checked": report.not_checked,
        },
    }

    module_records = []
    for module in sorted(files):
        f, h = files[module], headers[module]
        module_records.append(
            {
                "module": module,
                "path": f.path,
                "area": area_of(module),
                "title": f.title,
                "lines": f.lines,
                "bytes": f.bytes,
                "authors": list(h.authors),
                "copyright_years": list(h.copyright_years),
                "copyright_holders": list(h.copyright_holders),
                "imports": graph.imports[module],
                "external_imports": sorted(
                    {i.module for i in f.imports if i.module not in files}
                ),
                "direct_importers": len(graph.importers[module]),
                "transitive_importers": importers.get(module),
                "transitive_imports": measures.transitive_imports.get(module)
                if measures
                else None,
                "depth": measures.depth.get(module) if measures else None,
                "declarations": dict(_kind_counts(f)),
                "cited_keys": sorted(cited.get(module, ())),
                "uses_module_system": f.uses_module_system,
                "deprecated_module": f.deprecated_module,
            }
        )
    declaration_records = [
        {"module": module, **asdict(d)}
        for module in sorted(files)
        for d in files[module].declarations
    ]
    return summary, module_records, declaration_records, report


def write_inventory(
    out_dir: Path, summary: dict, modules: list[dict], declarations: list[dict]
) -> list[Path]:
    """Write inventory artifacts; return the paths written."""
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    for name, rows in (
        ("modules.jsonl", modules),
        ("declarations.jsonl", declarations),
    ):
        path = out_dir / name
        with path.open("w", encoding="utf-8", newline="\n") as handle:
            for row in rows:
                handle.write(json.dumps(row, ensure_ascii=False) + "\n")
        written.append(path)
    for name, data in (
        ("inventory.json", summary),
        ("validation.json", summary["validation"]),
    ):
        path = out_dir / name
        path.write_text(
            json.dumps(data, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        written.append(path)
    return written
