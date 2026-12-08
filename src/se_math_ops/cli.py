"""Command-line interface for SE Math Ops.

Commands that touch the network say so and respect a byte budget.
No command launches paid computation.
"""

import argparse
from collections.abc import Sequence
import json
from pathlib import Path
import sys
import time

from se_math_ops import __version__
from se_math_ops.acquisition import acquire as acq
from se_math_ops.acquisition import pins as pinlist
from se_math_ops.acquisition.registry import Corpus, RegistryError, load_registry
from se_math_ops.exploration import lean_inventory
from se_math_ops.exploration.inventory import build_inventory, write_inventory
from se_math_ops.normalization.lean import LeanScanError
from se_math_ops.normalization.metamath import MetamathSyntaxError, parse
from se_math_ops.paths import Layout, RootNotFoundError, find_root
from se_math_ops.verification import lean_evidence
from se_math_ops.verification.metamath import validate
from se_math_ops.visualization import mathlib_page, metamath_page

METAMATH_CORPUS = "metamath-set-mm"
MATHLIB_CORPUS = "mathlib"
PLAN_LIST_LIMIT = 25

# Capability status shown by `se-math-ops status`. Keep in sync with
# docs/en/status.md. "implemented" means code and tests exist.
CAPABILITIES: tuple[tuple[str, str, str], ...] = (
    ("Versioned corpus registry", "implemented", "configs/corpora.toml"),
    ("Pinned acquisition with hashes and manifests", "implemented", "corpus acquire"),
    ("Metamath structural parsing", "implemented", "metamath inventory"),
    (
        "Metamath structural validation (not proof checking)",
        "implemented",
        "metamath inventory",
    ),
    (
        "Source-local attribution extraction (Metamath)",
        "implemented",
        "metamath inventory",
    ),
    (
        "Corpus inventory observatory view (Metamath)",
        "implemented",
        "observatory build",
    ),
    (
        "Proof checking via external Metamath verifier",
        "planned",
        "configs/verifiers.toml",
    ),
    (
        "Archive acquisition with per-file pins (Mathlib)",
        "implemented",
        "corpus pin / corpus acquire",
    ),
    ("Lean 4 source scanning (not elaboration)", "implemented", "mathlib inventory"),
    (
        "Lean structural validation and import graph",
        "implemented",
        "mathlib inventory",
    ),
    (
        "Source-local attribution extraction (Mathlib headers, citations)",
        "implemented",
        "mathlib inventory",
    ),
    (
        "Corpus inventory observatory view (Mathlib)",
        "implemented",
        "observatory build",
    ),
    (
        "Additional corpora (NaturalProofs, LeanDojo, Mizar, AFP)",
        "planned",
        "configs/corpora.toml",
    ),
    (
        "Mathlib verification, tiers A and B (run 2026-12-07)",
        "implemented",
        "lean/Invoke-MathlibVerification.ps1",
    ),
    (
        "Mathlib declaration references (run 2026-12-07)",
        "implemented",
        "lean/Invoke-MathlibDependencies.ps1",
    ),
    (
        "Mathlib verification tiers C and D (prepared)",
        "planned",
        "lean/",
    ),
    (
        "Reading and checking Lean verification evidence",
        "implemented",
        "mathlib evidence",
    ),
    ("Candidate mechanism extraction", "planned", "src/se_math_ops/extraction"),
    (
        "Decomposition and composition exploration",
        "planned",
        "src/se_math_ops/composition",
    ),
    ("Semantic and structural embeddings", "planned", "configs/embeddings.toml"),
    ("Investigator adapters (human and AI)", "planned", "configs/models.toml"),
    ("PROV-O / nanopublication export", "planned", "src/se_math_ops/provenance"),
    (
        "Formal experiment registration tooling",
        "planned",
        "contracts/RECORD_PRESERVATION.md",
    ),
)


def _layout(args: argparse.Namespace) -> Layout:
    root = Path(args.root) if args.root else find_root()
    return Layout(root)


def _corpus(layout: Layout, corpus_id: str) -> Corpus:
    return load_registry(layout.registry).get(corpus_id)


def cmd_status(args: argparse.Namespace) -> int:
    """Show implemented and planned capabilities."""
    del args
    width = max(len(name) for name, _, _ in CAPABILITIES)
    for name, status, where in CAPABILITIES:
        print(f"{name:<{width}}  {status:<11}  {where}")
    return 0


def cmd_corpus_list(args: argparse.Namespace) -> int:
    """List registered corpora."""
    layout = _layout(args)
    registry = load_registry(layout.registry)
    for corpus in registry.corpora:
        versions = ", ".join(v.id for v in corpus.versions) or "-"
        print(f"{corpus.id:<18} {corpus.status:<11} {corpus.license:<12} {versions}")
        print(f"{'':<18} {corpus.title}: {corpus.representation}")
    return 0


