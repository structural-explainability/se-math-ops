"""Versioned corpus registry loaded from ``configs/corpora.toml``."""

from dataclasses import dataclass, field
from pathlib import Path
import tomllib

KNOWN_STATUSES = frozenset({"implemented", "planned"})
KNOWN_ROLES = frozenset({"source", "license", "documentation"})


class RegistryError(ValueError):
    """Raised when the corpus registry is malformed or a lookup fails."""


@dataclass(frozen=True)
class CorpusFile:
    """One file to acquire for a pinned corpus version."""

    path: str
    url: str
    role: str
    bytes: int | None = None
    git_blob_sha1: str | None = None


@dataclass(frozen=True)
class CorpusVersion:
    """A pinned upstream revision of a corpus."""

    id: str
    revision: str
    files: tuple[CorpusFile, ...]
    revision_date: str = ""
    branch: str = ""
    selected_on: str = ""
    selection_reason: str = ""

    @property
    def total_bytes(self) -> int | None:
        """Return the expected total size, or None if any size is unknown."""
        sizes = [f.bytes for f in self.files]
        if any(size is None for size in sizes):
            return None
        return sum(size for size in sizes if size is not None)


@dataclass(frozen=True)
class Corpus:
    """A registered mathematical corpus."""

    id: str
    title: str
    status: str
    representation: str
    upstream: str
    license: str
    license_evidence: str
    redistribution: str
    adapter: str = ""
    homepage: str = ""
    attribution_note: str = ""
    citation: str = ""
    versions: tuple[CorpusVersion, ...] = field(default_factory=tuple)

    def version(self, version_id: str | None = None) -> CorpusVersion:
        """Return a version by id, or the most recently registered version.

        Raises:
            RegistryError: If the corpus has no versions or the id is unknown.
        """
        if not self.versions:
            msg = f"Corpus '{self.id}' has no registered versions (status: {self.status})."
            raise RegistryError(msg)
        if version_id is None:
            return self.versions[-1]
        for version in self.versions:
            if version.id == version_id:
                return version
        known = ", ".join(v.id for v in self.versions)
        msg = f"Unknown version '{version_id}' for '{self.id}'. Known: {known}."
        raise RegistryError(msg)


@dataclass(frozen=True)
class Registry:
    """All registered corpora."""

    registry_version: str
    corpora: tuple[Corpus, ...]

    def get(self, corpus_id: str) -> Corpus:
        """Return a corpus by id.

        Raises:
            RegistryError: If the id is unknown.
        """
        for corpus in self.corpora:
            if corpus.id == corpus_id:
                return corpus
        known = ", ".join(c.id for c in self.corpora)
        msg = f"Unknown corpus '{corpus_id}'. Known: {known}."
        raise RegistryError(msg)


def _require(table: dict, key: str, where: str) -> str:
    value = table.get(key)
    if not isinstance(value, str) or not value:
        msg = f"{where}: missing or empty '{key}'."
        raise RegistryError(msg)
    return value


def _parse_file(table: dict, where: str) -> CorpusFile:
    role = _require(table, "role", where)
    if role not in KNOWN_ROLES:
        msg = f"{where}: unknown role '{role}'."
        raise RegistryError(msg)
    size = table.get("bytes")
    if size is not None and (not isinstance(size, int) or size < 0):
        msg = f"{where}: 'bytes' must be a non-negative integer."
        raise RegistryError(msg)
    return CorpusFile(
        path=_require(table, "path", where),
        url=_require(table, "url", where),
        role=role,
        bytes=size,
        git_blob_sha1=table.get("git_blob_sha1"),
    )


def _parse_version(table: dict, where: str) -> CorpusVersion:
    version_id = _require(table, "id", where)
    files_table = table.get("file", [])
    if not files_table:
        msg = f"{where} version '{version_id}': no files declared."
        raise RegistryError(msg)
    files = tuple(
        _parse_file(f, f"{where} version '{version_id}' file {i}")
        for i, f in enumerate(files_table)
    )
    paths = [f.path for f in files]
    if len(set(paths)) != len(paths):
        msg = f"{where} version '{version_id}': duplicate file paths."
        raise RegistryError(msg)
    return CorpusVersion(
        id=version_id,
        revision=_require(table, "revision", where),
        files=files,
        revision_date=table.get("revision_date", ""),
        branch=table.get("branch", ""),
        selected_on=table.get("selected_on", ""),
        selection_reason=table.get("selection_reason", ""),
    )


def parse_registry(data: dict) -> Registry:
    """Build a registry from parsed TOML data.

    Raises:
        RegistryError: If required fields are missing or inconsistent.
    """
    corpora: list[Corpus] = []
    seen: set[str] = set()
    for index, table in enumerate(data.get("corpus", [])):
        where = f"corpus[{index}]"
        corpus_id = _require(table, "id", where)
        where = f"corpus '{corpus_id}'"
        if corpus_id in seen:
            msg = f"{where}: duplicate id."
            raise RegistryError(msg)
        seen.add(corpus_id)
        status = _require(table, "status", where)
        if status not in KNOWN_STATUSES:
            msg = f"{where}: unknown status '{status}'."
            raise RegistryError(msg)
        versions = tuple(_parse_version(v, where) for v in table.get("version", []))
        if status == "implemented" and not versions:
            msg = f"{where}: implemented corpora must declare a version."
            raise RegistryError(msg)
        if status == "planned" and versions:
            msg = f"{where}: planned corpora must not declare versions until verified."
            raise RegistryError(msg)
        corpora.append(
            Corpus(
                id=corpus_id,
                title=_require(table, "title", where),
                status=status,
                representation=_require(table, "representation", where),
                upstream=_require(table, "upstream", where),
                license=_require(table, "license", where),
                license_evidence=_require(table, "license_evidence", where),
                redistribution=_require(table, "redistribution", where),
                adapter=table.get("adapter", ""),
                homepage=table.get("homepage", ""),
                attribution_note=table.get("attribution_note", ""),
                citation=table.get("citation", ""),
                versions=versions,
            )
        )
    return Registry(
        registry_version=str(data.get("registry_version", "")),
        corpora=tuple(corpora),
    )


def load_registry(path: Path) -> Registry:
    """Load and validate the corpus registry file."""
    with path.open("rb") as handle:
        return parse_registry(tomllib.load(handle))
