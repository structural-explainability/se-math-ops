"""Plan, acquire and verify pinned corpus files.

Acquisition is resumable and idempotent: files already present with the
expected size and hashes are not downloaded again. Each file is checked
against the registry's expected size and, when declared, the upstream Git
blob id, which gives an integrity check independent of this tool.

An acquisition manifest is written once per corpus version and records the
first successful retrieval. Later runs verify against it rather than
replacing it.

Versions with many files (for example a Lean library) are acquired from a
single upstream archive. Only files named in the version's tracked pin
list are extracted, each is verified against its pinned size and Git blob
id, and the SHA-256 of every file is recorded once in a ``sha256sum``
compatible checksum file beside the manifest.
"""

from collections.abc import Callable, Iterator
from dataclasses import dataclass
from datetime import UTC, datetime
import hashlib
from pathlib import Path, PurePosixPath
import tarfile
import tomllib
from typing import IO
import urllib.request

from se_math_ops import __version__
from se_math_ops.acquisition import pins as pinlist
from se_math_ops.acquisition.registry import Corpus, CorpusFile, CorpusVersion
from se_math_ops.paths import Layout

CHUNK = 1 << 20
DEFAULT_MAX_BYTES = 500_000_000
MANIFEST_SCHEMA = "se-math-ops/acquisition-manifest/0.1.0"
ARCHIVE_MANIFEST_SCHEMA = "se-math-ops/acquisition-manifest/0.2.0"
ARCHIVE_NOTE = (
    "Archive bytes are recorded as observed; hosting services may regenerate "
    "archives. Integrity rests on the pinned size and Git blob id of every "
    "extracted file and on the checksum file."
)

Fetcher = Callable[[str], Iterator[bytes]]


class AcquisitionError(RuntimeError):
    """Raised when acquisition or verification fails."""


@dataclass(frozen=True)
class FileDigest:
    """Size and hashes of a local file."""

    bytes: int
    sha256: str
    git_blob_sha1: str


@dataclass(frozen=True)
class PlannedFile:
    """What acquisition would do for one file."""

    spec: CorpusFile
    destination: Path
    present: bool
    verified: bool


def digest_file(path: Path) -> FileDigest:
    """Compute size, SHA-256 and Git blob SHA-1 of a file."""
    size = path.stat().st_size
    sha256 = hashlib.sha256()
    blob = hashlib.sha1(f"blob {size}\0".encode("ascii"), usedforsecurity=False)
    with path.open("rb") as handle:
        while chunk := handle.read(CHUNK):
            sha256.update(chunk)
            blob.update(chunk)
    return FileDigest(
        bytes=size, sha256=sha256.hexdigest(), git_blob_sha1=blob.hexdigest()
    )


def _matches_spec(digest: FileDigest, spec: CorpusFile) -> list[str]:
    problems: list[str] = []
    if spec.bytes is not None and digest.bytes != spec.bytes:
        problems.append(f"size {digest.bytes} != expected {spec.bytes}")
    if spec.git_blob_sha1 and digest.git_blob_sha1 != spec.git_blob_sha1:
        problems.append(
            f"git blob {digest.git_blob_sha1} != expected {spec.git_blob_sha1}"
        )
    return problems


def http_fetcher(url: str) -> Iterator[bytes]:
    """Stream bytes from an HTTPS URL.

    Raises:
        AcquisitionError: If the URL is not HTTPS.
    """
    if not url.startswith("https://"):
        msg = f"Refusing non-HTTPS URL: {url}"
        raise AcquisitionError(msg)
    request = urllib.request.Request(  # noqa: S310 - scheme checked above
        url, headers={"User-Agent": f"se-math-ops/{__version__}"}
    )
    with urllib.request.urlopen(request, timeout=120) as response:  # noqa: S310
        while chunk := response.read(CHUNK):
            yield chunk


def expected_files(layout: Layout, version: CorpusVersion) -> tuple[CorpusFile, ...]:
    """Return every file a version is expected to provide."""
    if version.archive is None:
        return version.files
    return pinlist.as_files(pinlist.load(layout.root, version), version.archive.url)


