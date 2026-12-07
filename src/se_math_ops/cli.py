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
from se_math_ops.acquisition.registry import Corpus, RegistryError, load_registry
from se_math_ops.exploration.inventory import build_inventory, write_inventory
from se_math_ops.normalization.metamath import MetamathSyntaxError, parse
from se_math_ops.paths import Layout, RootNotFoundError, find_root
from se_math_ops.verification.metamath import validate
from se_math_ops.visualization.metamath_page import write_pages

METAMATH_CORPUS = "metamath-set-mm"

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
        "Additional corpora (NaturalProofs, Mathlib, ...)",
        "planned",
        "configs/corpora.toml",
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
    for item in planned:
        state = (
            "verified"
            if item.verified
            else ("present-unverified" if item.present else "missing")
        )
        size = f"{item.spec.bytes:,}" if item.spec.bytes is not None else "unknown"
        print(f"{state:<19} {size:>14} bytes  {item.destination}")
        if not item.verified:
            pending += item.spec.bytes or 0
    print(
        f"Would download {pending:,} bytes from {corpus.upstream} at {version.revision}."
    )
    print(f"License: {corpus.license} ({corpus.redistribution}).")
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
    written = write_inventory(out, summary, records, summary["sections"])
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


def cmd_observatory_build(args: argparse.Namespace) -> int:
    """Generate observatory pages from derived inventory data."""
    layout = _layout(args)
    corpus = _corpus(layout, METAMATH_CORPUS)
    version = corpus.version(args.version)
    inventory = layout.derived_dir(corpus.id, version.id) / "inventory.json"
    if not inventory.is_file():
        print(
            f"Missing {inventory}. Run: se-math-ops metamath inventory", file=sys.stderr
        )
        return 1
    summary = json.loads(inventory.read_text(encoding="utf-8"))
    for path in write_pages(layout.explore_dir(corpus.id), summary):
        print(f"wrote {path} ({path.stat().st_size:,} bytes)")
    return 0


def build_parser() -> argparse.ArgumentParser:
    """Build the argument parser."""
    parser = argparse.ArgumentParser(
        prog="se-math-ops",
        description="Research instrument for the structural organization of mathematical knowledge.",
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
        p.set_defaults(func=func)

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
    build.add_argument("--corpus-version", dest="version")
    build.set_defaults(func=cmd_observatory_build)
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
        MetamathSyntaxError,
    ) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
