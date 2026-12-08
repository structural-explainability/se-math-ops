"""SE Math Ops: an open research project on mathematical knowledge.

Explore the structural and compositional organization of mathematical
knowledge while preserving scholarly attribution.
"""

try:
    from se_math_ops._version import __version__
except ImportError:  # pragma: no cover - only when not built or installed
    __version__ = "0.0.0+unknown"

__all__ = ["__version__"]
