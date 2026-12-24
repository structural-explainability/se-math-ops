# MO-010E — Theorem families: which conclusions survive?

Human-requested follow-up to MO-010C and MO-010D (roadmap R-5),
2026-12-23. Exploratory. Prepared by Claude at the user's request.

**Status: final. Approved by the user on 2026-12-23, before the independent
assessment. The dependency investigation has not been run.** Later changes
are recorded separately, not made here.

**The independent reader receives only the reader folder described below.
Nothing in this folder goes to them before their answers are recorded.**

## Question

Which cross-library dependency conclusions remain settled under different
admissible interpretations of theorem correspondence and theorem-family
membership?

No family is assumed to be the correct one. Every result is relative to the
interpretations declared here.

## Sources and destinations

Source declarations are fixed throughout. Only destination membership
varies. The declarations are those each library's own list names.

| Source                        | set.mm    | Mathlib                                                                              |
| ----------------------------- | --------- | ------------------------------------------------------------------------------------ |
| #4 Pythagorean theorem        | `cphpyth` | `EuclideanGeometry.dist_sq_eq_dist_sq_add_dist_sq_iff_angle_eq_pi_div_two`           |
| #48 Dirichlet's theorem       | `dirith`  | `Nat.infinite_setOfPred_prime_and_eq_mod`                                            |
| #67 e is transcendental       | `etransc` | `Complex.transcendental_e`                                                           |
| #81 Prime reciprocals diverge | `prmrec`  | `Theorems100.Real.tendsto_sum_one_div_prime_atTop`, `not_summable_one_div_on_primes` |

Mathlib's list names two declarations for #81. As in MO-010C, the source
reaches a destination if either does. Each is also reported alone.

| Destination                          | set.mm reference | Mathlib reference            |
| ------------------------------------ | ---------------- | ---------------------------- |
| #11 Infinitude of primes             | `infpn2`         | `Nat.exists_infinite_primes` |
| #79 Intermediate value theorem (IVT) | `ivth`           | `intermediate_value_Icc`     |

Four sources and two destinations give **eight conclusions**. Each has one of
four outcomes: both libraries, set.mm only, Mathlib only, neither.

## Interpretations

### Primary: I1 to I3

| ID  | Destination family in one library                                                                    |
| --- | ---------------------------------------------------------------------------------------------------- |
| I1  | The reference declaration only                                                                       |
| I2  | I1, with restatements, and declarations the library's own text presents as a form of the theorem     |
| I3  | I2, with declarations interderivable with the reference by general reasoning about arbitrary objects |

Each contains the one before. In reader terms: I2 adds a `yes` to
`restatement` or `library_presents_as_form`; I3 adds a `yes` to both
`to_reference` and `from_reference`.

### Interderivability for arbitrary objects

Any two proved theorems are equivalent in the trivial sense, so plain
equivalence cannot define a family. I3 replaces the theorem's object by an
arbitrary one and forgets everything special to it:

- for #11, any set of naturals in place of the primes;
- for #79, any function with ordered values in place of a continuous one.
  The object includes the interval or set on which the function is
  considered, and the order of its values.

General facts about the kind of object may be used. A theorem special to the
original may not. Where a substantial theorem is needed, it is named.

Write Φ(X) and Ψ(X) for what two statements say about an object X. There are
two kinds of link:

| Kind               | Φ gives Ψ when                                        | Example                                    |
| ------------------ | ----------------------------------------------------- | ------------------------------------------ |
| **Same object**    | for every X, Φ(X) gives Ψ(X)                          | "unbounded" and "infinite", for a set      |
| **Changed object** | for a stated change T and every X, Φ(T(X)) gives Ψ(X) | increasing and decreasing cases of the IVT |

A changed-object link says less. It relates the two theorems as claims about
all objects of a class, not what they say of one object. T must meet three
conditions:

1. it is one explicit rule, defined for every object to which it is applied;
2. it does not depend on whether Φ or Ψ holds of the object;
3. T(X) meets the theorem's hypotheses whenever X does.

The second condition is needed. Without it, T could return X where Ψ(X)
holds, and an object failing Φ elsewhere. Every pair of statements would then
be linked, provided some object fails Φ.

### Treatment under I3

Fixed before the second assessment:

- **I3 accepts both kinds.** A declaration enters if each direction holds by
  a same-object or a changed-object link.
- **I3-same** is the part of I3 whose links are same-object in both
  directions, with all of I2. It is reported beside I3 for every conclusion.
