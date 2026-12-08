"""Source-local attribution in Lean libraries (Mathlib conventions).

Mathlib files begin with a header such as::

    /-
    Copyright (c) 2014 Jeremy Avigad. All rights reserved.
    Released under Apache 2.0 license as described in the file LICENSE.
    Authors: Jeremy Avigad, Leonardo de Moura
    -/

Module documentation cites works by BibTeX key, for example
``[N. Bourbaki, *General Topology*][bourbaki1966]``, resolved against
``docs/references.bib``. ``docs/100.yaml`` and ``docs/1000.yaml`` record
formalizations of well-known theorems with their authors; ``1000.yaml``
keys entries by Wikidata identifiers.

Names are recorded exactly as written. Nothing here resolves names to
persons or judges contribution size.
"""

from dataclasses import dataclass, field
import re

_COPYRIGHT = re.compile(
    r"Copyright\s*\(c\)\s*(?P<years>\d{4}(?:\s*[-–,]\s*\d{4})*)\s*(?P<holders>.*?)\.?\s*"
    r"(?:All rights reserved\.?|$)",
    re.IGNORECASE | re.MULTILINE,
)
_AUTHORS = re.compile(r"^\s*Authors?\s*:\s*(?P<names>.*)$", re.MULTILINE)
_LICENSE = re.compile(r"^\s*Released under (?P<license>.+?) license", re.MULTILINE)
_SPLIT = re.compile(r",\s*and\s+|\s+and\s+|,\s*|;\s*|\s+&\s+")
_BIB_ENTRY = re.compile(r"^@(?P<type>\w+)\s*\{\s*(?P<key>[^,\s]+)\s*,", re.MULTILINE)
_REF_LINK = re.compile(r"\]\[(?P<key>[^\[\]\s]{1,80})\]")
_BRACKET = re.compile(r"\[(?P<key>[^\[\]\s]{2,80})\]")


@dataclass(frozen=True)
class Header:
    """Attribution stated in a file's header comment."""

    copyright_years: tuple[int, ...] = ()
    copyright_holders: tuple[str, ...] = ()
    authors: tuple[str, ...] = ()
    license: str = ""

    @property
    def first_year(self) -> int | None:
        """Return the earliest copyright year, if stated."""
        return min(self.copyright_years) if self.copyright_years else None


def split_names(text: str) -> tuple[str, ...]:
    """Split a list of names on commas, semicolons, '&' and 'and'.

    Other text (for example "based on code by ...") is kept verbatim.
    """
    names = []
    for raw in _SPLIT.split(text.strip().rstrip(".")):
        name = " ".join(raw.split()).strip(" .")
        if name:
            names.append(name)
    return tuple(names)


def parse_header(comment: str) -> Header:
    """Parse a copyright header comment.

    An ``Authors:`` field may continue on following indented lines until a
    blank line or the end of the comment.
    """
    years: list[int] = []
    holders: list[str] = []
    for m in _COPYRIGHT.finditer(comment):
        span = m.group("years")
        bounds = [int(y) for y in re.findall(r"\d{4}", span)]
        years += bounds
        holders += split_names(m.group("holders"))
    authors: tuple[str, ...] = ()
    m = _AUTHORS.search(comment)
    if m:
        tail = [m.group("names")]
        for line in comment[m.end() :].splitlines()[1:]:
            if not line.strip() or re.match(r"^\s*\w[\w ]*:", line):
                break
            tail.append(line)
        authors = split_names(" ".join(tail))
    license_match = _LICENSE.search(comment)
    return Header(
        copyright_years=tuple(sorted(set(years))),
        copyright_holders=tuple(dict.fromkeys(holders)),
        authors=tuple(dict.fromkeys(authors)),
        license=license_match.group("license") if license_match else "",
    )


@dataclass(frozen=True)
class BibEntry:
    """A bibliography entry, reduced to identifying fields."""

    key: str
    entry_type: str
    title: str
    author: str
    year: str


