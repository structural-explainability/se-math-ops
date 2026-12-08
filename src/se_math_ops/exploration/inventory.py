"""Build a corpus inventory from a parsed Metamath database.

The inventory reports what the source contains and who it credits. Every
count is computed from parsed records; every aggregate retains labels so a
reader can return to the underlying statements.

Distinctions used here are the source's own: Metamath keywords (``$a``,
``$p``, ``$e``, ``$f``) and typecodes (``|-`` for provable assertions,
others such as ``wff`` or ``class`` for syntax). No mathematical
classification is imposed.
"""

from collections import Counter, defaultdict
from collections.abc import Iterable
from dataclasses import asdict
import json
import math
from pathlib import Path

from se_math_ops.normalization.metamath import Database, Statement
from se_math_ops.provenance.metamath import Attribution, parse_attribution
from se_math_ops.verification.metamath import ValidationReport

ASSERTION_TYPECODE = "|-"
EXCERPT = 180
TOP_REFERENCED = 400
TOP_SYNTAX = 25
TOP_CONTRIBUTORS = 60
TOP_TAGS = 40
SECTION_TOP_STATEMENTS = 8
SECTION_TOP_CONTRIBUTORS = 6
SCHEMA = "se-math-ops/metamath-inventory/0.1.0"


def _excerpt(text: str, limit: int = EXCERPT) -> str:
    text = " ".join(text.split())
    return text if len(text) <= limit else text[: limit - 1].rstrip() + "…"


def _kind(statement: Statement) -> str:
    """Return a source-defined kind: keyword plus typecode family."""
    if statement.keyword in {"e", "f"}:
        return "hypothesis"
    family = "assertion" if statement.typecode == ASSERTION_TYPECODE else "syntax"
    keyword = "axiom" if statement.keyword == "a" else "theorem"
    return f"{family}-{keyword}"


def attributions(db: Database) -> dict[str, Attribution]:
    """Parse attribution for every $a and $p statement."""
    return {
        s.label: parse_attribution(s.comment)
        for s in db.statements
        if s.keyword in {"a", "p"}
    }


def reference_counts(db: Database) -> Counter[str]:
    """Count, for each label, how many distinct proofs reference it."""
    counts: Counter[str] = Counter()
    for statement in db.statements:
        counts.update(statement.proof_references)
    return counts


def _log2_histogram(values: Iterable[int]) -> list[dict]:
    bins: Counter[int] = Counter()
    for value in values:
        bins[0 if value <= 1 else math.ceil(math.log2(value))] += 1
    return [
        {"from": 1 if b == 0 else 2 ** (b - 1) + 1, "to": 2**b, "count": bins[b]}
        for b in range(max(bins, default=0) + 1)
    ]


