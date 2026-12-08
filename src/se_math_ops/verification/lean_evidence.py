"""Read Lean verification evidence without running Lean.

``lean/Invoke-MathlibVerification.ps1`` runs Mathlib's own tooling in a
Lean environment managed by elan, outside this Python environment, and
writes ``verification.json`` with logs and checksums beside it. This module
only reads that record: it checks that the manifest is consistent with
itself and with the files on disk, and summarizes it in words that keep the
tiers apart.

Tier A checks cached build artifacts. Only tier B replays declarations
through Lean's kernel, and only tier D uses an independent kernel. A
summary never describes a tier A result as kernel-checked.
"""

from dataclasses import dataclass, field
import hashlib
import json
from pathlib import Path
from typing import Any

SCHEMA = "se-math-ops/lean-verification/0.1.0"
TIER_NAMES = {
    "A": "artifact-check",
    "B": "kernel-replay",
    "C": "source-rebuild",
    "D": "independent-kernel",
}
TIER_MEANING = {
    "A": "cached build artifacts checked; proofs not re-checked by the kernel",
    "B": "declarations replayed through Lean's kernel (leanchecker --fresh)",
    "C": "library rebuilt from source without downloaded artifacts",
    "D": "environment checked by an independent kernel (nanoda)",
}
STEP_STATUSES = {"succeeded", "findings", "failed"}
TIER_STATUSES = {
    "not-selected",
    "succeeded",
    "completed-with-findings",
    "failed",
    "incomplete",
}
MANIFEST_NAME = "verification.json"


class EvidenceError(ValueError):
    """Raised when evidence cannot be read at all."""


@dataclass
class EvidenceSummary:
    """What a verification run records, and what is inconsistent in it."""

    run_id: str
    state: str
    lines: list[str] = field(default_factory=list)
    problems: list[str] = field(default_factory=list)

    @property
    def ok(self) -> bool:
        """Return True when the record is internally consistent."""
        return not self.problems


def load(run_dir: Path) -> dict[str, Any]:
    """Load ``verification.json`` from a run directory."""
    path = run_dir / MANIFEST_NAME
    if not path.is_file():
        msg = f"No {MANIFEST_NAME} in {run_dir}"
        raise EvidenceError(msg)
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except json.JSONDecodeError as exc:
        msg = f"{path}: not valid JSON ({exc})"
        raise EvidenceError(msg) from exc
    if not isinstance(data, dict):
        msg = f"{path}: expected a JSON object"
        raise EvidenceError(msg)
    return data


def _expected_tier_status(selected: bool, steps: list[dict], planned: int) -> str:
    if not selected:
        return "not-selected"
    statuses = [s.get("status") for s in steps]
    if "failed" in statuses:
        return "failed"
    if len(steps) < planned:
        return "incomplete"
    if "findings" in statuses:
        return "completed-with-findings"
    return "succeeded"