def plan(layout: Layout, corpus: Corpus, version: CorpusVersion) -> list[PlannedFile]:
    """Describe what acquisition would do, without network access."""
    destination_dir = layout.raw_dir(corpus.id, version.id)
    planned: list[PlannedFile] = []
    for spec in expected_files(layout, version):
        destination = destination_dir / spec.path
        present = destination.is_file()
        verified = present and not _matches_spec(digest_file(destination), spec)
        planned.append(PlannedFile(spec, destination, present, verified))
    return planned


def _download(spec: CorpusFile, destination: Path, fetcher: Fetcher) -> FileDigest:
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    with partial.open("wb") as handle:
        for chunk in fetcher(spec.url):
            handle.write(chunk)
    digest = digest_file(partial)
    problems = _matches_spec(digest, spec)
    if problems:
        partial.unlink()
        msg = f"{spec.path}: downloaded bytes rejected: {'; '.join(problems)}"
        raise AcquisitionError(msg)
    partial.replace(destination)
    return digest


def _write_verified(
    stream: IO[bytes], spec: CorpusFile, destination: Path
) -> FileDigest:
    """Copy a stream to ``destination`` while hashing; keep it only if it verifies."""
    destination.parent.mkdir(parents=True, exist_ok=True)
    partial = destination.with_name(destination.name + ".part")
    data = stream.read()
    size = len(data)
    blob = hashlib.sha1(f"blob {size}\0".encode("ascii"), usedforsecurity=False)
    blob.update(data)
    digest = FileDigest(
        bytes=size,
        sha256=hashlib.sha256(data).hexdigest(),
        git_blob_sha1=blob.hexdigest(),
    )
    problems = _matches_spec(digest, spec)
    if problems:
        msg = f"{spec.path}: extracted bytes rejected: {'; '.join(problems)}"
        raise AcquisitionError(msg)
    partial.write_bytes(data)
    partial.replace(destination)
    return digest


@dataclass(frozen=True)
class ArchiveObservation:
    """What was observed about a downloaded archive."""

    bytes: int
    sha256: str


def _download_archive(
    url: str, destination: Path, fetcher: Fetcher, max_bytes: int
) -> ArchiveObservation:
    destination.parent.mkdir(parents=True, exist_ok=True)
    sha256 = hashlib.sha256()
    size = 0
    with destination.open("wb") as handle:
        for chunk in fetcher(url):
            size += len(chunk)
            if size > max_bytes:
                handle.close()
                destination.unlink()
                msg = f"Archive download exceeded budget of {max_bytes:,} bytes."
                raise AcquisitionError(msg)
            sha256.update(chunk)
            handle.write(chunk)
    return ArchiveObservation(bytes=size, sha256=sha256.hexdigest())


def _extract(
    archive: Path,
    strip: int,
    wanted: dict[str, CorpusFile],
    destination_dir: Path,
) -> dict[str, FileDigest]:
    digests: dict[str, FileDigest] = {}
    with tarfile.open(archive, mode="r:gz") as tar:
        for member in tar:
            parts = PurePosixPath(member.name).parts
            if len(parts) <= strip:
                continue
            relative = "/".join(parts[strip:])
            spec = wanted.get(relative)
            if spec is None:
                continue
            if not member.isfile():
                msg = f"{relative}: archive member is not a regular file."
                raise AcquisitionError(msg)
            stream = tar.extractfile(member)
            if stream is None:
                msg = f"{relative}: archive member could not be read."
                raise AcquisitionError(msg)
            with stream:
                digests[relative] = _write_verified(
                    stream, spec, destination_dir / relative
                )
    missing = sorted(set(wanted) - set(digests))
    if missing:
        shown = ", ".join(missing[:5])
        msg = f"{len(missing)} pinned files not found in archive (e.g. {shown})."
        raise AcquisitionError(msg)
    return digests


def checksums_path(layout: Layout, corpus_id: str, version_id: str) -> Path:
    """Return the tracked ``sha256sum``-format checksum file of a version."""
    return layout.manifest_path(corpus_id, version_id).with_name(f"{version_id}.sha256")


