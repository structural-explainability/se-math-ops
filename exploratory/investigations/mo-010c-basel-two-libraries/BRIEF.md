# MO-010C — The Basel problem in two libraries

Human-requested first case of roadmap R-5, 2026-12-07.
Exploratory. Carried out by Claude at the user's request.

Euler's sum 1 + 1/4 + 1/9 + … = π²/6 is formalized in both pinned
libraries: `basel` in set.mm and `hasSum_zeta_two` in Mathlib. Both
libraries say so themselves. set.mm's comment calls `basel` "Metamath 100
proof #14", and Mathlib's `docs/100.yaml` lists `hasSum_zeta_two` as entry
14 of the same list of 100 theorems.

The investigation asks what the two formalizations share and where they
differ:

- the correspondence between the libraries, read from both sources: each
  list number that set.mm's comments name and Mathlib's list maps to a
  declaration;
- for each matched theorem, which other matched theorems its proof
  reaches in each library;
- for Basel, the approach each source states, the proof's own lemma
  family, and what each closure contains;
- for Leibniz's series for π (#26, added at the user's request), the steps
  each source names and whether the structure contains them;
- for #14 and #26, one shortest reference path to each listed theorem the
  proof reaches, in both libraries;
- which recorded references the sources' own text names (set.mm `~`
  citations; Mathlib docstrings and proof comments), across each library
  and along those paths;
- for each matched theorem, the part of the proof written for it (its
  lemma family or module) and the references by which that part leaves
  into the rest of the library;
- for e is transcendental (#67), the steps each source names, as for #26;
- other set.mm labels for the designated listed facts (restatements and
  relating citations), and the reach they add; the same search in Mathlib
  docstrings;
- who is credited across each matched proof's closure;
- four pairs where one listed theorem is a tool for another, in both
  libraries;
- two views: shoulders over time (credit dates across each closure) and
  the reach matrix;
- a view of each proof's own part and its boundary, both libraries side
  by side;
- the Basel and Leibniz witness paths drawn as strips by library area;
- section 12's four tool pairs drawn on one chart.

Scope:

- set.mm snapshot `2026-12-07-22572c1d`: distinct proof reference-table
  labels, as in MO-009;
- Mathlib snapshot `2026-12-07-6ab08a03`: type and value references from
  dependency run `20261208T002203Z`, which include what automation
  inserted;
- credit as each source records it (set.mm contribution notes, Mathlib
  list authors and module headers);
- the Python standard library plus the instrument's own theorem-list parser.

Earlier investigations and shared code are preserved as they are.
