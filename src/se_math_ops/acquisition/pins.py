"""Pinned file lists for archive-based corpus versions.

A pin list is a tracked, tab-separated file naming every file expected
from an upstream archive, with its role, size in bytes and upstream Git
blob id. It is generated once from the upstream Git tree at the pinned
revision and then used to verify each extracted file independently of
the archive bytes, which hosting services may regenerate.
"""

from collections.abc import Callable
from dataclasses import dataclass
import json
from pathlib import Path, PurePosixPath
import urllib.request

from se_math_ops import __version__
from se_math_ops.acquisition.registry import (
    CorpusFile,
    CorpusPins,
    CorpusVersion,
    RegistryError,
)

PINS_SCHEMA = "se-math-ops/pins/0.1.0"
HEADER_PREFIX = "# "
COLUMNS = ("path", "role", "bytes", "git_blob_sha1")

JsonFetcher = Callable[[str], dict]


class PinsError(RuntimeError):
    """Raised when a pin list is missing, malformed or inconsistent."""


@dataclass(frozen=True)
class Pin:
    """One expected file."""

    path: str
    role: str
    bytes: int
    git_blob_sha1: str


def _safe_path(path: str) -> bool:
    pure = PurePosixPath(path)
    return bool(path) and not pure.is_absolute() and ".." not in pure.parts


def select(tree: list[dict], pins: CorpusPins) -> list[Pin]:
    """Select blobs from a Git tree listing using the registry's rules.

    The first matching rule assigns the role. Results are sorted by path.

    Args:
        tree: Entries with ``path``, ``type``, ``size`` and ``sha``
            (the shape of GitHub's recursive tree API).
        pins: Pin rules from the registry.
    """
    selected: dict[str, Pin] = {}
    for entry in tree:
        if entry.get("type") != "blob":
            continue
        path = entry["path"]
        for rule in pins.rules:
            if PurePosixPath(path).full_match(rule.pattern):
                if not _safe_path(path):
                    msg = f"Unsafe path in upstream tree: {path!r}"
                    raise PinsError(msg)
                selected[path] = Pin(path, rule.role, int(entry["size"]), entry["sha"])
                break
    return [selected[p] for p in sorted(selected)]


def render(pins: list[Pin], *, corpus_id: str, version: CorpusVersion) -> str:
    """Render a pin list as text."""
    lines = [
        f"{HEADER_PREFIX}schema={PINS_SCHEMA}",
        f"{HEADER_PREFIX}corpus={corpus_id}",
        f"{HEADER_PREFIX}version={version.id}",
        f"{HEADER_PREFIX}revision={version.revision}",
        f"{HEADER_PREFIX}files={len(pins)}",
        f"{HEADER_PREFIX}bytes={sum(p.bytes for p in pins)}",
        "\t".join(COLUMNS),
    ]
    lines += [f"{p.path}\t{p.role}\t{p.bytes}\t{p.git_blob_sha1}" for p in pins]
    return "\n".join(lines) + "\n"


def parse(text: str) -> tuple[dict[str, str], list[Pin]]:
    """Parse pin list text into header fields and pins.

    Raises:
        PinsError: If the text is malformed.
    """
    header: dict[str, str] = {}
    pins: list[Pin] = []
    seen_columns = False
    for number, line in enumerate(text.splitlines(), start=1):
        if line.startswith(HEADER_PREFIX):
            key, _, value = line[len(HEADER_PREFIX) :].partition("=")
            header[key] = value
            continue
        if not seen_columns:
            if tuple(line.split("\t")) != COLUMNS:
                msg = f"line {number}: expected column header {COLUMNS}."
                raise PinsError(msg)
            seen_columns = True
            continue
        parts = line.split("\t")
        if len(parts) != len(COLUMNS):
            msg = f"line {number}: expected {len(COLUMNS)} fields."
            raise PinsError(msg)
        path, role, size, blob = parts
        if not _safe_path(path) or not size.isdigit() or len(blob) != 40:
            msg = f"line {number}: malformed entry for {path!r}."
            raise PinsError(msg)
        pins.append(Pin(path, role, int(size), blob))
    if header.get("schema") != PINS_SCHEMA:
        msg = f"unknown or missing schema (expected {PINS_SCHEMA})."
        raise PinsError(msg)
    if int(header.get("files", "-1")) != len(pins):
        msg = "file count in header does not match entries."
        raise PinsError(msg)
    return header, pins