def render_checksums(digests: dict[str, FileDigest]) -> str:
    """Render per-file SHA-256 digests in ``sha256sum`` format, sorted by path."""
    return "".join(f"{digests[path].sha256}  {path}\n" for path in sorted(digests))


def parse_checksums(text: str) -> dict[str, str]:
    """Parse ``sha256sum``-format text into a path-to-digest mapping."""
    recorded: dict[str, str] = {}
    for line in text.splitlines():
        digest, _, path = line.partition("  ")
        if path:
            recorded[path] = digest
    return recorded


def _sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _toml_string(value: str) -> str:
    escaped = value.replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def render_manifest(
    corpus: Corpus,
    version: CorpusVersion,
    digests: dict[str, FileDigest],
    retrieved_at: str,
) -> str:
    """Render an acquisition manifest as TOML text."""
    lines = [
        "# Acquisition manifest (generated by se-math-ops; do not edit).",
        "# Records the first verified retrieval of this corpus version.",
        "",
        f"schema = {_toml_string(MANIFEST_SCHEMA)}",
        f"corpus_id = {_toml_string(corpus.id)}",
        f"corpus_title = {_toml_string(corpus.title)}",
        f"version_id = {_toml_string(version.id)}",
        f"upstream = {_toml_string(corpus.upstream)}",
        f"revision = {_toml_string(version.revision)}",
        f"revision_date = {_toml_string(version.revision_date)}",
        f"license = {_toml_string(corpus.license)}",
        f"license_evidence = {_toml_string(corpus.license_evidence)}",
        f"redistribution = {_toml_string(corpus.redistribution)}",
        f"retrieved_at = {_toml_string(retrieved_at)}",
        f"tool = {_toml_string('se-math-ops ' + __version__)}",
    ]
    for spec in version.files:
        digest = digests[spec.path]
        lines += [
            "",
            "[[file]]",
            f"path = {_toml_string(spec.path)}",
            f"role = {_toml_string(spec.role)}",
            f"url = {_toml_string(spec.url)}",
            f"bytes = {digest.bytes}",
            f"sha256 = {_toml_string(digest.sha256)}",
            f"git_blob_sha1 = {_toml_string(digest.git_blob_sha1)}",
        ]
    return "\n".join(lines) + "\n"


def render_archive_manifest(
    corpus: Corpus,
    version: CorpusVersion,
    *,
    observation: ArchiveObservation | None,
    pins_text: str,
    checksums_text: str,
    checksums_relative: str,
    files: int,
    total_bytes: int,
    retrieved_at: str,
) -> str:
    """Render the acquisition manifest of an archive-based version."""
    if version.archive is None or version.pins is None:
        msg = f"Version '{version.id}' is not archive-based."
        raise AcquisitionError(msg)
    lines = [
        "# Acquisition manifest (generated by se-math-ops; do not edit).",
        "# Records the first verified retrieval of this corpus version.",
        "",
        f"schema = {_toml_string(ARCHIVE_MANIFEST_SCHEMA)}",
        f"corpus_id = {_toml_string(corpus.id)}",
        f"corpus_title = {_toml_string(corpus.title)}",
        f"version_id = {_toml_string(version.id)}",
        f"upstream = {_toml_string(corpus.upstream)}",
        f"revision = {_toml_string(version.revision)}",
        f"revision_date = {_toml_string(version.revision_date)}",
        f"license = {_toml_string(corpus.license)}",
        f"license_evidence = {_toml_string(corpus.license_evidence)}",
        f"redistribution = {_toml_string(corpus.redistribution)}",
        f"retrieved_at = {_toml_string(retrieved_at)}",
        f"tool = {_toml_string('se-math-ops ' + __version__)}",
        f"files = {files}",
        f"bytes = {total_bytes}",
        "",
        "[archive]",
        f"url = {_toml_string(version.archive.url)}",
        f"format = {_toml_string(version.archive.format)}",
        f"strip_components = {version.archive.strip_components}",
    ]
    if observation is not None:
        lines += [
            f"observed_bytes = {observation.bytes}",
            f"observed_sha256 = {_toml_string(observation.sha256)}",
        ]
    lines += [
        f"note = {_toml_string(ARCHIVE_NOTE)}",
        "",
        "[pins]",
        f"path = {_toml_string(version.pins.path)}",
        f"sha256 = {_toml_string(_sha256_text(pins_text))}",
        "",
        "[checksums]",
        f"path = {_toml_string(checksums_relative)}",
        'format = "sha256sum"',
        f"sha256 = {_toml_string(_sha256_text(checksums_text))}",
    ]
    return "\n".join(lines) + "\n"


