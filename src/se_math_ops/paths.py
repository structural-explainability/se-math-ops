"""Repository-relative locations used by the research instrument."""

from dataclasses import dataclass
from pathlib import Path

REGISTRY_RELATIVE = Path("configs") / "corpora.toml"


class RootNotFoundError(RuntimeError):
    """Raised when no research repository root can be located."""


def find_root(start: Path | None = None) -> Path:
    """Return the nearest ancestor directory containing the corpus registry.

    Args:
        start: Directory to begin searching from. Defaults to the current directory.

    Returns:
        The repository root.

    Raises:
        RootNotFoundError: If no ancestor contains ``configs/corpora.toml``.
    """
    here = (start or Path.cwd()).resolve()
    for candidate in (here, *here.parents):
        if (candidate / REGISTRY_RELATIVE).is_file():
            return candidate
    msg = f"No {REGISTRY_RELATIVE.as_posix()} found in {here} or its parents."
    raise RootNotFoundError(msg)


@dataclass(frozen=True)
class Layout:
    """Locations of corpus data within a research repository root."""

    root: Path

    @property
    def registry(self) -> Path:
        """Return the corpus registry path."""
        return self.root / REGISTRY_RELATIVE

    def raw_dir(self, corpus_id: str, version_id: str) -> Path:
        """Return the directory holding original acquired bytes."""
        return self.root / "corpus" / "raw" / corpus_id / version_id

    def derived_dir(self, corpus_id: str, version_id: str) -> Path:
        """Return the directory holding generated analytical artifacts."""
        return self.root / "corpus" / "derived" / corpus_id / version_id

    def manifest_path(self, corpus_id: str, version_id: str) -> Path:
        """Return the tracked acquisition manifest path."""
        return (
            self.root
            / "corpus"
            / "manifests"
            / corpus_id
            / f"{version_id}.acquisition.toml"
        )

    def explore_dir(self, corpus_id: str) -> Path:
        """Return the documentation directory for a corpus observatory view."""
        short = corpus_id.split("-", 1)[0]
        return self.root / "docs" / "en" / "explore" / short