- A declaration that enters I2 stays there whichever kind of link it has.
- If a conclusion changes at I3 but not at I3-same, the report says that the
  change rests on changed objects alone.

I3-same lies between I2 and I3, so making it a further case could not alter
which conclusions are settled. Replacing I3 by I3-same could, and that
result is reported too.

### Links found while preparing this brief

`arbitrary_objects.lean` checks the main links with Lean 4.37.0-rc2 and the
pinned Mathlib. No proof in it uses primality or continuity.

| For an arbitrary object                                                               | Result                                                    |
| ------------------------------------------------------------------------------------- | --------------------------------------------------------- |
| A set of naturals: unbounded, not bounded above, infinite, equinumerous with naturals | interderivable, same object                               |
| The same, with real bounds, or with a next member after each number                   | interderivable, same object                               |
| A member between n and 2n                                                             | gives infinite; the converse fails                        |
| Reciprocals with a divergent sum                                                      | gives infinite; the converse fails for the squares        |
| A function on [a, b]: closed, open and half-open forms of the value property          | interderivable, same object                               |
| Increasing and decreasing cases                                                       | interderivable, changed object; not for the same function |

### Mathematical purpose and interderivable content

The test compares what statements say. It does not see what they are for.

`prmgaplem6` says that after each number there is a next prime. For any set of
naturals this is interderivable with being infinite, so it enters I3. The
library presents it as a lemma about gaps between primes. The content is
interderivable; the purpose is different.

This observation is kept as a result in its own right:

- purpose is recorded, through `step` and the library's own words, and is
  never used to remove a declaration from I3;
- if a conclusion changes only through such a declaration, the report says so;
- whether theorem correspondence should respect purpose is left open. I2
  leans toward it, by following what the library says. I3 does not.

The reader is not told of this observation.

### Sensitivity analysis: I4

I4 adds results that are sufficient for the theorem but not interderivable
with it: those that give the reference by either kind of link in one
direction only, or are marked `generalization`. It concerns implication, not
sameness. It is reported apart from I1 to I3, under shared rules only, and it
never changes whether a primary conclusion is called settled.

## Difficult cases

| Case                                                  | Treatment                                                                                                                                                       |
| ----------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Part or case, interderivable with the reference       | In I3, and tagged as a part. `ivth2` is the decreasing case                                                                                                     |
| Part or case, not interderivable                      | Not in I2 to I4 unless the library presents it as a form. Listed separately                                                                                     |
| "Any part" against "all parts"                        | Not needed: neither destination is listed as several declarations. Reach means reaching any member                                                              |
| Generalization the library presents as a form         | In I2. Seen for the IVT on connected sets                                                                                                                       |
| Generalization that is also interderivable            | In I3. `prmunb2` has real bounds in place of integers                                                                                                           |
| Other generalizations                                 | I4 only                                                                                                                                                         |
| Stronger, sufficient result                           | I4 only                                                                                                                                                         |
| Weaker consequence                                    | In no family. Listed separately                                                                                                                                 |
| Step or tool                                          | Judged by its statement, not its role                                                                                                                           |
| Declaration in both a source and a destination family | Removed from the destination for that source only, with every form of the source theorem in the candidate list. Reach through it to another member still counts |

The last rule matters for #48 and #81. Both are candidates for #11, because
each gives infinitely many primes. Without the rule, each would reach
itself. For #48 the removed forms are `dirith`, `dirith2` and the five
Mathlib forms for a general residue class. For #81 they are `prmrec` and the
two listed Mathlib declarations. If a reader places any of them in I1 to I3,
the same removal applies there.

## Admissible combinations

An interpretation is admissible if its rule is stated here, every added
member has evidence recorded by the reader, and the reference is present. A
combination is a choice for one conclusion, and the following must be shared
by the two libraries: the reader, the treatment of difficult cases, and the
meaning of reach.

| Space             | Rule for each library                | Combinations for each conclusion and reader |
| ----------------- | ------------------------------------ | ------------------------------------------: |
| **Shared rules**  | The same one of I1, I2, I3           |                                           3 |
| **Varying rules** | Each library takes any of I1, I2, I3 |                                           9 |
| Sensitivity       | I4 in both                           |                                           1 |

Varying rules are admissible because the libraries document themselves
differently: one may name a form that the other leaves without a comment. The
results are kept apart from those for shared rules.

Not admissible, and not evaluated: I4 in one library with I1 to I3 in the
other; one reader's classification for one library and another's for the
other; and any rule chosen after seeing reach.

## Settlement