def read_manifest(path: Path) -> dict:
    """Read an acquisition manifest."""
    with path.open("rb") as handle:
        return tomllib.load(handle)


def acquire(
    layout: Layout,
    corpus: Corpus,
    version: CorpusVersion,
    *,
    fetcher: Fetcher = http_fetcher,
    max_bytes: int = DEFAULT_MAX_BYTES,
    now: Callable[[], datetime] = lambda: datetime.now(UTC),
) -> tuple[list[str], Path]:
    """Acquire a corpus version and write or confirm its manifest.

    Args:
        layout: Repository layout.
        corpus: Registered corpus.
        version: Pinned version to acquire.
        fetcher: Byte stream provider (injectable for tests).
        max_bytes: Budget; refuse to download more than this many bytes.
        now: Clock (injectable for tests).

    Returns:
        Human-readable log lines and the manifest path.

    Raises:
        AcquisitionError: On budget, integrity or manifest disagreement.
    """
    if version.archive is not None:
        return _acquire_archive(
            layout, corpus, version, fetcher=fetcher, max_bytes=max_bytes, now=now
        )
    log: list[str] = []
    planned = plan(layout, corpus, version)
    needed = [p for p in planned if not p.verified]
    unknown = [p for p in needed if p.spec.bytes is None]
    if unknown:
        names = ", ".join(p.spec.path for p in unknown)
        msg = f"Refusing to download files of unknown size: {names}"
        raise AcquisitionError(msg)
    to_download = sum(p.spec.bytes or 0 for p in needed)
    if to_download > max_bytes:
        msg = (
            f"Download of {to_download:,} bytes exceeds budget of {max_bytes:,} bytes."
        )
        raise AcquisitionError(msg)

    digests: dict[str, FileDigest] = {}
    for item in planned:
        if item.verified:
            log.append(f"present  {item.spec.path} (verified)")
            digests[item.spec.path] = digest_file(item.destination)
            continue
        if item.present:
            log.append(f"replace  {item.spec.path} (local bytes did not verify)")
        log.append(f"download {item.spec.path} ({item.spec.bytes:,} bytes)")
        digests[item.spec.path] = _download(item.spec, item.destination, fetcher)

    manifest_path = layout.manifest_path(corpus.id, version.id)
    if manifest_path.is_file():
        recorded = {
            f["path"]: f["sha256"] for f in read_manifest(manifest_path)["file"]
        }
        actual = {path: d.sha256 for path, d in digests.items()}
        if recorded != actual:
            msg = (
                f"Local bytes disagree with recorded manifest {manifest_path}. "
                "The manifest is not overwritten; investigate before proceeding."
            )
            raise AcquisitionError(msg)
        log.append(f"manifest {manifest_path} (confirmed, unchanged)")
    else:
        manifest_path.parent.mkdir(parents=True, exist_ok=True)
        retrieved_at = now().strftime("%Y-%m-%dT%H:%M:%SZ")
        manifest_path.write_text(
            render_manifest(corpus, version, digests, retrieved_at),
            encoding="utf-8",
            newline="\n",
        )
        log.append(f"manifest {manifest_path} (written)")
    return log, manifest_path


