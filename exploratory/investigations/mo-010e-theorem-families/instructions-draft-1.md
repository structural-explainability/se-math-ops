# Independent reader packet: forms of two theorems

## Purpose

Mathematical libraries often hold several forms of one theorem. This packet
asks you to judge how 91 declarations in two libraries relate to two
theorems:

- **the infinitude of primes**, list number 11 (IDs starting `P`);
- **the intermediate value theorem**, list number 79 (IDs starting `V`).

The libraries are Metamath's `set.mm` and Lean's Mathlib. Your answers will
be used in a later study. Other classifications, expectations and results
exist and are withheld until yours are recorded, so that yours are
independent. You will receive them afterwards.

There is no answer key. Disagreement is a useful result.

## Contents

- `INSTRUCTIONS.md`: this file.
- `CANDIDATES.md`: the 91 declarations, with statements and the library's
  own text.
- `RESPONSES.csv`: one row for each declaration, for your answers.

## Before you start

- Work from this packet, the linked sources, and any mathematics
  references you like. Record the references you use.
- Until you return your answers, please do not look at the rest of this
  project's repository, or at data about which theorems use which others.
- You may read a proof to understand a statement. Please do not use what a
  proof cites as evidence that two statements are the same theorem.
- If you use an AI system or proof assistant, record its name and what it
  did.
- Many rows can be answered quickly. If a declaration is plainly a
  different result, fill in the `other_relationship` column with
  `different`, put `no` in the others, and move on.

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

### 3. `to_reference` and `from_reference`

These ask whether two statements are linked by general reasoning, without
the particular theorem. This matters because any two proved theorems are
equivalent in the trivial sense that both are true.

1. Name the **object** both statements are about.
2. Replace it by an **arbitrary object of the same kind**. Forget everything
   special to the original.
3. `to_reference`: for every such object, does the candidate's statement give
   the reference's statement?
4. `from_reference`: for every such object, does the reference's statement
   give the candidate's?

You may use general facts about that kind of object, and definitions showing
that both statements concern the same object. You may not use a theorem
special to the original object. If you need a substantial theorem, answer
`no` and name the theorem in `comment`.

Example, from another subject:

- "√2 is irrational" and "no integers p and q, with q not 0, satisfy p = q√2":
  put any real number x in place of √2. Each gives the other for every x.
  Both answers are `yes`.
- "√2 is irrational" and a statement that some number is transcendental: for
  any real x, "x is transcendental" gives "x is irrational", but not the
  reverse, as √2 itself shows. One answer is `yes`, the other `no`.

A `yes` needs a short argument. A `no` needs a counterexample, or the special
fact that would be needed.

### 4. `changed_object`

Some links hold only after changing the object: "x is irrational" and "−x is
irrational" are linked by applying one to −x.

If a `yes` in question 3 needs such a change, write the change here, for
example `negation`. It must be defined for every object of the kind, and the
theorem's hypotheses must still hold after it. Otherwise write `none`.

### 5. `other_relationship`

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

More than one can be right. A declaration can be one case of the theorem and
also be linked to it in both directions.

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

Return `RESPONSES.csv` with:

- your name or a pseudonym, as you wish to be credited;
- the date, and roughly how long it took;
- tools and references used;
- anything you already knew about this project's results.

Your answers will be stored unchanged, with a checksum. Later corrections
will be added beside them, not over them.
