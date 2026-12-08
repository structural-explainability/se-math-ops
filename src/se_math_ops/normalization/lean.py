"""Source-level scanner for Lean 4 files.

This scanner reads Lean source as text. It does not elaborate, type-check
or run Lean, so it sees what the source writes, not what Lean generates:

- Imports, ``module`` headers, ``namespace``/``section``/``end`` scopes and
  declarations introduced by a keyword at the start of a line are found.
- Declarations produced by attributes or macros (for example
  ``@[to_additive]``, ``@[simps]``, ``alias``-generated names, structure
  projections) are not visible here. Counts are therefore lower bounds on
  what the elaborated library contains.
- Comments and string literals are blanked (replaced by spaces, newlines
  kept) before matching, so offsets and line numbers stay aligned with the
  original text.

The output preserves source evidence (file, line, verbatim name) and does
not classify mathematics.
"""

from bisect import bisect_right
from collections.abc import Iterator
from dataclasses import dataclass, field
import re

DECLARATION_KINDS = (
    "theorem",
    "lemma",
    "def",
    "abbrev",
    "instance",
    "structure",
    "class",
    "class inductive",
    "inductive",
    "coinductive",
    "axiom",
    "opaque",
    "example",
    "irreducible_def",
    "alias",
)
MODIFIERS = (
    "private",
    "protected",
    "noncomputable",
    "partial",
    "unsafe",
    "nonrec",
    "public",
    "meta",
    "scoped",
    "local",
)

_ATTRS = r"(?:@\[[^\]]*\]\s*)*"
_MODS = r"(?P<mods>(?:(?:" + "|".join(MODIFIERS) + r")\s+)*)"
_KINDS = (
    r"(?P<kind>class\s+inductive|"
    + "|".join(re.escape(k) for k in DECLARATION_KINDS if k != "class inductive")
    + r")\b"
)
_DECL = re.compile(
    r"^[ \t]*(?P<attrs>"
    + _ATTRS
    + r")"
    + _MODS
    + _KINDS
    # WHY: `instance (priority := 100) name` puts an option before the name.
    + r"[ \t]*(?:\([^)\n]*\)[ \t]*)?"
    + r"(?P<name>[^\s:({\[⟨]+)?",
    re.MULTILINE,
)
_SCOPE = re.compile(
    r"^[ \t]*(?:@\[[^\]\n]*\][ \t]*)?(?:(?:public|private|noncomputable)[ \t]+)*"
    r"(?P<scope>namespace|section|end|mutual)\b[ \t]*(?P<sname>[^\s]*)",
    re.MULTILINE,
)
_IMPORT = re.compile(
    r"^(?P<public>public[ \t]+)?(?P<meta>meta[ \t]+)?import[ \t]+(?P<mods>[^\n]+)",
    re.MULTILINE,
)
_MODULE = re.compile(r"^module\b", re.MULTILINE)
_DEPRECATED_MODULE = re.compile(r"^deprecated_module\b", re.MULTILINE)
_SORRY = re.compile(r"(?<![\w.'])(?:sorry|admit)(?![\w'])")
_CHAR = re.compile(r"'(?:\\.|[^\\'\n])'")
_NORMAL = re.compile(r"--|/-|\"|'")
_BLOCK = re.compile(r"/-|-/")
_STRING = re.compile(r'\\.|"', re.DOTALL)
_IDENT_CHAR = re.compile(r"[\w.'!?₀-₉ₐ-ₜᵢ-ᵪⱼ]")


class LeanScanError(ValueError):
    """Raised when a file cannot be scanned (for example an unclosed comment)."""


@dataclass(frozen=True)
class DocComment:
    """A documentation comment (``/-- ... -/`` or ``/-! ... -/``)."""

    kind: str  # "doc" (declaration) or "module"
    start: int
    end: int
    line: int
    text: str


@dataclass(frozen=True)
class Import:
    """One imported module."""

    module: str
    public: bool
    meta: bool


@dataclass(frozen=True)
class Declaration:
    """A declaration introduced by a keyword in the source text."""

    kind: str
    name: str | None  # fully qualified as written plus open namespaces
    short_name: str | None
    line: int
    modifiers: tuple[str, ...]
    attributes: str
    has_doc: bool


@dataclass
class LeanFile:
    """The scanned content of one Lean source file."""

    module: str
    path: str
    lines: int
    bytes: int
    header_comment: str
    uses_module_system: bool
    imports: list[Import] = field(default_factory=list)
    declarations: list[Declaration] = field(default_factory=list)
    module_docs: list[DocComment] = field(default_factory=list)
    doc_comments: int = 0
    sorry_count: int = 0
    deprecated_module: bool = False

    @property
    def title(self) -> str:
        """Return the first Markdown heading of the module documentation."""
        for doc in self.module_docs:
            for raw in doc.text.splitlines():
                line = raw.strip()
                if line.startswith("# "):
                    return line[2:].strip()
        return ""


def module_name(path: str) -> str:
    """Return the Lean module name of a source path (``A/B.lean`` -> ``A.B``)."""
    if not path.endswith(".lean"):
        msg = f"Not a Lean source path: {path}"
        raise LeanScanError(msg)
    return path[: -len(".lean")].replace("/", ".")


def _blank(chars: list[str], start: int, end: int) -> None:
    for i in range(start, end):
        if chars[i] != "\n":
            chars[i] = " "


