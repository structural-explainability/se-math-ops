"""Extract source-local attribution from Metamath statement comments.

set.mm comments carry several distinct kinds of attribution, which are
kept separate here because they mean different things:

- Credits: who contributed, revised or shortened the formal statement or
  its proof in this database, e.g. ``(Contributed by NM, 5-Aug-1993.)``.
  Names are recorded exactly as written (often initials such as ``NM``).
  Resolving them to persons is a separate, explicit step not done here.
- Bibliography tags: bracketed references such as ``[RussellWhitehead]``
  that point to historical or textbook sources. These indicate a documented
  antecedent, not derivation.
- Cross-references: ``~ label`` mentions of other statements in prose.
  These are editorial pointers, not proof dependencies.
- Usage flags: ``(New usage is discouraged.)`` and
  ``(Proof modification is discouraged.)``.
"""

from dataclasses import dataclass
from datetime import date
import re

CREDIT = re.compile(
    r"\((?P<role>[A-Z][A-Za-z ]*?) by (?P<names>[^()]+?), "
    r"(?P<day>\d{1,2})-(?P<month>[A-Z][a-z]{2})-(?P<year>\d{4})\.\)"
)
BIBLIOGRAPHY_TAG = re.compile(r"\[(?P<tag>[A-Z][A-Za-z0-9]*)\]")
CROSS_REFERENCE = re.compile(r"(?<!\S)~ (?P<label>[^\s~`]+)")
NAME_SPLIT = re.compile(r",? and |, ")

MONTHS = {
    name: number
    for number, name in enumerate(
        [
            "Jan",
            "Feb",
            "Mar",
            "Apr",
            "May",
            "Jun",
            "Jul",
            "Aug",
            "Sep",
            "Oct",
            "Nov",
            "Dec",
        ],
        start=1,
    )
}


@dataclass(frozen=True)
class Credit:
    """One attribution credit as written in the source."""

    role: str  # normalized lower-case, e.g. "contributed", "proof shortened"
    name: str  # source-local contributor identifier, verbatim
    date: str  # ISO date, or "" if the source date is invalid


@dataclass(frozen=True)
class Attribution:
    """All attribution evidence found in one statement comment."""

    credits: tuple[Credit, ...]
    bibliography_tags: tuple[str, ...]
    cross_references: tuple[str, ...]
    new_usage_discouraged: bool
    proof_modification_discouraged: bool


def _iso(day: str, month: str, year: str) -> str:
    number = MONTHS.get(month)
    if number is None:
        return ""
    try:
        return date(int(year), number, int(day)).isoformat()
    except ValueError:
        return ""


def parse_attribution(comment: str) -> Attribution:
    """Extract attribution evidence from a whitespace-normalized comment."""
    text = " ".join(comment.split())
    credits: list[Credit] = []
    for match in CREDIT.finditer(text):
        role = match.group("role").strip().lower()
        when = _iso(match.group("day"), match.group("month"), match.group("year"))
        for name in NAME_SPLIT.split(match.group("names")):
            name = name.strip()
            if name:
                credits.append(Credit(role=role, name=name, date=when))
    tags = tuple(dict.fromkeys(m.group("tag") for m in BIBLIOGRAPHY_TAG.finditer(text)))
    refs = tuple(
        dict.fromkeys(m.group("label") for m in CROSS_REFERENCE.finditer(text))
    )
    return Attribution(
        credits=tuple(credits),
        bibliography_tags=tags,
        cross_references=refs,
        new_usage_discouraged="(New usage is discouraged.)" in text,
        proof_modification_discouraged="(Proof modification is discouraged.)" in text,
    )