def build_inventory(
    db: Database,
    report: ValidationReport,
    source: dict,
) -> tuple[dict, list[dict]]:
    """Compute the inventory summary and per-statement records.

    Args:
        db: Parsed database.
        report: Structural validation report.
        source: Identity of the source bytes (corpus, version, hashes).

    Returns:
        The summary dictionary and the list of per-statement records.
    """
    attrib = attributions(db)
    refs = reference_counts(db)
    assertions = [s for s in db.statements if s.keyword in {"a", "p"}]
    by_label = {s.label: s for s in assertions}

    kinds = Counter(_kind(s) for s in db.statements)
    syntax_typecodes = Counter(
        s.typecode for s in assertions if s.typecode != ASSERTION_TYPECODE
    )

    # --- attribution ---
    role_counts: Counter[str] = Counter()
    contributor_roles: dict[str, Counter[str]] = defaultdict(Counter)
    contributor_years: dict[str, Counter[str]] = defaultdict(Counter)
    contributor_dates: dict[str, list[str]] = defaultdict(list)
    timeline: dict[str, Counter[str]] = defaultdict(Counter)
    tags: Counter[str] = Counter()
    credited = tagged = 0
    for a in attrib.values():
        if any(c.role == "contributed" for c in a.credits):
            credited += 1
        if a.bibliography_tags:
            tagged += 1
        tags.update(a.bibliography_tags)
        for credit in a.credits:
            role = (
                "contributed"
                if credit.role == "contributed"
                else "revised or shortened"
            )
            role_counts[credit.role] += 1
            contributor_roles[credit.name][role] += 1
            if credit.date:
                year = credit.date[:4]
                timeline[year][role] += 1
                contributor_years[credit.name][year] += 1
                contributor_dates[credit.name].append(credit.date)

    contributors = []
    ranked = sorted(
        contributor_roles,
        key=lambda n: (-sum(contributor_roles[n].values()), n),
    )
    for name in ranked[:TOP_CONTRIBUTORS]:
        dates = sorted(contributor_dates[name])
        contributors.append(
            {
                "name": name,
                "contributed": contributor_roles[name]["contributed"],
                "revised_or_shortened": contributor_roles[name]["revised or shortened"],
                "first": dates[0] if dates else "",
                "last": dates[-1] if dates else "",
                "years": dict(sorted(contributor_years[name].items())),
            }
        )

    # --- most referenced ---
    def first_contributor(label: str) -> str:
        for credit in attrib[label].credits:
            if credit.role == "contributed":
                return credit.name
        return ""

    def section_title(statement: Statement) -> str:
        return db.sections[statement.section[-1]].title if statement.section else ""

    def statement_card(label: str) -> dict:
        s = by_label[label]
        return {
            "label": label,
            "kind": _kind(s),
            "references": refs[label],
            "section": section_title(s),
            "contributor": first_contributor(label),
            "comment": _excerpt(s.comment),
            "math": _excerpt(s.math, 140),
        }

    ranked_assertions = sorted(
        (s.label for s in assertions if s.typecode == ASSERTION_TYPECODE),
        key=lambda label: (-refs[label], label),
    )
    ranked_syntax = sorted(
        (s.label for s in assertions if s.typecode != ASSERTION_TYPECODE),
        key=lambda label: (-refs[label], label),
    )

    # --- sections (subtree tallies) ---
    section_totals: list[Counter[str]] = [Counter() for _ in db.sections]
    section_contributors: list[Counter[str]] = [Counter() for _ in db.sections]
    section_best: list[list[str]] = [[] for _ in db.sections]
    for s in assertions:
        if s.typecode != ASSERTION_TYPECODE:
            continue
        kind = _kind(s)
        names = {c.name for c in attrib[s.label].credits if c.role == "contributed"}
        for index in s.section:
            section_totals[index][kind] += 1
            section_contributors[index].update(names)
            section_best[index].append(s.label)
    sections = []
    for sec in db.sections:
        best = sorted(section_best[sec.index], key=lambda lb: (-refs[lb], lb))
        sections.append(
            {
                "index": sec.index,
                "level": sec.level,
                "title": sec.title,
                "parent": sec.parent,
                "line": sec.line,
                "theorems": section_totals[sec.index]["assertion-theorem"],
                "axioms": section_totals[sec.index]["assertion-axiom"],
                "contributors": len(section_contributors[sec.index]),
                "top_contributors": [
                    [n, c]
                    for n, c in section_contributors[sec.index].most_common(
                        SECTION_TOP_CONTRIBUTORS
                    )
                ],
                "top_statements": [
                    [lb, refs[lb]] for lb in best[:SECTION_TOP_STATEMENTS]
                ],
            }
        )

    theorems = [s for s in assertions if s.keyword == "p"]
    hypothesis_arity = Counter(
        min(len(s.essential_hypotheses), 10)
        for s in assertions
        if s.typecode == ASSERTION_TYPECODE
    )

    summary = {
        "schema": SCHEMA,
        "source": source,
        "validation": report.as_dict(),
        "counts": {
            "labeled_statements": len(db.statements),
            "by_kind": dict(sorted(kinds.items())),
            "syntax_typecodes": dict(syntax_typecodes.most_common()),
            "constants": db.constants,
            "variables": db.variables,
            "disjoint_declarations": db.disjoint_declarations,
            "comments": db.comments,
            "sections": len(db.sections),
            "max_scope_depth": db.max_scope_depth,
            "compressed_proofs": sum(
                1 for s in theorems if s.proof_format == "compressed"
            ),
            "normal_proofs": sum(1 for s in theorems if s.proof_format == "normal"),
            "proof_reference_edges": sum(len(s.proof_references) for s in theorems),
        },
        "attribution": {
            "assertions_with_contributor_credit": credited,
            "assertions_with_bibliography_tag": tagged,
            "assertions": len(assertions),
            "distinct_contributor_identifiers": len(contributor_roles),
            "credits_by_role": dict(role_counts.most_common()),
            "timeline": {y: dict(c) for y, c in sorted(timeline.items())},
            "contributors": contributors,
            "bibliography_tags": [[t, c] for t, c in tags.most_common(TOP_TAGS)],
        },
        "proof_steps_histogram": _log2_histogram(s.proof_steps for s in theorems),
        "hypothesis_arity": {str(k): v for k, v in sorted(hypothesis_arity.items())},
        "most_referenced": [
            statement_card(lb) for lb in ranked_assertions[:TOP_REFERENCED]
        ],
        "most_referenced_syntax": [
            statement_card(lb) for lb in ranked_syntax[:TOP_SYNTAX]
        ],
        "sections": sections,
    }

    records = []
    for s in db.statements:
        record = asdict(s)
        record["section"] = list(s.section)
        record["essential_hypotheses"] = list(s.essential_hypotheses)
        record["proof_references"] = list(s.proof_references)
        record["kind"] = _kind(s)
        record["referenced_by_proofs"] = refs[s.label]
        if s.label in attrib:
            a = attrib[s.label]
            record["credits"] = [asdict(c) for c in a.credits]
            record["bibliography_tags"] = list(a.bibliography_tags)
            record["cross_references"] = list(a.cross_references)
            record["new_usage_discouraged"] = a.new_usage_discouraged
            record["proof_modification_discouraged"] = a.proof_modification_discouraged
        records.append(record)
    return summary, records


