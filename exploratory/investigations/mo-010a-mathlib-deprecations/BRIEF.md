# MO-010A — Mathlib deprecations as documented renames

Human-requested follow-up to MO-009D (roadmap R-1), 2026-12-07.
Exploratory. Carried out by Claude at the user's request.

Mathlib documents its own renames. A deprecated declaration carries the
date of the change and, usually, the name that replaces it. Each one is a
documented statement of identity across a transformation: the old name and
the new one denote the same result, or a replacing one.

The investigation collects these from the pinned snapshot
(`2026-12-07-6ab08a03`) and calibrates the dependency records against them:
for each deprecated `alias`, does the elaborated old name refer to the
documented new one?

Scope:

- source text of `@[deprecated]` attributes and `alias` lines, quoted;
- namespaces as resolved by the source scanner;
- dependency records from the kernel-replayed artifacts
  (verification run `20261207T214500Z`);
- module header authors as credit, labelled as such, since Mathlib's
  source records no author for a deprecation;
- standard library only.

Earlier investigations and shared code are preserved as they are.
