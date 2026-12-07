"""Structural validation of a parsed Metamath database.

These checks confirm that the parsed records are internally consistent
enough to support inventory and exploration. They are not proof checking:
a database can pass every check here and still contain an invalid proof.
"""

from dataclasses import dataclass, field

from se_math_ops.normalization.metamath import Database

NOT_CHECKED = (
    "Proof correctness (substitution, disjoint-variable restrictions and "
    "unification) is not checked. Use an established Metamath verifier."
)


@dataclass
class ValidationReport:
    """Outcome of structural validation."""

    checks: dict[str, int] = field(default_factory=dict)
    errors: list[str] = field(default_factory=list)
    warnings: list[str] = field(default_factory=list)
    not_checked: str = NOT_CHECKED

    @property
    def ok(self) -> bool:
        """Return True when no structural errors were found."""
        return not self.errors

    def as_dict(self) -> dict:
        """Return a JSON-serializable representation."""
        return {
            "ok": self.ok,
            "checks": self.checks,
            "errors": self.errors,
            "warnings": self.warnings,
            "not_checked": self.not_checked,
        }


def validate(db: Database, *, max_messages: int = 50) -> ValidationReport:
    """Run structural checks over a parsed database."""
    report = ValidationReport()
    seen: set[str] = set()
    duplicates = 0
    forward_or_unknown = 0
    incomplete = 0
    references = 0

    def error(message: str) -> None:
        if len(report.errors) < max_messages:
            report.errors.append(message)

    for statement in db.statements:
        if statement.label in seen:
            duplicates += 1
            error(f"duplicate label '{statement.label}' (line {statement.line})")
        if statement.keyword == "p":
            if statement.proof_incomplete:
                incomplete += 1
                if len(report.warnings) < max_messages:
                    report.warnings.append(
                        f"incomplete proof '{statement.label}' (line {statement.line})"
                    )
            for ref in statement.proof_references:
                references += 1
                if ref not in seen:
                    forward_or_unknown += 1
                    error(
                        f"'{statement.label}' (line {statement.line}) references "
                        f"'{ref}' which is not defined earlier"
                    )
        seen.add(statement.label)

    report.checks = {
        "labeled_statements": len(db.statements),
        "unique_labels": len(seen),
        "duplicate_labels": duplicates,
        "proof_references_checked": references,
        "references_not_defined_earlier": forward_or_unknown,
        "incomplete_proofs": incomplete,
        "sections": len(db.sections),
    }
    return report