def write_inventory(
    out_dir: Path,
    summary: dict,
    records: list[dict],
    sections: list[dict],
    disjoint: dict[str, tuple[tuple[str, str], ...]] | None = None,
) -> list[Path]:
    """Write derived artifacts; return the paths written.

    With ``disjoint``, also write ``disjoint.jsonl``: one line per assertion
    with mandatory disjoint-variable pairs, in source order. It is a
    separate file so that ``statements.jsonl`` keeps its established bytes.
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    written = []
    statements_path = out_dir / "statements.jsonl"
    with statements_path.open("w", encoding="utf-8", newline="\n") as handle:
        for record in records:
            handle.write(json.dumps(record, ensure_ascii=False, separators=(",", ":")))
            handle.write("\n")
    written.append(statements_path)
    if disjoint is not None:
        disjoint_path = out_dir / "disjoint.jsonl"
        with disjoint_path.open("w", encoding="utf-8", newline="\n") as handle:
            for label, pairs in disjoint.items():
                row = {"label": label, "pairs": [list(p) for p in pairs]}
                handle.write(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
                handle.write("\n")
        written.append(disjoint_path)
    for name, payload in (
        ("inventory.json", summary),
        ("sections.json", sections),
        ("validation.json", summary["validation"]),
    ):
        path = out_dir / name
        path.write_text(
            json.dumps(payload, ensure_ascii=False, indent=1) + "\n",
            encoding="utf-8",
            newline="\n",
        )
        written.append(path)
    return written