def cmd_corpus_plan(args: argparse.Namespace) -> int:
    """Dry run: show what acquisition would download. No network access."""
    layout = _layout(args)
    corpus = _corpus(layout, args.corpus)
    version = corpus.version(args.version)
    planned = acq.plan(layout, corpus, version)
    pending = 0
    states: dict[str, int] = {}
    for item in planned:
        state = (
            "verified"
            if item.verified
            else ("present-unverified" if item.present else "missing")
        )
        states[state] = states.get(state, 0) + 1
        size = f"{item.spec.bytes:,}" if item.spec.bytes is not None else "unknown"
        if len(planned) <= PLAN_LIST_LIMIT or args.files:
            print(f"{state:<19} {size:>14} bytes  {item.destination}")
        if not item.verified:
            pending += item.spec.bytes or 0
    if len(planned) > PLAN_LIST_LIMIT and not args.files:
        summary = ", ".join(f"{n:,} {s}" for s, n in sorted(states.items()))
        print(f"{len(planned):,} pinned files: {summary} (use --files to list).")
    if version.archive is not None and pending:
        print(
            f"Would download one archive from {version.archive.url} and extract "
            f"{pending:,} bytes of pinned files."
        )
    else:
        print(
            f"Would download {pending:,} bytes from {corpus.upstream} at {version.revision}."
        )
    print(f"License: {corpus.license} ({corpus.redistribution}).")
    return 0


def cmd_corpus_pin(args: argparse.Namespace) -> int:
    """Create or confirm the pin list of an archive version (one API request)."""
    layout = _layout(args)
    corpus = _corpus(layout, args.corpus)
    version = corpus.version(args.version)
    path, pins, written = pinlist.write(layout.root, corpus.id, version)
    roles: dict[str, int] = {}
    for pin in pins:
        roles[pin.role] = roles.get(pin.role, 0) + 1
    total = sum(pin.bytes for pin in pins)
    state = "written" if written else "confirmed, unchanged"
    print(f"{path} ({state}): {len(pins):,} files, {total:,} bytes; {roles}")
    return 0


def cmd_corpus_acquire(args: argparse.Namespace) -> int:
    """Acquire a corpus version (network access)."""
    layout = _layout(args)
    corpus = _corpus(layout, args.corpus)
    version = corpus.version(args.version)
    start = time.perf_counter()
    log, manifest = acq.acquire(layout, corpus, version, max_bytes=args.max_bytes)
    for line in log:
        print(line)
    print(f"Done in {time.perf_counter() - start:.1f}s. Manifest: {manifest}")
    return 0


def cmd_corpus_verify(args: argparse.Namespace) -> int:
    """Verify local bytes against registry and manifest."""
    layout = _layout(args)
    corpus = _corpus(layout, args.corpus)
    version = corpus.version(args.version)
    problems = acq.verify(layout, corpus, version)
    for problem in problems:
        print(f"PROBLEM {problem}")
    if not problems:
        print(f"{corpus.id} {version.id}: all files verified.")
    return 1 if problems else 0


def _source_identity(layout: Layout, corpus: Corpus, version_id: str) -> dict:
    manifest = acq.read_manifest(layout.manifest_path(corpus.id, version_id))
    source_file = next(f for f in manifest["file"] if f["role"] == "source")
    return {
        "corpus_id": corpus.id,
        "corpus_title": corpus.title,
        "version_id": version_id,
        "upstream": corpus.upstream,
        "revision": manifest["revision"],
        "revision_date": manifest["revision_date"],
        "license": manifest["license"],
        "retrieved_at": manifest["retrieved_at"],
        "file": source_file["path"],
        "bytes": source_file["bytes"],
        "sha256": source_file["sha256"],
    }


def cmd_metamath_inventory(args: argparse.Namespace) -> int:
    """Parse, validate and inventory the acquired Metamath database."""
    layout = _layout(args)
    corpus = _corpus(layout, METAMATH_CORPUS)
    version = corpus.version(args.version)
    problems = acq.verify(layout, corpus, version)
    if problems:
        for problem in problems:
            print(f"PROBLEM {problem}", file=sys.stderr)
        print("Acquire and verify the corpus first.", file=sys.stderr)
        return 1
    source = _source_identity(layout, corpus, version.id)
    path = layout.raw_dir(corpus.id, version.id) / source["file"]
    start = time.perf_counter()
    text = path.read_text(encoding="utf-8")
    db = parse(text)
    parsed = time.perf_counter()
    report = validate(db)
    summary, records = build_inventory(db, report, source)
    out = layout.derived_dir(corpus.id, version.id)
    written = write_inventory(
        out, summary, records, summary["sections"], disjoint=db.disjoint
    )
    done = time.perf_counter()
    c = summary["counts"]
    print(
        f"Parsed {c['labeled_statements']:,} labeled statements in {parsed - start:.1f}s."
    )
    print(f"Kinds: {json.dumps(c['by_kind'])}")
    print(
        f"Structural validation: {'passed' if report.ok else 'FAILED'} {json.dumps(report.checks)}"
    )
    for path_written in written:
        print(f"wrote {path_written}")
    print(f"Total {done - start:.1f}s.")
    return 0 if report.ok else 1


