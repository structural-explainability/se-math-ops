# Independent reader packet: forms of two theorems

## Purpose

Mathematical libraries often hold several forms of one theorem. This packet
asks you to judge how 91 declarations in two libraries relate to two
theorems:

- **the infinitude of primes**, list number 11 (IDs starting `P`);
- **the intermediate value theorem**, list number 79 (IDs starting `V`).

The libraries are Metamath's `set.mm` and Lean's Mathlib. Your answers will
be used in a later study. Other classifications, expectations and results
exist. They are withheld so that your answers are independent.

There is no answer key. Disagreement is a useful result.

## Contents

- `INSTRUCTIONS.md`: this file.
- `CANDIDATES.md`: the 91 declarations, with statements and the library's
  own text.
- `RESPONSES.csv`: one row for each declaration, for your answers.

## Before you start

- Work only in this folder. Please do not open other folders on this
  computer, or use saved memory or notes from other sessions.
- You may open the pinned sources linked here, and mathematics references.
  Record the references you use. If you cannot open the links, say so: the
  text in `CANDIDATES.md` is enough to answer.
- Do not look for this project, its repository, or data about which theorems
  use which others.
- You may read a proof to understand a statement. Do not use what a proof
  cites as evidence that two statements are the same theorem.
- You may use a proof assistant. Record its name and what it checked.
- Judge each row yourself. Do not fill in answers from the wording of names
  by a script.
- If a declaration is plainly a different result, write `different` in
  `other_relationship`, `no` in the six yes-or-no columns and `none` in
  `object_change`, and move on.

## Pinned sources

| Source                  | Version                                                                                                                       |
| ----------------------- | ----------------------------------------------------------------------------------------------------------------------------- |
| `set.mm`                | commit `22572c1dcbf0cdafb706813109f3791d853c9309`; SHA-256 `fd6d00168ded9a389b3945f55c697783fdf5d2694735578efa22997df0ce9ea3` |
| Mathlib                 | commit `6ab08a033f29692d52a38863426c26b85ddbd89e`                                                                             |
| Mathlib `docs/100.yaml` | same commit; SHA-256 `bbc362917d82ffe9e2f9e159fd1b428c49148df839967b2c1d7f923058da37cd`                                       |

- `set.mm`: <https://github.com/metamath/set.mm/blob/22572c1dcbf0cdafb706813109f3791d853c9309/set.mm>
  (large; downloading it is easier than viewing it)
- Mathlib: each candidate links to its line.

## Reference declarations

Each library names one declaration for each theorem. Compare each candidate
with the reference **in its own library**.

| Theorem              | set.mm                                      | Mathlib                                                  |
| -------------------- | ------------------------------------------- | -------------------------------------------------------- |
| Infinitude of primes | `infpn2` ("This is Metamath 100 proof #11") | `Nat.exists_infinite_primes` (`docs/100.yaml`, entry 11) |
| Intermediate value   | `ivth` ("This is Metamath 100 proof #79")   | `intermediate_value_Icc` (`docs/100.yaml`, entry 79)     |

Being named by a list is a fact about the list. It does not make that form
the correct one.

## Questions

Answer `yes`, `no` or `unsure`. "Unsure" is a full answer. For the reference
rows themselves, write `reference` in the `comment` column and leave the
rest blank.

### 1. `restatement`

Is this the same statement as the reference, or as another candidate, once
variables are renamed? If it restates another candidate, give its ID in
`comment`.

### 2. `library_presents_as_form`

Does the library's own text present this declaration as a form of the
theorem? Answer `yes` only if the text does one of these:

- calls this statement by the theorem's name, for the same kind of object
  (the set of prime numbers; continuous functions with ordered values);
- says it is a version, variant, case or alternate proof of the reference,
  or of another candidate for which you answered `yes` here.

"Lemma for", "based on" and "similar to" do not count. Quote the words in
`evidence`.

### 3. Links by general reasoning

Any two proved theorems are equivalent in the trivial sense that both are
true. These questions ask for more: whether the statements are linked by
general reasoning, without the particular theorem.

**The object.** Replace the theorem's own object by an arbitrary one of the
same kind, and forget everything special to the original.

| Theorem              | Own object                                | Arbitrary object                 |
| -------------------- | ----------------------------------------- | -------------------------------- |
| Infinitude of primes | the set of prime numbers                  | any set of natural numbers       |
| Intermediate value   | a continuous function with ordered values | any function with ordered values |