def _acquire_archive(
    layout: Layout,
    corpus: Corpus,
    version: CorpusVersion,
    *,
    fetcher: Fetcher,
    max_bytes: int,
    now: Callable[[], datetime],
) -> tuple[list[str], Path]:
    if version.archive is None or version.pins is None:
        msg = f"Version '{version.id}' is not archive-based."
        raise AcquisitionError(msg)
    log: list[str] = []
    planned = plan(layout, corpus, version)
    needed = {p.spec.path: p.spec for p in planned if not p.verified}
    destination_dir = layout.raw_dir(corpus.id, version.id)
    digests: dict[str, FileDigest] = {
        p.spec.path: digest_file(p.destination) for p in planned if p.verified
    }
    log.append(f"present  {len(digests):,} of {len(planned):,} pinned files (verified)")
    observation: ArchiveObservation | None = None
    if needed:
        archive_path = destination_dir.parent / f"{version.id}.archive.part"
        log.append(f"download {version.archive.url} (budget {max_bytes:,} bytes)")
        observation = _download_archive(
            version.archive.url, archive_path, fetcher, max_bytes
        )
        log.append(
            f"archive  {observation.bytes:,} bytes, sha256 {observation.sha256[:16]}…"
        )
        try:
            digests |= _extract(
                archive_path, version.archive.strip_components, needed, destination_dir
            )
        finally:
            archive_path.unlink(missing_ok=True)
        log.append(f"extract  {len(needed):,} files (each verified against its pin)")

    checksums_text = render_checksums(digests)
    checksums = checksums_path(layout, corpus.id, version.id)
    manifest_path = layout.manifest_path(corpus.id, version.id)
    if manifest_path.is_file():
        recorded = checksums.read_text(encoding="utf-8") if checksums.is_file() else ""
        if recorded != checksums_text:
            msg = (
                f"Local bytes disagree with recorded checksums {checksums}. "
                "The manifest is not overwritten; investigate before proceeding."
            )
            raise AcquisitionError(msg)
        log.append(f"manifest {manifest_path} (confirmed, unchanged)")
        return log, manifest_path
    pins_text = (layout.root / version.pins.path).read_text(encoding="utf-8")
    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    checksums.write_text(checksums_text, encoding="utf-8", newline="\n")
    manifest_path.write_text(
        render_archive_manifest(
            corpus,
            version,
            observation=observation,
            pins_text=pins_text,
            checksums_text=checksums_text,
            checksums_relative=checksums.relative_to(layout.root).as_posix(),
            files=len(digests),
            total_bytes=sum(d.bytes for d in digests.values()),
            retrieved_at=now().strftime("%Y-%m-%dT%H:%M:%SZ"),
        ),
        encoding="utf-8",
        newline="\n",
    )
    log.append(f"checksums {checksums} (written)")
    log.append(f"manifest {manifest_path} (written)")
    return log, manifest_path


def recorded_sha256(
    layout: Layout, corpus: Corpus, version: CorpusVersion
) -> dict[str, str] | None:
    """Return the SHA-256 digests recorded at first acquisition, if any."""
    manifest_path = layout.manifest_path(corpus.id, version.id)
    if not manifest_path.is_file():
        return None
    if version.archive is None:
        return {f["path"]: f["sha256"] for f in read_manifest(manifest_path)["file"]}
    checksums = checksums_path(layout, corpus.id, version.id)
    if not checksums.is_file():
        return None
    return parse_checksums(checksums.read_text(encoding="utf-8"))


def verify(layout: Layout, corpus: Corpus, version: CorpusVersion) -> list[str]:
    """Verify local bytes against the registry and the recorded manifest.

    Returns:
        A list of problems; empty when everything verifies.
    """
    problems: list[str] = []
    recorded = recorded_sha256(layout, corpus, version)
    if recorded is None:
        problems.append(
            f"missing manifest {layout.manifest_path(corpus.id, version.id)}"
        )
        recorded = {}
    for spec in expected_files(layout, version):
        path = layout.raw_dir(corpus.id, version.id) / spec.path
        if not path.is_file():
            problems.append(f"missing {path}")
            continue
        digest = digest_file(path)
        problems += [f"{spec.path}: {p}" for p in _matches_spec(digest, spec)]
        if recorded and recorded.get(spec.path) != digest.sha256:
            problems.append(f"{spec.path}: sha256 differs from manifest")
    return problems