def check(manifest: dict[str, Any], run_dir: Path | None = None) -> list[str]:
    """Return inconsistencies in a manifest (empty when consistent).

    With ``run_dir``, also confirm every recorded file checksum.
    """
    problems: list[str] = []
    if manifest.get("schema") != SCHEMA:
        problems.append(f"schema is {manifest.get('schema')!r}, expected {SCHEMA}")
    tiers = {t.get("id"): t for t in manifest.get("tiers", [])}
    if set(tiers) != set(TIER_NAMES):
        problems.append(f"tiers listed: {sorted(tiers)}; expected A, B, C, D")
    selected = set(manifest.get("tiers_selected", []))
    steps = manifest.get("steps", [])
    by_tier: dict[str, list[dict]] = {}
    for step in steps:
        tier = step.get("tier")
        by_tier.setdefault(tier, []).append(step)
        if step.get("status") not in STEP_STATUSES:
            problems.append(
                f"step {step.get('id')}: unknown status {step.get('status')!r}"
            )
        if tier not in selected and tier != "setup":
            problems.append(f"step {step.get('id')} belongs to unselected tier {tier}")
    for tid, tier in tiers.items():
        if tid in TIER_NAMES and tier.get("name") != TIER_NAMES[tid]:
            problems.append(f"tier {tid} is named {tier.get('name')!r}")
        if bool(tier.get("selected")) != (tid in selected):
            problems.append(f"tier {tid}: selected flag disagrees with tiers_selected")
        if tier.get("status") not in TIER_STATUSES:
            problems.append(f"tier {tid}: unknown status {tier.get('status')!r}")
            continue
        expected = _expected_tier_status(
            tid in selected, by_tier.get(tid, []), len(tier.get("steps", []))
        )
        if tier.get("status") != expected:
            problems.append(
                f"tier {tid}: status {tier.get('status')!r}, steps imply {expected!r}"
            )
    b_ok = tiers.get("B", {}).get("status") == "succeeded"
    if bool(manifest.get("kernel_replayed")) != b_ok:
        problems.append("kernel_replayed disagrees with the tier B status")
    d_ok = tiers.get("D", {}).get("status") == "succeeded"
    if bool(manifest.get("independent_kernel_checked")) != d_ok:
        problems.append("independent_kernel_checked disagrees with the tier D status")
    if run_dir is not None:
        for rel, digest in manifest.get("files_sha256", {}).items():
            path = run_dir / rel
            if not path.is_file():
                problems.append(f"{rel}: listed but missing")
            elif hashlib.sha256(path.read_bytes()).hexdigest() != digest:
                problems.append(f"{rel}: checksum differs from the manifest")
    return problems


def summarize(manifest: dict[str, Any], run_dir: Path | None = None) -> EvidenceSummary:
    """Summarize a manifest in words that keep the tiers apart."""
    summary = EvidenceSummary(
        run_id=str(manifest.get("run_id", "")), state=str(manifest.get("state", ""))
    )
    corpus = manifest.get("corpus", {})
    summary.lines.append(
        f"Run {summary.run_id} ({summary.state}) of {corpus.get('id')} "
        f"{corpus.get('version')} at {str(corpus.get('revision', ''))[:12]}"
    )
    for tier in manifest.get("tiers", []):
        tid = tier.get("id")
        if not tier.get("selected"):
            continue
        summary.lines.append(
            f"Tier {tid} ({tier.get('name')}): {tier.get('status')}: "
            f"{TIER_MEANING.get(tid, '')}"
        )
    if manifest.get("kernel_replayed"):
        summary.lines.append("Kernel replay: performed and passed (tier B).")
    else:
        summary.lines.append(
            "Kernel replay: not performed or not passed; nothing in this run "
            "is kernel-checked."
        )
    if manifest.get("independent_kernel_checked"):
        summary.lines.append("Independent kernel: passed (tier D).")
    for label, audit in manifest.get("axioms", {}).items():
        # WHY: from audit schema 0.2.0 Lean's own function checks a sample
        # plus every flagged declaration; differences count over those.
        checked = audit.get("lean_api_checked")
        scope = (
            f"in {checked} declarations checked with Lean.collectAxioms"
            if checked is not None
            else "between recorded and recomputed axioms"
        )
        summary.lines.append(
            f"Axiom audit ({label}): {audit.get('declarations_audited')} declarations, "
            f"{audit.get('unexpected_axiom_count')} with axioms outside "
            f"{', '.join(audit.get('expected_axioms') or [])}; "
            f"{audit.get('recorded_recomputed_difference_count')} differences "
            f"{scope}."
        )
        for row in (audit.get("unexpected_axioms") or [])[:10]:
            summary.lines.append(
                f"  {row.get('name')}: {', '.join(row.get('unexpected', []))}"
            )
    summary.problems = check(manifest, run_dir)
    return summary


def find_runs(verification_root: Path) -> list[Path]:
    """Return run directories with a manifest, oldest first (run ids sort by time)."""
    if not verification_root.is_dir():
        return []
    return sorted(
        p for p in verification_root.iterdir() if (p / MANIFEST_NAME).is_file()
    )
