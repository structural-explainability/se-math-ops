"""Parse Metamath databases into statement records.

The parser reads the Metamath language structurally: comments, scopes,
declarations and labeled statements. It records, for each labeled
statement, what the source itself says: its keyword, math string, the
preceding comment, active essential hypotheses, section location and,
for theorems, the labels its proof references.

It does NOT verify proofs. Proof checking belongs to established Metamath
verifiers (see ``configs/verifiers.toml``). Structural checks performed
here are reported separately by ``se_math_ops.verification.metamath``.

Section headers follow set.mm conventions (comment lines of repeated
``#``, ``#*``, ``=-`` or ``-.`` characters). Other databases may use none.
"""

from collections.abc import Iterator
from dataclasses import dataclass, field
import re

TOKEN = re.compile(r"\S+")
COMMENT_END = re.compile(r"(?<!\S)\$\)(?!\S)")
STATEMENT_END = re.compile(r"(?<!\S)\$\.(?!\S)")
PROOF_START = re.compile(r"(?<!\S)\$=(?!\S)")
INCLUDE_END = re.compile(r"(?<!\S)\$\](?!\S)")

# set.mm section header markers, outermost first.
HEADER_LEVELS: tuple[tuple[str, str], ...] = (
    ("part", "####"),
    ("chapter", "#*#*"),
    ("section", "=-=-"),
    ("subsection", "-.-."),
)

LABELED_KEYWORDS = frozenset({"$f", "$e", "$a", "$p"})
COMPRESSED_STEP = re.compile(r"[A-T]")


class MetamathSyntaxError(ValueError):
    """Raised when the database violates the Metamath language structure."""


@dataclass
class Statement:
    """One labeled Metamath statement, as written in the source."""

    label: str
    keyword: str  # "f", "e", "a" or "p"
    typecode: str
    math: str
    line: int
    scope_depth: int
    section: tuple[int, ...]
    comment: str = ""
    essential_hypotheses: tuple[str, ...] = ()
    proof_format: str = ""  # "compressed", "normal" or "" for non-theorems
    proof_references: tuple[str, ...] = ()
    proof_steps: int = 0
    proof_incomplete: bool = False


@dataclass
class Section:
    """A section header recognized from set.mm comment conventions."""

    index: int
    level: str
    depth: int
    title: str
    line: int
    parent: int | None


@dataclass
class Database:
    """The parsed structure of a Metamath database."""

    statements: list[Statement] = field(default_factory=list)
    sections: list[Section] = field(default_factory=list)
    constants: int = 0
    variables: int = 0
    disjoint_declarations: int = 0
    comments: int = 0
    max_scope_depth: int = 0
    includes: list[str] = field(default_factory=list)
    # Mandatory disjoint-variable pairs per assertion label: active `$d`
    # pairs whose variables both occur in the assertion or its essential
    # hypotheses. Kept apart from Statement so statement records keep their
    # established shape.
    disjoint: dict[str, tuple[tuple[str, str], ...]] = field(default_factory=dict)


def _header(comment: str) -> tuple[int, str, str] | None:
    """Return (depth, level, title) if a comment is a section header."""
    lines = [line.strip() for line in comment.strip().splitlines()]
    if len(lines) < 3:
        return None
    first = lines[0]
    for depth, (level, marker) in enumerate(HEADER_LEVELS):
        if first.startswith(marker) and set(first) <= set(marker):
            title_lines: list[str] = []
            for line in lines[1:]:
                if line.startswith(marker) and set(line) <= set(marker):
                    return depth, level, " ".join(title_lines).strip()
                title_lines.append(line)
            return None
    return None


class _LineIndex:
    """Map character offsets to 1-based line numbers."""

    def __init__(self, text: str) -> None:
        self._text = text
        self._offset = 0
        self._line = 1

    def line_at(self, offset: int) -> int:
        if offset < self._offset:  # pragma: no cover - parser moves forward only
            self._offset, self._line = 0, 1
        self._line += self._text.count("\n", self._offset, offset)
        self._offset = offset
        return self._line


def _parse_proof(tokens: list[str]) -> tuple[str, tuple[str, ...], int, bool]:
    """Return (format, referenced labels, step count, incomplete)."""
    if tokens and tokens[0] == "(":
        try:
            close = tokens.index(")")
        except ValueError as exc:
            msg = "Compressed proof is missing ')'."
            raise MetamathSyntaxError(msg) from exc
        labels = tuple(dict.fromkeys(tokens[1:close]))
        letters = "".join(tokens[close + 1 :])
        steps = len(COMPRESSED_STEP.findall(letters))
        return "compressed", labels, steps, "?" in letters
    labels = tuple(dict.fromkeys(t for t in tokens if t != "?"))
    return "normal", labels, len(tokens), "?" in tokens


def _end(
    pattern: re.Pattern[str], text: str, start: int, what: str, line: int
) -> re.Match[str]:
    match = pattern.search(text, start)
    if match is None:
        msg = f"Unterminated {what} beginning on line {line}."
        raise MetamathSyntaxError(msg)
    return match


def _mandatory_disjoint(
    math: list[str],
    hypotheses: list[list[str]],
    variable_names: set[str],
    scope_disjoint: list[list[tuple[str, ...]]],
) -> tuple[tuple[str, str], ...]:
    """Active `$d` pairs restricted to an assertion's mandatory variables."""
    mandatory = {t for t in math if t in variable_names}
    for hyp in hypotheses:
        mandatory.update(t for t in hyp if t in variable_names)
    pairs: set[tuple[str, str]] = set()
    for scope in scope_disjoint:
        for group in scope:
            present = sorted(v for v in set(group) if v in mandatory)
            for i, x in enumerate(present):
                for y in present[i + 1 :]:
                    pairs.add((x, y))
    return tuple(sorted(pairs))