def _archive_source_identity(layout: Layout, corpus: Corpus, version_id: str) -> dict:
    manifest = acq.read_manifest(layout.manifest_path(corpus.id, version_id))
    raw = layout.raw_dir(corpus.id, version_id)
    toolchain = raw / "lean-toolchain"
    return {
        "corpus_id": corpus.id,
        "corpus_title": corpus.title,
        "version_id": version_id,
        "upstream": corpus.upstream,
        "revision": manifest["revision"],
        "revision_date": manifest["revision_date"],
        "license": manifest["license"],
        "retrieved_at": manifest["retrieved_at"],
        "files": manifest["files"],
        "bytes": manifest["bytes"],
        "pins_sha256": manifest["pins"]["sha256"],
        "checksums_sha256": manifest["checksums"]["sha256"],
        "lean_toolchain": toolchain.read_text(encoding="utf-8").strip()
        if toolchain.is_file()
        else "",
    }


def cmd_mathlib_inventory(args: argparse.Namespace) -> int:
    """Scan, validate and inventory the acquired Mathlib snapshot."""
    layout = _layout(args)
    corpus = _corpus(layout, MATHLIB_CORPUS)
    version = corpus.version(args.version)
    start = time.perf_counter()
    problems = acq.verify(layout, corpus, version)
    if problems:
        for problem in problems[:20]:
            print(f"PROBLEM {problem}", file=sys.stderr)
        print("Acquire and verify the corpus first.", file=sys.stderr)
        return 1
    verified = time.perf_counter()
    source = _archive_source_identity(layout, corpus, version.id)
    paths = [
        f.path
        for f in acq.expected_files(layout, version)
        if f.role == "source" and f.path.endswith(".lean")
    ]
    summary, modules, declarations, report = lean_inventory.build_inventory(
        layout.raw_dir(corpus.id, version.id), paths, source
    )
    out = layout.derived_dir(corpus.id, version.id)
    written = lean_inventory.write_inventory(out, summary, modules, declarations)
    done = time.perf_counter()
    c = summary["counts"]
    print(f"Verified {source['files']:,} files in {verified - start:.1f}s.")
    print(
        f"Scanned {c['modules']:,} modules, {c['declarations']:,} declarations, "
        f"{c['internal_import_edges']:,} import edges."
    )
    print(f"Kinds: {json.dumps(c['by_kind'])}")
    print(
        f"Structural validation: {'passed' if report.ok else 'FAILED'} "
        f"({len(report.errors)} errors, {len(report.warnings)} warnings)"
    )
    for warning in report.warnings:
        print(f"  warning: {warning[:240]}")
    for error in report.errors:
        print(f"  error: {error[:240]}")
    for path_written in written:
        print(f"wrote {path_written}")
    print(f"Total {done - start:.1f}s.")
    return 0 if report.ok else 1


PAGE_WRITERS = {
    METAMATH_CORPUS: (metamath_page.write_pages, "se-math-ops metamath inventory"),
    MATHLIB_CORPUS: (mathlib_page.write_pages, "se-math-ops mathlib inventory"),
}


def cmd_mathlib_evidence(args: argparse.Namespace) -> int:
    """Summarize and check a recorded Lean verification run (runs no Lean)."""
    layout = _layout(args)
    corpus = _corpus(layout, MATHLIB_CORPUS)
    version = corpus.version(args.version)
    root = layout.derived_dir(corpus.id, version.id) / "verification"
    if args.run:
        run_dir = root / args.run
    else:
        runs = lean_evidence.find_runs(root)
        if not runs:
            print(f"No verification evidence in {root}.")
            print("See docs/en/verification.md; the runner needs authorization.")
            return 1
        run_dir = runs[-1]
    summary = lean_evidence.summarize(lean_evidence.load(run_dir), run_dir)
    for line in summary.lines:
        print(line)
    for problem in summary.problems:
        print(f"PROBLEM {problem}", file=sys.stderr)
    return 0 if summary.ok else 1