def strip(text: str) -> tuple[str, list[DocComment], str]:
    """Blank comments and string literals, keeping offsets and newlines.

    Returns:
        The blanked code, the documentation comments found, and the text of
        the first plain block comment if the file begins with one (the
        conventional copyright header).

    Raises:
        LeanScanError: On an unterminated comment or string.
    """
    chars = list(text)
    docs: list[DocComment] = []
    header = ""
    pos = 0
    n = len(text)
    while pos < n:
        m = _NORMAL.search(text, pos)
        if m is None:
            break
        lexeme, start = m.group(), m.start()
        if lexeme == "--":
            end = text.find("\n", start)
            end = n if end == -1 else end
            _blank(chars, start, end)
            pos = end
        elif lexeme == "/-":
            kind = (
                "doc"
                if text.startswith("/--", start) and not text.startswith("/--/", start)
                else ("module" if text.startswith("/-!", start) else "plain")
            )
            depth, scan = 1, start + 2
            while depth:
                b = _BLOCK.search(text, scan)
                if b is None:
                    line = text.count("\n", 0, start) + 1
                    msg = f"line {line}: unterminated block comment"
                    raise LeanScanError(msg)
                depth += 1 if b.group() == "/-" else -1
                scan = b.end()
            end = scan
            if kind != "plain":
                body = text[start + 3 : end - 2]
                docs.append(
                    DocComment(kind, start, end, text.count("\n", 0, start) + 1, body)
                )
            elif not header and not text[:start].strip():
                header = text[start + 2 : end - 2]
            _blank(chars, start, end)
            pos = end
        elif lexeme == '"':
            scan = start + 1
            while True:
                s = _STRING.search(text, scan)
                if s is None:
                    line = text.count("\n", 0, start) + 1
                    msg = f"line {line}: unterminated string"
                    raise LeanScanError(msg)
                scan = s.end()
                if s.group() == '"':
                    break
            _blank(chars, start + 1, scan - 1)
            pos = scan
        else:  # "'"
            prev = text[start - 1] if start else " "
            c = _CHAR.match(text, start)
            if c and not _IDENT_CHAR.match(prev):
                _blank(chars, start + 1, c.end() - 1)
                pos = c.end()
            else:
                pos = start + 1
    return "".join(chars), docs, header


def _line_index(text: str) -> list[int]:
    starts = [0]
    starts += [m.end() for m in re.finditer("\n", text)]
    return starts


def _iter_events(code: str) -> Iterator[tuple[int, str, re.Match[str]]]:
    events = [(m.start(), "scope", m) for m in _SCOPE.finditer(code)]
    events += [(m.start(), "decl", m) for m in _DECL.finditer(code)]
    events.sort(key=lambda e: e[0])
    yield from events


def scan(path: str, text: str) -> LeanFile:
    """Scan one Lean 4 source file.

    Args:
        path: Repository-relative path (used for the module name).
        text: File contents.

    Raises:
        LeanScanError: If comments or strings are unterminated.
    """
    code, docs, header = strip(text)
    lines = _line_index(text)
    result = LeanFile(
        module=module_name(path),
        path=path,
        lines=text.count("\n") + (0 if text.endswith("\n") else 1),
        bytes=len(text.encode("utf-8")),
        header_comment=header,
        uses_module_system=bool(_MODULE.search(code)),
        module_docs=[d for d in docs if d.kind == "module"],
        doc_comments=sum(1 for d in docs if d.kind == "doc"),
        sorry_count=len(_SORRY.findall(code)),
        deprecated_module=bool(_DEPRECATED_MODULE.search(code)),
    )
    for m in _IMPORT.finditer(code):
        for word in m.group("mods").split():
            if word == "all":
                continue
            result.imports.append(
                Import(word, public=bool(m.group("public")), meta=bool(m.group("meta")))
            )

    doc_ends = [d.end for d in docs if d.kind == "doc"]
    namespaces: list[str | None] = []
    for start, kind, m in _iter_events(code):
        if kind == "scope":
            scope, name = m.group("scope"), m.group("sname")
            # WHY: Lean opens one scope per name component, so
            # `namespace A.B` ... `end B` leaves `A` open.
            components = name.split(".") if name else []
            if scope == "namespace":
                namespaces.extend(components)
            elif scope == "section":
                namespaces.extend([None] * max(1, len(components)))
            elif scope == "mutual":
                namespaces.append(None)
            else:
                for _ in range(max(1, len(components))):
                    if namespaces:
                        namespaces.pop()
            continue
        decl_kind = " ".join(m.group("kind").split())
        name = m.group("name")
        if name in {"where", ":=", "|"} or (name and name.startswith("⟨")):
            name = None
        full = None
        if name:
            if name.startswith("_root_."):
                full = name[len("_root_.") :]
            else:
                prefix = ".".join(ns for ns in namespaces if ns)
                full = f"{prefix}.{name}" if prefix else name
        i = bisect_right(doc_ends, start) - 1
        has_doc = i >= 0 and not text[doc_ends[i] : start].strip()
        attrs_start = m.start("attrs")
        if not has_doc and i >= 0 and m.group("attrs"):
            has_doc = not text[doc_ends[i] : attrs_start].strip()
        result.declarations.append(
            Declaration(
                kind=decl_kind,
                name=full,
                short_name=name,
                line=bisect_right(lines, m.start("kind")),
                modifiers=tuple(m.group("mods").split()),
                attributes=" ".join(m.group("attrs").split()),
                has_doc=has_doc,
            )
        )
    return result