def parse(text: str) -> Database:
    """Parse the text of a Metamath database.

    Args:
        text: Complete database source.

    Returns:
        The parsed database structure.

    Raises:
        MetamathSyntaxError: On structural violations (unterminated comments
            or statements, unbalanced scopes, unknown keywords).
    """
    db = Database()
    lines = _LineIndex(text)
    scope_hyps: list[list[str]] = [[]]
    scope_disjoint: list[list[tuple[str, ...]]] = [[]]
    variable_names: set[str] = set()
    hypothesis_math: dict[str, list[str]] = {}
    section_stack: list[int] = []  # indexes into db.sections
    last_comment = ""
    pending_label: tuple[str, int] | None = None
    pos = 0

    while (match := TOKEN.search(text, pos)) is not None:
        token = match.group()
        pos = match.end()
        line = lines.line_at(match.start())

        if token == "$(":
            end = _end(COMMENT_END, text, pos, "comment", line)
            comment = text[pos : end.start()]
            pos = end.end()
            db.comments += 1
            header = _header(comment)
            if header is not None:
                depth, level, title = header
                while section_stack and db.sections[section_stack[-1]].depth >= depth:
                    section_stack.pop()
                parent = section_stack[-1] if section_stack else None
                db.sections.append(
                    Section(len(db.sections), level, depth, title, line, parent)
                )
                section_stack.append(len(db.sections) - 1)
                last_comment = ""
            else:
                last_comment = comment
            continue

        if token == "$[":
            end = _end(INCLUDE_END, text, pos, "include", line)
            db.includes.append(text[pos : end.start()].strip())
            pos = end.end()
            continue

        if token == "${":
            scope_hyps.append([])
            scope_disjoint.append([])
            db.max_scope_depth = max(db.max_scope_depth, len(scope_hyps) - 1)
            continue

        if token == "$}":
            if len(scope_hyps) == 1:
                msg = f"Unmatched '$}}' on line {line}."
                raise MetamathSyntaxError(msg)
            scope_hyps.pop()
            scope_disjoint.pop()
            continue

        if token in {"$c", "$v", "$d"}:
            end = _end(STATEMENT_END, text, pos, token, line)
            symbols = text[pos : end.start()].split()
            count = len(symbols)
            if token == "$c":
                db.constants += count
            elif token == "$v":
                db.variables += count
                variable_names.update(symbols)
            else:
                db.disjoint_declarations += 1
                scope_disjoint[-1].append(tuple(symbols))
            pos = end.end()
            continue

        if token in LABELED_KEYWORDS:
            if pending_label is None:
                msg = f"Statement {token} without a label on line {line}."
                raise MetamathSyntaxError(msg)
            label, label_line = pending_label
            pending_label = None
            end = _end(STATEMENT_END, text, pos, f"statement '{label}'", label_line)
            body = text[pos : end.start()]
            pos = end.end()
            keyword = token[1]
            proof_tokens: list[str] = []
            if keyword == "p":
                split = PROOF_START.search(body)
                if split is None:
                    msg = f"Theorem '{label}' on line {label_line} has no '$='."
                    raise MetamathSyntaxError(msg)
                math_tokens = body[: split.start()].split()
                proof_tokens = body[split.end() :].split()
            else:
                math_tokens = body.split()
            if not math_tokens:
                msg = f"Statement '{label}' on line {label_line} has no typecode."
                raise MetamathSyntaxError(msg)
            statement = Statement(
                label=label,
                keyword=keyword,
                typecode=math_tokens[0],
                math=" ".join(math_tokens[1:]),
                line=label_line,
                scope_depth=len(scope_hyps) - 1,
                section=tuple(section_stack),
            )
            if keyword in {"a", "p"}:
                statement.comment = " ".join(last_comment.split())
                statement.essential_hypotheses = tuple(
                    hyp for scope in scope_hyps for hyp in scope
                )
            if keyword == "e":
                scope_hyps[-1].append(label)
                hypothesis_math[label] = math_tokens[1:]
            if keyword in {"a", "p"}:
                pairs = _mandatory_disjoint(
                    math_tokens[1:],
                    [hypothesis_math[h] for h in statement.essential_hypotheses],
                    variable_names,
                    scope_disjoint,
                )
                if pairs:
                    db.disjoint[label] = pairs
            if keyword == "p":
                fmt, refs, steps, incomplete = _parse_proof(proof_tokens)
                statement.proof_format = fmt
                statement.proof_references = refs
                statement.proof_steps = steps
                statement.proof_incomplete = incomplete
            db.statements.append(statement)
            if keyword in {"a", "p"}:
                last_comment = ""
            continue

        if token.startswith("$"):
            msg = f"Unknown keyword '{token}' on line {line}."
            raise MetamathSyntaxError(msg)

        if pending_label is not None:
            msg = f"Label '{pending_label[0]}' on line {pending_label[1]} is not followed by a statement keyword."
            raise MetamathSyntaxError(msg)
        pending_label = (token, line)

    if pending_label is not None:
        msg = f"Dangling label '{pending_label[0]}' at end of file."
        raise MetamathSyntaxError(msg)
    if len(scope_hyps) != 1:
        msg = f"{len(scope_hyps) - 1} scope(s) not closed at end of file."
        raise MetamathSyntaxError(msg)
    return db


def section_path(db: Database, statement: Statement) -> list[str]:
    """Return the titles of the sections enclosing a statement, outermost first."""
    return [db.sections[i].title for i in statement.section]


def iter_assertions(db: Database) -> Iterator[Statement]:
    """Yield axioms, definitions and theorems ($a and $p statements)."""
    return (s for s in db.statements if s.keyword in {"a", "p"})
