# MO-010E — Comparison of the two assessments

2026-12-23. Written after the second assessment and **before any dependency
reach was computed**. The final brief, both classifications, and Reader 1's
supplement are unchanged. This file adds to them.

Written by Claude, who is Reader 1 and not a neutral judge of the
disagreements.

## Summary

- All 91 responses are valid. The instructions and candidates came back
  unchanged.
- The readers agree on every declaration in I1 to I3 except 29. In each case
  Reader 2 includes more, or includes it sooner. Reader 1 includes nothing
  that Reader 2 leaves out.
- **27 of the 29 rest on two changes of object.**
- **Rule C** (12 declarations) meets the brief's definition. Reader 1 missed
  it.
- **Rule D** (15 declarations) runs in the other direction from the brief's
  definition. The reader's instructions were ambiguous on this point.
- With rule D set aside, the two readers' families for the infinitude of
  primes are identical at I3.

## Intake

| File                       | SHA-256                                                            | Status                    |
| -------------------------- | ------------------------------------------------------------------ | ------------------------- |
| `reader-2/INSTRUCTIONS.md` | `d14202d89ca094191319fb6400ec30c106c2746f26fb7a037ec239e47afb3931` | equals the brief's record |
| `reader-2/CANDIDATES.md`   | `333cdd3bf836f8e7dd5fbdc535e9d308e789635cad23a7099241c9d15dd96cfb` | equals the brief's record |
| `reader-2/RESPONSES.csv`   | `2873132c588dcd7ebf9f3f756851e4bd0cc514fd046c62f180da6033d6415719` | stored as returned        |
| `reader-2/NOTES.md`        | `890875715e2ea50311e8631c0e4cb547c8870955501a2c599870f8967ad31fab` | stored as returned        |
| `reader-2/prompt.txt`      | `2c68e2fdf21e12bfa6c8dd576a69f187457a2db846c54a3fb9d42cd55881f810` | the opening prompt        |

`compare.py` checks the 91 IDs, names and order, the permitted answers, the
use of `not needed`, the relationship values, and the presence of evidence,
confidence and a described change. It finds no departures. It reads the
stored records only.

## The reader's own statements

Kept in full in `reader-2/NOTES.md`. In short:

- **Reader**: OpenAI Codex (GPT-6), as it describes itself, with no prior
  knowledge of the project. It opened no links and used no proof assistant.
- **Conventions**: a claim that the primes are infinite counts as naming the
  theorem; unboundedness alone does not. Definitions local to a library are
  expanded when comparing statements.
- **Changes of object**: rules may depend on the given bounds, points and
  target, and may be a family of rules, one for each target.
- **Rules**: D, C and B, described below.
- **Uncertainty**: 22 rows hold at least one `unsure`. It marks an obstacle
  without a proof that every change fails. Confidence is `medium` on 69 rows
  and `high` on 10.
- **Limits**: "mathematical judgments, not formal proof checks".

The reader raised two doubts about the packet: whether families of changes,
and adding a second function, are allowed.

## Agreement

The four reference rows are left out, so 87 are compared. The last two rows
of the table combine same-object and changed-object links.

| Question                       | Primes, set.mm (14) | Primes, Mathlib (18) | IVT, set.mm (12) | IVT, Mathlib (43) |
| ------------------------------ | ------------------: | -------------------: | ---------------: | ----------------: |
| Restatement                    |                  12 |                   18 |               12 |                43 |
| Library presents as a form     |                  12 |                   18 |               12 |                43 |
| Same object, to reference      |                  13 |                   18 |               11 |                39 |
| Same object, from reference    |                  14 |                   17 |               11 |                43 |
| Changed object, to reference   |                  13 |                   18 |               10 |                14 |
| Changed object, from reference |                   7 |                    5 |                8 |                26 |
| Either kind, to reference      |                  13 |                   18 |               11 |                14 |
| Either kind, from reference    |                   7 |                    5 |                8 |                26 |
| Relationship, exact            |                   8 |                   10 |                9 |                22 |
| Relationship, overlapping      |                  13 |                   18 |               11 |                31 |

Agreement is high on what libraries say and on same-object links. It is low
on changed-object links, for both theorems.

### Families

Members added at each step, as answered:

| Theorem and library | Reader |  I1 |  I2 | I3-same | I3 further |  I4 |
| ------------------- | ------ | --: | --: | ------: | ---------: | --: |
| Primes, set.mm      | 1      |   1 |   2 |       5 |          0 |   5 |
| Primes, set.mm      | 2      |   1 |   4 |       3 |          4 |   2 |
| Primes, Mathlib     | 1      |   1 |   2 |       1 |          0 |  12 |
| Primes, Mathlib     | 2      |   1 |   2 |       1 |         11 |   1 |
| IVT, set.mm         | 1      |   1 |   4 |       0 |          1 |   2 |
| IVT, set.mm         | 2      |   1 |   4 |       0 |          1 |   2 |
| IVT, Mathlib        | 1      |   1 |   9 |       3 |          3 |  12 |
| IVT, Mathlib        | 2      |   1 |   9 |       3 |         15 |  12 |

Differences in membership:

- **I2**: `prminf` and `prminf2` are held by Reader 2 only. Both enter
  Reader 1's family at I3.
- **I3**: 15 declarations by rule D and 12 by rule C are held by Reader 2
  only.
- **I3-same**: the members are identical.

## Disagreements by cause

57 of the 87 rows differ on at least one of the first six questions. Each
has a main cause, and some a second, in `disagreements.csv`. Reader 1 assigned
the causes.

| Main cause                     | Rows | Which                                                                                     | Effect on I1 to I3 |
| ------------------------------ | ---: | ----------------------------------------------------------------------------------------- | ------------------ |
| Admissible transformations     |   28 | Rule D (16), rule C (12)                                                                  | 27 rows enter I3   |
| Interpretation of instructions |   23 | Connected spaces (17), `infpn`, `prminf`, `prminf2`, `infpnlem1`, `evthicc2`, `signsply0` | 2 rows enter I2    |
| Mathematical judgment          |    6 | Trivially true statements (2), `no` against `unsure` (4)                                  | none               |
| Missing information            |    0 | See below                                                                                 | none               |

**Connected spaces.** Both readers know that a general form gives the
reference because intervals are connected. Reader 1 counted that as a
substantial theorem. Reader 2 proved it in a few lines and allowed it. In the
other direction Reader 1 answered `no` and Reader 2 `unsure`. Reader 1 gave no
proof of impossibility, so `unsure` is the better supported answer.

**Naming the theorem.** The library writes "There are an infinite number of
primes". Reader 2 takes this as naming the theorem. Reader 1 wanted the
theorem's name or a reference to it.

**Trivially true statements.** `Nat.exists_prime_lt_and_le_two_mul_succ` and
`ivthlem1` hold for every object, so anything gives them. Reader 1 missed
this. Reader 2 is right.

**Missing information.** Reader 2 noted that the packet omits some
surrounding declarations, and stated the reading it used for `ivthALT`. The
readers agree on that row. No disagreement was traced to an omission.

## Changes of object

### Rule C: restrict and clip

Restrict the function to [a, b], and cut its values off below f(a) and above
f(b). The new function has the limits that results such as
`Continuous.surjective` require, so the result applies. Values strictly
between f(a) and f(b) are not altered.

- It follows the brief's direction: the candidate, applied to the changed
  function, gives the reference for the original.
- It is explicit, does not consult whether either statement holds, and keeps
  continuity.
- `changed_objects.lean` proves the limits, the conclusion for an arbitrary
  function, and continuity, for the increasing surjective form. The other 11
  forms use the same rule with one end fixed or the order reversed. They were
  not checked in Lean.

Reader 1 answered `no`, having considered only extending the function beyond
the interval. That reasoning was incomplete.

The change is broader than Reader 1 expected: it replaces the domain and the
range by new ordered spaces. It works because Mathlib states these results for
such spaces in general. The same results stated for real numbers only would
need another argument.

### Rule D: fill downward

Replace a set S by D(S), all positive integers up to some member of S. If S is
infinite, D(S) is **all** positive integers. These satisfy Dirichlet's
theorem, Bertrand's postulate and the divergence of reciprocals.

The direction matters. Write Φ for the reference and Ψ for the candidate.

| Reading                        | A link by T means  | Rule D                                              |
| ------------------------------ | ------------------ | --------------------------------------------------- |
| The brief's definition         | Φ(T(X)) gives Ψ(X) | says no more than the same-object link, which fails |
| Reader 2, for `from_reference` | Φ(X) gives Ψ(T(X)) | holds for every Ψ true of the positive integers     |

Both statements in the last column are proved in `changed_objects.lean`.

The instructions defined one direction in full and the other as "the
reverse". That can mean exchanging the two statements, as the brief does, or
turning the implication around, as Reader 2 did. The example did not help. A
transpose undoes itself, so both readings agree for it.

Reader 2 did not make a mathematical error, and noticed the oddity: the rule
"explains why a changed reverse link can coexist with a strictly stronger
distribution assertion". The defect is in the instructions, which Reader 1
wrote.