def load(root: Path, version: CorpusVersion) -> list[Pin]:
    """Load the tracked pin list of an archive version.

    Raises:
        PinsError: If the version has no pins, the file is missing, or it
            names a different revision.
    """
    if version.pins is None:
        msg = f"Version '{version.id}' does not use pins."
        raise PinsError(msg)
    path = root / version.pins.path
    if not path.is_file():
        msg = f"Missing pin list {path}. Run: se-math-ops corpus pin <corpus>"
        raise PinsError(msg)
    header, pins = parse(path.read_text(encoding="utf-8"))
    if header.get("revision") != version.revision:
        msg = f"{path} names revision {header.get('revision')}, registry has {version.revision}."
        raise PinsError(msg)
    return pins


def as_files(pins: list[Pin], url: str) -> tuple[CorpusFile, ...]:
    """Express pins as expected files (all fetched from one archive URL)."""
    return tuple(
        CorpusFile(
            path=p.path,
            url=url,
            role=p.role,
            bytes=p.bytes,
            git_blob_sha1=p.git_blob_sha1,
        )
        for p in pins
    )


def github_repository(source: str) -> str:
    """Return ``owner/name`` from a pins source such as ``github:owner/name``.

    Raises:
        RegistryError: For sources other than GitHub repositories.
    """
    prefix = "github:"
    if not source.startswith(prefix) or source.count("/") != 1:
        msg = f"Unsupported pins source '{source}' (expected github:owner/name)."
        raise RegistryError(msg)
    return source[len(prefix) :]


def http_json(url: str) -> dict:
    """Fetch JSON over HTTPS (one request)."""
    if not url.startswith("https://"):
        msg = f"Refusing non-HTTPS URL: {url}"
        raise PinsError(msg)
    request = urllib.request.Request(  # noqa: S310 - scheme checked above
        url,
        headers={
            "User-Agent": f"se-math-ops/{__version__}",
            "Accept": "application/vnd.github+json",
        },
    )
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310
        return json.load(response)


def fetch_tree(
    source: str, revision: str, fetch: JsonFetcher = http_json
) -> list[dict]:
    """Fetch the recursive upstream Git tree at a revision.

    Raises:
        PinsError: If the listing is truncated (incomplete).
    """
    repository = github_repository(source)
    url = f"https://api.github.com/repos/{repository}/git/trees/{revision}?recursive=1"
    data = fetch(url)
    if data.get("truncated"):
        msg = f"Upstream tree listing for {repository}@{revision} is truncated."
        raise PinsError(msg)
    return data["tree"]


def write(
    root: Path,
    corpus_id: str,
    version: CorpusVersion,
    *,
    fetch: JsonFetcher = http_json,
) -> tuple[Path, list[Pin], bool]:
    """Create the pin list for a version, or confirm an existing one.

    Returns:
        The path, the pins, and whether the file was newly written.

    Raises:
        PinsError: If an existing pin list disagrees with the upstream tree.
    """
    if version.pins is None:
        msg = f"Version '{version.id}' does not use pins."
        raise PinsError(msg)
    tree = fetch_tree(version.pins.source, version.revision, fetch)
    pins = select(tree, version.pins)
    if not pins:
        msg = "No upstream files matched the pin rules."
        raise PinsError(msg)
    text = render(pins, corpus_id=corpus_id, version=version)
    path = root / version.pins.path
    if path.is_file():
        if path.read_text(encoding="utf-8") != text:
            msg = f"{path} exists and differs from the upstream tree; not overwritten."
            raise PinsError(msg)
        return path, pins, False
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")
    return path, pins, True