A conclusion is **settled** in a space if its outcome is the same in every
admissible combination of that space. The spaces are not empty, so no
conclusion is settled for want of cases. An unsettled conclusion is reported
with a pair of combinations that disagree.

Elementary consequences, used as checks:

- As a family grows, reach can change from no to yes but not back. "Only one
  library" can change either way, since the other library's family grows too.
- Whatever is settled under varying rules is settled under shared rules, since
  every shared choice is also a varying one.

### Shared and varying rules

**Result.** For the complete four-valued outcome, a conclusion is settled
under shared rules exactly when it is settled under varying rules.

**Reason.** The outcome is a pair: whether set.mm reaches its family, and
whether Mathlib reaches its own. If the pair is constant under shared rules,
each part is constant over the interpretations. Every varying combination
then gives the same pair.

**Assumptions.**

1. The outcome is the complete one: both, set.mm only, Mathlib only, neither.
   It determines each library's reach.
2. Both libraries draw on the same list of interpretations, and each
   interpretation is admissible in both.
3. The varying space holds every combination of those interpretations.
4. A library's reach depends on its own interpretation only, not on the one
   chosen for the other library.
5. The source, destination, reader, treatment of difficult cases, meaning of
   reach and recorded references are fixed.

The result does not need the families to grow from one interpretation to the
next. It holds for I1 to I3, and for I2 and I3 alone.

**Scope.** It does not hold for coarser questions, such as "do the libraries
agree?", which counts "both" and "neither" as one answer. Suppose each
library reaches its family at I3 but not at I2. Under shared rules the
libraries agree each time. With I3 for one and I2 for the other, they
disagree. So that question is settled under shared rules and unsettled under
varying ones, while the complete outcome is unsettled under both.

The report states settlement for the complete outcome. Any statement about a
coarser question names the question and is evaluated in each space.

Varying rules can also show outcomes that no shared rule gives. The two
spaces are compared by the outcomes they allow.

### Theory and meaning of reach

This is settlement at an observation in the sense of SE Structural
Assurability (`settledAt`), with interpretations as the worlds and the
recorded references as the observation. No new theory is needed. The theory
does not say which interpretations are admissible.

**Reach** is defined as in MO-010C and MO-010D: Mathlib type and value
references, and set.mm proof references. Reaching a family is a statement
about recorded references. It does not establish mathematical dependence on
the underlying idea.

## Readers and disagreement

- **Reader 1** is Claude, who also designed the study. The classification was
  recorded before the second one was received. It is **not blind**: it was
  made knowing the results of MO-010C and MO-010D.
- **Reader 2** is a fresh Codex session in an isolated workspace, chosen by
  the user. It receives three files: `INSTRUCTIONS.md`, `CANDIDATES.md` and
  `RESPONSES.csv`. The folder is kept outside this repository.

Both readers are AI systems. They may share training sources and habits of
judgment, so their agreement is not human mathematical validation. That may
follow in a later study.

Both records are kept unchanged. If a case is reconsidered, the outcome is a
third, dated record.

**Families.** Each reader's families are built from their own answers.
`unsure` counts as not a member in the main analysis.

### Results for the two readers

Each conclusion is evaluated under each reader and given one of four results:

| Result                  | Reader 1 | Reader 2 | Outcomes                                                            |
| ----------------------- | -------- | -------- | ------------------------------------------------------------------- |
| **Shared settled**      | settled  | settled  | the same                                                            |
| **Conflicting settled** | settled  | settled  | different                                                           |
| **Reader-dependent**    | settled  | not      | one reader has a fixed outcome; the other does not (or the reverse) |
| **Unsettled for both**  | not      | not      | the outcomes each reader allows are listed                          |

**Conflicting settled cannot occur over I1 to I3.** Both readers share I1,
the reference declaration alone. If a conclusion is settled for a reader, it
has the outcome found at I1, so two settled results must agree. A count of
zero is a consequence of the design, and is not evidence that the readers
agree.

### Secondary analysis: I2 and I3 only

The four results are also reported over I2 and I3, without I1. There the
readers' families can differ from the start, so each may settle a conclusion
in a different way, and conflicting settled results are possible. Each
conclusion has 2 combinations under shared rules and 4 under varying rules.

This analysis was approved by the user as secondary. I1 to I3 remain
primary. The two are reported in separate tables, and a conclusion settled
here but not over I1 to I3 is called settled over I2 and I3 only. The
predictions are not scored on it.

### Responsible declarations

For each conclusion that is not shared settled, the report names the
declarations whose change of membership alone changes the result.