def _field(body: str, name: str) -> str:
    m = re.search(rf"(?im)^\s*{name}\s*=\s*", body)
    if not m:
        return ""
    i = m.end()
    if i < len(body) and body[i] in "{\"":
        opener = body[i]
        closer = "}" if opener == "{" else '"'
        depth, j = 0, i
        while j < len(body):
            c = body[j]
            if opener == "{" and c == "{":
                depth += 1
            elif c == closer:
                if opener == '"' and j > i:
                    break
                if opener == "{":
                    depth -= 1
                    if depth == 0:
                        break
            j += 1
        value = body[i + 1 : j]
    else:
        bare = re.match(r"[^,\n]*", body[i:])
        value = bare.group() if bare else ""
    return " ".join(value.replace("{", "").replace("}", "").split())


def parse_bibliography(text: str) -> dict[str, BibEntry]:
    """Parse BibTeX text into entries keyed by citation key."""
    matches = list(_BIB_ENTRY.finditer(text))
    entries: dict[str, BibEntry] = {}
    for i, m in enumerate(matches):
        body = text[
            m.end() : matches[i + 1].start() if i + 1 < len(matches) else len(text)
        ]
        entry_type = m.group("type").lower()
        if entry_type in {"comment", "string", "preamble"}:
            continue
        entries[m.group("key")] = BibEntry(
            key=m.group("key"),
            entry_type=entry_type,
            title=_field(body, "title"),
            author=_field(body, "author"),
            year=_field(body, "year"),
        )
    return entries


def citations(doc_text: str, known_keys: set[str]) -> tuple[set[str], set[str]]:
    """Find citation keys in documentation text.

    Returns:
        Keys that resolve to the bibliography, and ``][key]``-style
        reference links that do not.
    """
    resolved: set[str] = set()
    unresolved: set[str] = set()
    for m in _REF_LINK.finditer(doc_text):
        key = m.group("key")
        if key in known_keys:
            resolved.add(key)
        elif len(key) > 1:
            # WHY: single letters are notation such as R[X][Y], not citations.
            unresolved.add(key)
    for m in _BRACKET.finditer(doc_text):
        key = m.group("key")
        if key in known_keys:
            resolved.add(key)
    return resolved, unresolved


@dataclass
class TheoremEntry:
    """One entry of a theorem list such as ``docs/100.yaml``."""

    key: str
    title: str = ""
    decls: list[str] = field(default_factory=list)
    authors: str = ""
    date: str = ""
    has_external_link: bool = False


def _clean(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "'\"":
        value = value[1:-1]
    return value


def parse_theorem_list(text: str) -> list[TheoremEntry]:
    """Parse Mathlib's theorem-list YAML (a small, fixed subset of YAML).

    Supports top-level keys, ``key: value`` fields, ``decls:`` followed by
    ``- name`` items, and nested mappings (recorded only as presence).
    """
    entries: list[TheoremEntry] = []
    current: TheoremEntry | None = None
    in_decls = False
    for raw in text.splitlines():
        line = raw.split(" #", 1)[0].rstrip()
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        indent = len(line) - len(line.lstrip())
        stripped = line.strip()
        if indent == 0 and stripped.endswith(":"):
            current = TheoremEntry(key=_clean(stripped[:-1]))
            entries.append(current)
            in_decls = False
            continue
        if current is None:
            continue
        if stripped.startswith("- ") and in_decls:
            current.decls.append(_clean(stripped[2:]))
            continue
        name, sep, value = stripped.partition(":")
        if not sep:
            continue
        name = name.strip()
        value = _clean(value)
        if indent > 2 and name not in {"title", "decl", "decls", "authors", "date"}:
            continue
        in_decls = name == "decls" and not value
        if name == "title":
            current.title = value
        elif name == "decl" and value:
            current.decls.append(value)
        elif name == "authors":
            current.authors = value
        elif name == "date":
            current.date = value
        elif name in {"links", "url"}:
            current.has_external_link = True
    return entries