def cmd_observatory_build(args: argparse.Namespace) -> int:
    """Generate observatory pages from derived inventory data."""
    layout = _layout(args)
    registered = {c.id for c in load_registry(layout.registry).corpora}
    selected = (
        [args.corpus] if args.corpus else [c for c in PAGE_WRITERS if c in registered]
    )
    built = 0
    for corpus_id in selected:
        if corpus_id not in PAGE_WRITERS:
            print(f"No observatory view for '{corpus_id}'.", file=sys.stderr)
            return 1
        write, command = PAGE_WRITERS[corpus_id]
        corpus = _corpus(layout, corpus_id)
        version = corpus.version(args.version if args.corpus else None)
        inventory = layout.derived_dir(corpus.id, version.id) / "inventory.json"
        if not inventory.is_file():
            print(f"skip {corpus_id}: missing {inventory}. Run: {command}")
            continue
        summary = json.loads(inventory.read_text(encoding="utf-8"))
        for path in write(layout.explore_dir(corpus.id), summary):
            print(f"wrote {path} ({path.stat().st_size:,} bytes)")
        built += 1
    return 0 if built else 1


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="se-math-ops",
        description="Explore the structural and compositional organization of mathematical knowledge.",
    )
    parser.add_argument(
        "--version", action="version", version=f"se-math-ops {__version__}"
    )
    parser.add_argument(
        "--root",
        help="Repository root (default: search upward for configs/corpora.toml).",
    )
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser(
        "status", help="Show implemented and planned capabilities."
    ).set_defaults(func=cmd_status)

    corpus = sub.add_parser(
        "corpus", help="Corpus registry, acquisition and verification."
    )
    corpus_sub = corpus.add_subparsers(dest="corpus_command", required=True)
    corpus_sub.add_parser("list", help="List registered corpora.").set_defaults(
        func=cmd_corpus_list
    )
    for name, func, help_text in (
        (
            "plan",
            cmd_corpus_plan,
            "Dry run: show what would be downloaded (no network).",
        ),
        (
            "acquire",
            cmd_corpus_acquire,
            "Download pinned files, verify hashes, write manifest (network).",
        ),
        (
            "verify",
            cmd_corpus_verify,
            "Verify local files against registry and manifest.",
        ),
    ):
        p = corpus_sub.add_parser(name, help=help_text)
        p.add_argument("corpus", help="Corpus id from configs/corpora.toml.")
        p.add_argument(
            "--corpus-version",
            dest="version",
            help="Version id (default: latest registered).",
        )
        if name == "acquire":
            p.add_argument(
                "--max-bytes",
                type=int,
                default=acq.DEFAULT_MAX_BYTES,
                help=f"Download budget in bytes (default {acq.DEFAULT_MAX_BYTES:,}).",
            )
        if name == "plan":
            p.add_argument(
                "--files", action="store_true", help="List every expected file."
            )
        p.set_defaults(func=func)

    pin = corpus_sub.add_parser(
        "pin",
        help="Create or confirm the pin list of an archive version (one GitHub API request).",
    )
    pin.add_argument("corpus", help="Corpus id from configs/corpora.toml.")
    pin.add_argument("--corpus-version", dest="version")
    pin.set_defaults(func=cmd_corpus_pin)

    metamath = sub.add_parser("metamath", help="Metamath corpus operations.")
    mm_sub = metamath.add_subparsers(dest="metamath_command", required=True)
    inv = mm_sub.add_parser(
        "inventory", help="Parse, validate and inventory set.mm (local, no network)."
    )
    inv.add_argument("--corpus-version", dest="version")
    inv.set_defaults(func=cmd_metamath_inventory)

    obs = sub.add_parser("observatory", help="Observatory views.")
    obs_sub = obs.add_subparsers(dest="observatory_command", required=True)
    build = obs_sub.add_parser(
        "build", help="Generate documentation views from derived data."
    )
    build.add_argument(
        "--corpus", help="Build one corpus view (default: every view with data)."
    )
    build.add_argument(
        "--corpus-version", dest="version", help="Version id (requires --corpus)."
    )
    build.set_defaults(func=cmd_observatory_build)

    mathlib = sub.add_parser("mathlib", help="Mathlib (Lean 4) corpus operations.")
    ml_sub = mathlib.add_subparsers(dest="mathlib_command", required=True)
    ml_inv = ml_sub.add_parser(
        "inventory",
        help="Scan, validate and inventory the Mathlib snapshot (local, no network).",
    )
    ml_inv.add_argument("--corpus-version", dest="version")
    ml_inv.set_defaults(func=cmd_mathlib_inventory)
    ml_ev = ml_sub.add_parser(
        "evidence",
        help="Summarize and check recorded Lean verification evidence (runs no Lean).",
    )
    ml_ev.add_argument("--corpus-version", dest="version")
    ml_ev.add_argument("--run", help="Run id (default: the latest run).")
    ml_ev.set_defaults(func=cmd_mathlib_evidence)
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command-line interface."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except (
        RegistryError,
        RootNotFoundError,
        acq.AcquisitionError,
        pinlist.PinsError,
        MetamathSyntaxError,
        LeanScanError,
        lean_evidence.EvidenceError,
    ) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