For the second theorem, the object includes the interval or set on which the
statement considers the function, and the ordered set of its values. Giving
a value to a variable that is not part of the object is not a change of
object.

If you think another choice of object is better, answer for the one above and
explain yours in `comment`.

**What you may use.** General facts about that kind of object, and
definitions showing what each statement says about it. You may not use a
theorem special to the original object. If a substantial theorem is needed,
answer `no` and name it in `comment`.

There are two kinds of link. They are recorded separately, and neither is
preferred.

#### Same object: `same_to_reference`, `same_from_reference`

- `same_to_reference`: for every arbitrary object, does the candidate's
  statement about it give the reference's statement about **that same
  object**?
- `same_from_reference`: the reverse.

Example, from another subject. Take any real number x.

- "x is irrational" and "no integers p and q, with q not 0, satisfy p = qx":
  each gives the other, for the same x. Both answers are `yes`.
- "x is transcendental" gives "x is irrational" for the same x. The reverse
  fails for √2. One answer is `yes`, the other `no`.

#### Changed object: `changed_to_reference`, `changed_from_reference`

Answer these only where the same-object answer in that direction is `no` or
`unsure`. Otherwise write `not needed`.

- `changed_to_reference`: is there a systematic change of object, so that the
  candidate's statement about the **changed** object gives the reference's
  statement about the original object?
- `changed_from_reference`: the reverse.

Describe the change in `object_change`, or write `none`. A change counts only
if:

1. it is one explicit rule, defined for every object to which it is applied;
2. the rule does not depend on whether either statement is true of the
   object;
3. the changed object still meets the theorem's hypotheses, whenever the
   original does.

Example, from another subject. Take any matrix A of numbers.

- "Some row of A is zero" and "some column of A is zero" are not linked for
  the same matrix: one can hold while the other fails. Both same-object
  answers are `no`.
- The transpose of A swaps rows and columns. The first statement about the
  transpose gives the second about A, and the reverse. Both changed-object
  answers are `yes`, and the change is `transpose`.

A `yes` needs a short argument. A `no` needs a counterexample, a reason, or
the special fact that would be needed.

### 4. `other_relationship`

Choose any that apply, separated by semicolons:

| Value            | Meaning                                                              |
| ---------------- | -------------------------------------------------------------------- |
| `alternative`    | Another formulation of the whole theorem                             |
| `part`           | One case or one component of the theorem                             |
| `generalization` | The same claim for a wider kind of object, or with weaker conditions |
| `specialization` | The same claim for a narrower kind of object                         |
| `stronger`       | Gives more than the theorem, and so gives the theorem                |
| `weaker`         | A consequence that does not give the theorem back                    |
| `step`           | An intermediate step or tool for a proof                             |
| `different`      | Another result                                                       |

More than one can be right. The questions are independent: an answer to one
does not settle another.

## Evidence

For each row that is not plainly different, please give:

- `evidence`: a quotation from the library's text, a one- or two-line
  argument, a counterexample, or a reference;
- `confidence`: `high`, `medium` or `low`;
- `comment`: anything the columns do not allow, including objections to a
  question.

## Missing declarations

The list was made by searching for words, so it can miss forms. If you know
or find another form, add a row with an ID starting `X`, its name, its
library, and how you found it.

The wording search used:

- phrases such as "intermediate value theorem", "infinitely many primes",
  "infinitude of primes" and "primes are unbounded" in library text;
- declaration names containing `intermediate_value`, or combining "prime"
  with "infinite" or "bddAbove", and labels starting `ivth`;
- set.mm comments that cite one of the declarations so found;
- statements asserting a prime beyond a given number;
- list entries on Dirichlet's theorem and on the reciprocals of the primes;
- in Mathlib's `IntermediateValue.lean`, names containing "surj".

Matches left out are shown at the end of `CANDIDATES.md`, with reasons.
Please object to any you would have kept.

## Return

Fill in `RESPONSES.csv`. Keep the IDs, columns and row order, and put quotes
around any answer that contains a comma. Do not change `INSTRUCTIONS.md` or
`CANDIDATES.md`.

Add a file `NOTES.md` with:

- who made the assessment, or the name and version of the AI system;
- the date, and whether you could open the links;
- tools and references used;
- anything you already knew about this project;
- objections to the questions, or to the list.

Your answers will be stored unchanged, with a checksum. Later corrections
will be added beside them, not over them.