### Bounds for doubtful cases

The **narrow** families hold what both readers include. The **wide** families
hold what either includes or marks `unsure`. Over I1 to I3, a conclusion
that is settled for both readers is also settled under the narrow families.
It can fail under the wide families only through a declaration marked
`unsure`. Such conclusions are marked "shared settled, subject to" those
declarations.

### Agreement on the questions

Agreement is reported for each question as counts of matching answers, by
library and destination. Same-object and changed-object answers are counted
separately. No single score is given, since most candidates are plainly
different results and would inflate one.

**Nominated declarations.** Reader 2 may add missing forms. They enter the
analysis under Reader 2 and in the wide families. Reader 1 classifies them
in a dated addition before any reach is computed.

## Candidate declarations

`candidates.py` finds candidates by wording in the pinned snapshots. It reads
no dependency data. All 91 candidates and the 12 documented exclusions were
approved by the user on 2026-12-23.

| Destination | Library | Candidates |  I1 | I2 adds | I3-same adds | I3 adds further | I4 adds |
| ----------- | ------- | ---------: | --: | ------: | -----------: | --------------: | ------: |
| #11         | set.mm  |         15 |   1 |       2 |            5 |               0 |       5 |
| #11         | Mathlib |         19 |   1 |       2 |            1 |               0 |      12 |
| #79         | set.mm  |         13 |   1 |       4 |            0 |               1 |       2 |
| #79         | Mathlib |         44 |   1 |       9 |            3 |               3 |      12 |

The last five columns are Reader 1's classification. The rest of the
candidates are in no family.

### Reader 1's records

| File                                   | Content                                                           |
| -------------------------------------- | ----------------------------------------------------------------- |
| `classification-claude.csv`            | The original classification, unchanged                            |
| `instructions-draft-1.md`              | The questions it answered                                         |
| `classification-claude-supplement.csv` | The same answers under the revised questions, with changes marked |

The original used one pair of columns for both kinds of link. The supplement
was written on 2026-12-23, after the original and before any second
assessment. It restates 22 rows that involve a changed object, and carries
over the rest. **No family at I1 to I4 changed.** One reason was revised:
`ivthicc` places the value in the whole range of the function, so its link to
the reference needs a restricted domain in both directions.

## Already observed

From saved records, before this brief:

| Source | Reaches #11 (I1) | Reaches #79 (I1) |
| ------ | ---------------- | ---------------- |
| #4     | neither          | Mathlib only     |
| #48    | Mathlib only     | both             |
| #67    | Mathlib only     | both             |
| #81    | Mathlib only     | neither          |

- MO-010C: set.mm's proof for #67 uses `prmunb`, a form of #11 that its list
  does not name.
- MO-010D: B1 (`cphpyth`) reaches none of `ivth`, `ivth2`, `ivthle`, `ivthle2`
  or `ivthALT`. So under Reader 1's I2, #4 to #79 is already known to stay
  Mathlib only.
- In set.mm, the direct uses of the main #11 forms were seen while preparing
  the design. `prmunb` is cited by `etransclem48`, `nn0prpw`, `prmgaplem6`,
  `prminf` and `prmunb2`; `infpn` only by `infpn2`.
- MO-010D: Mathlib's square root reaches a form of the IVT other than its
  reference.

## Predictions

Made by Claude on 2026-12-23, in the design given to the user before this
brief. The wording and confidence are as given then.

| ID  | Prediction                                                             | Confidence |
| --- | ---------------------------------------------------------------------- | ---------: |
| B1  | #48 to #11 stays "Mathlib only"                                        |        90% |
| B2  | #81 to #11 stays "Mathlib only"                                        |        85% |
| B3  | #4 to #79 stays "Mathlib only"                                         |        75% |
| B4  | #81 to #79 becomes unsettled, because Mathlib reaches another IVT form |        55% |
| B5  | More conclusions change between I2 and I3 than between I1 and I2       |        70% |

Known then, and not a prediction: #67 to #11 is unsettled once I3 is allowed.

### Clarifications, recorded before execution

They fix the scoring and change no prediction or confidence.

- All five are scored on Reader 1's classification under shared rules, I1 to
  I3, with both kinds of link. Results for Reader 2 are reported beside them.
- **B1 to B3**: "stays" means the same outcome under I1, I2 and I3.
- **B3** was partly known already, as noted above. Only I3 is open.
- **B4** has two parts. The confidence belongs to the first, that the
  conclusion is unsettled. The reason given is scored separately.