Under Reader 2's reading the link carries little information, because every
infinite set becomes the same set. It joins the infinitude of primes to any
statement true of all positive integers.

### Rule B: segments between points

For each target value, choose two points whose values lie on either side, and
apply the reference between them. It follows the brief's direction. **Both
readers used it.** The choice depends on the target, so it is a family of
changes, not one. The brief says "one explicit rule" and does not say whether
a family is allowed.

### Adding a second function

For the forms about two functions, Reader 2 adds a constant function. This
changes the kind of object, from one function to a pair. It affects no
primary family, since the other direction is `unsure`.

### An encoding that neither reader used

The brief's conditions leave a further gap, found while checking rule D. For
any statement "for every number m, ψ(m)" about a set S, take the numbers up to
which ψ has held so far. That set is infinite exactly when the statement is
true.

So "infinite" can be linked, in the brief's own direction, to every
statement of that form. The rule consults only finite stretches, but its
result encodes the truth of the whole. Whether condition 2 excludes it is
unclear. If it does not, I3 would take in nearly everything in I4 for this
theorem. Reader 2 set such encodings aside, in the direction toward the
reference, as artificial. No family here depends on one.

## Observations on method

These came after the design. They are not part of the brief and change no
prediction.

1. **Same-object links were reproducible here; changed-object links were
   not.** The readers' I3-same additions differ only by two declarations that
   Reader 2 places in I2, and the resulting families are identical.
2. **The direction of a change must be written out.** An example that undoes
   itself hides the question.
3. **A link should not be available to everything.** Under Reader 2's reading
   of rule D, one rule links the reference to any true statement about the
   positive integers.
4. **The three conditions are necessary but not sufficient.** They do not
   clearly exclude encodings, and do not address families of rules or changes
   in the kind of object.
5. **Interderivability by a changed object depends on how generally a library
   states its results**, as rule C shows. It is not a property of the
   mathematics alone.
6. **The second reader improved the analysis.** It found a valid
   transformation that Reader 1 missed, and gave better supported answers for
   connected spaces.

## Open decision before reach is computed

The brief says two things that now pull apart: each reader's families follow
their own answers, and I3 uses links in the stated direction. The 15
declarations under rule D meet the first and not the second.

| Option                        | Reader 2's I3                | For                                   | Against                                                            |
| ----------------------------- | ---------------------------- | ------------------------------------- | ------------------------------------------------------------------ |
| **A. As answered**            | includes the 15              | follows the brief on readers' answers | counts Dirichlet and Bertrand as forms of the infinitude of primes |
| **B. Definition applied**     | leaves them out              | follows the brief on what I3 means    | sets aside answers that followed ambiguous instructions            |
| **C. Both, named in advance** | A as registered, B beside it | hides nothing; shows what rests on D  | a longer report                                                    |

Reader 1 recommends C. The choice should be made before reach is known.

Rule C needs no such decision. Those answers stand for Reader 2, and Reader
1's original answers stay as they are. If the user wishes, a third, dated
record can hold Reader 1's reconsidered view. With rule D set aside, accepting
rule C there would make the two readers' I3 families identical in all four
cases.

If option A is reported, the overlap rule matters. Under it, Reader 2's
family for #11 holds forms of #48 and #81. The brief removes a source's own
forms when that source is studied, and keeps the other's.

Under the wide bound, `unsure` answers add a further 17 declarations to I3,
12 of them forms for connected spaces.

## Limits

- Two AI readers. Their agreement is not human validation.
- Reader 2's isolation is as reported by the reader and its prompt. It was
  not independently checked.
- Causes were assigned by Reader 1 after seeing both records.
- The Lean file checks the two rules, not each of the 27 declarations.

## Records

| File                   | SHA-256                                                            |
| ---------------------- | ------------------------------------------------------------------ |
| `compare.py`           | `04d9eb6b2a5cb356e51edf44f189164f14aa2bca30e2ff8b2e9c14cb60ef4ca8` |
| `changed_objects.lean` | `bcee741b0d03a358b8c16a3d2022f5d7445dd34ef82924e6d64f26c78b21b376` |
| `disagreements.csv`    | `3c46c340f4598b16082c3096539e461db0d952c14ec624ea7a21a09efef29d1e` |
| `BRIEF.md` (unchanged) | `a34529027baba1c210ca3c8438a360522cca88645e7fca8e277b638812700a62` |

Model and tool disclosure: `claude-opus-5-6:Anthropic:comparison, proofs in
Lean and drafting`; `OpenAI Codex (GPT-6), as self-reported:second
assessment`; `Claude Code:local file access and execution`; `Lean
4.37.0-rc2 with the pinned Mathlib:checking changed_objects.lean`.