- **B5** counts, among the eight conclusions, outcomes that differ between
  consecutive interpretations. #67 to #11 is known to be such a change
  between I2 and I3, so B5 starts with an advantage.
- After these predictions, preparation showed that the IVT on connected sets
  falls in I2, since Mathlib's text uses the theorem's name for it. That may
  move changes from I3 to I2 and count against B5. The confidence is not
  revised.

## Checks

- At I1, the eight outcomes equal those saved in MO-010C.
- The consequences stated under Settlement and under Results for the two
  readers hold in every case, for the complete outcome.
- Each reported path is looked up edge by edge in the records.
- A second computation sharing no code agrees.
- The checksums below match before the run.
- `INSTRUCTIONS.md` and `CANDIDATES.md` come back from the reader unchanged.

## Order of work

1. The user approves this brief and the final instructions (done,
   2026-12-23).
2. Reader 2 works from the reader folder alone.
3. Reader 2's files are stored unchanged, with checksums, beside a copy of
   the three files as sent.
4. Reader 1 classifies any nominated declarations.
5. The brief's checksum is recorded, and reach is computed for the first
   time.
6. Results are returned before any extension to the 69 matched theorems.

## Limits

- Two destinations and four sources. #48 and #81 were chosen in part because
  they concern primes.
- Two AI readers show that judgments can differ, not how mathematicians would
  judge.
- The candidate search works by wording. "Does not reach" can be undone by a
  form nobody listed.
- Interderivability was checked in Lean for the general links, not for each
  of the 91 declarations.
- Mathlib's list, its theorem list by Wikidata identifier and its attribute
  name the same IVT declaration. They are not independent confirmations.
- No claim of novelty is made. No search for earlier work was completed.

## Revisions before approval

Made on 2026-12-23, after the user's review of the first draft and before any
second assessment or dependency computation:

- The reader's example of a changed object is now a matrix and its transpose.
  The first draft used negation, which hinted at one of the targets. It was
  also wrong as an example: x is irrational exactly when −x is, for the same
  x, so no change of object was needed.
- Same-object and changed-object links have separate questions, and their
  treatment under I3 is stated.
- The object for each theorem is fixed, so that the readers answer the same
  question.
- Conditions on a change of object were made explicit.
- Conflicting settled conclusions are a separate result, with a comparison
  over I2 and I3 in which they can occur. The user approved it as secondary.
- The first draft said that settlement under varying rules implies settlement
  under shared rules. For the complete four-valued outcome the two are
  equivalent. The text now says so, with its assumptions and scope.
- The predictions and their confidences are unchanged.

## Records

SHA-256 of the reader files as prepared, kept outside this repository:

| File              | SHA-256                                                            |
| ----------------- | ------------------------------------------------------------------ |
| `INSTRUCTIONS.md` | `d14202d89ca094191319fb6400ec30c106c2746f26fb7a037ec239e47afb3931` |
| `CANDIDATES.md`   | `333cdd3bf836f8e7dd5fbdc535e9d308e789635cad23a7099241c9d15dd96cfb` |
| `RESPONSES.csv`   | `69ebe459c677ea93d67b12df511c2352b164b9eef5c7b9aeada0a176e6783f36` |

SHA-256 of the files here:

| File                                   | SHA-256                                                            |
| -------------------------------------- | ------------------------------------------------------------------ |
| `classification-claude.csv`            | `81e25688e8c9312af011e14187debc1529932c59676e88dc6734d51e9c990766` |
| `classification-claude-supplement.csv` | `ebb628c4040f71d6814f9a39152b14f88e61cd2282fa83c554f9df01e15edcb1` |
| `instructions-draft-1.md`              | `981db035748ece8b5025f4dea2b89ab47b5060e3441a4930bcf019318357647a` |
| `arbitrary_objects.lean`               | `8819bcd263274c937da7864c2c2cb4242ece1ea186c3b5adc63b9ffe7c231a03` |
| `candidates.py`                        | `b24e449fde8acd18d7ce36b8872f70c19bc9b9ab6363d8c197d850110ee3e696` |

Snapshots: set.mm `2026-12-07-22572c1d`; Mathlib `2026-12-07-6ab08a03` with
dependency run `20261208T002203Z`.

Model and tool disclosure: `claude-opus-5-6:Anthropic:design, source
reading, classification, proofs in Lean and drafting`; `Claude Code:local
file access and execution`; `Lean 4.37.0-rc2 with the pinned
Mathlib:checking arbitrary_objects.lean`.
