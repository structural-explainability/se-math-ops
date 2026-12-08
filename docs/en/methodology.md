# Methodology

Status: **Proposed**, except where marked Implemented.

## Exploration Precedes Experimentation

| Stage                      | Where                                                        | Commitments                                              |
| -------------------------- | ------------------------------------------------------------ | -------------------------------------------------------- |
| Exploration                | `exploratory/`                                               | Open, revisable working records.                         |
| Independent investigations | `investigations/`                                            | Fixed brief; immutable submissions; reviews by addition. |
| Formal experiments         | `freezes/`, `registrations/`, `results/`, `interpretations/` | Prospective registration; immutable records.             |

Formal records follow the SE
[Scientific Record Preservation contract](https://github.com/structural-explainability/se-math-ops/blob/main/contracts/RECORD_PRESERVATION.md).
No freeze exists yet.

## Evidence and Interpretation

Every record keeps three layers apart:

1. **Source evidence**: original bytes, pinned and hashed
   (Implemented for Metamath and Mathlib).
2. **Extraction**: what a parser reads from the source,
   such as labels, proof references and credits
   (Implemented for Metamath and Mathlib).
3. **Interpretation**: what an investigator proposes the evidence means,
   such as a candidate mechanism or correspondence
   (Proposed).

An interpretation must point to the evidence it uses.
An extraction never silently becomes an interpretation.

## Observation, Reading and Finding

Written results keep three kinds of sentence apart, as the observatory
pages do with separate marks and columns:

| Kind             | What it says                                                 | Example                                                                        |
| ---------------- | ------------------------------------------------------------ | ------------------------------------------------------------------------------ |
| Observation      | What the records contain, with the command                   | "set.mm's text names 24 of the 55 steps on Basel's witness paths."             |
| Reading          | What an investigator takes the records to mean               | "These four steps are the same steps in both libraries" (labelled as reading). |
| Verified finding | A claim supported by preserved evidence under a stated check | "The pinned Mathlib replays through Lean's kernel."                            |

A reading names its investigator and the evidence it rests on, and is
never promoted to a finding by repetition or by agreement between
investigators.

## Reading Reference Graphs

Implemented in exploratory investigation MO-010C.
Both libraries record, for each statement, the statements its proof refers to.
The terms below say what those records do and do not show.

- **References.** set.mm: the labels in each proof's reference table.
  Mathlib: the declarations a declaration's type and proof term refer to,
  read from Lean's compiled environment rather than from source text.
  Lean records everything the kernel checks, so tactic internals, generated
  lemmas and Lean's core appear alongside the mathematics; pages count
  them under Lean's own declaration kinds instead of hiding them.
- **Closure.** Everything a proof refers to, directly or through other proofs.
  A statement in the closure is relied on formally.
- **Reach and use.** A proof *reaches* a theorem when the theorem is in its
  closure, and *uses* it when the proof's own lemmas refer to it directly.
  Most reaches are not uses: of the listed theorems the 69 matched proofs
  reach, 10 of 257 in set.mm and 5 of 245 in Mathlib are used directly.
- **Witness path.** One shortest chain of references from a proof to a
  statement it reaches. It shows that a route exists and where it runs.
  It is not the route the authors had in mind: other routes of the same or
  greater length usually exist, and the shortest is chosen by a fixed rule.
- **The proof's own part and its boundary.** The lemmas written for a proof
  (set.mm: comments such as "Lemma for ~ basel"; Mathlib: the theorem's own
  module), and the references from them into the rest of the library.

## Prior Work on Comparing Formal Libraries

Comparing proof systems on the same mathematics, and extracting the
dependencies between formal statements, are established work. Examples:
Wiedijk's side-by-side presentation of seventeen provers (2006) and his
list of 100 theorems, by which both set.mm and Mathlib number their
formalizations; dependency extraction for Coq and Mizar (Alama, Mamane and
Urban, 2012); and premise extraction from Mathlib for machine learning
(Yang et al., 2023, LeanDojo). Full entries are in the
[Bibliography](bibliography/explore-sections/index.md).

Math Ops does not claim the comparison or the extraction as new.
What it adds is an instrument: pinned and hashed inputs, credit carried
through each derived record, every run recorded and repeatable, and pages
that lead each mark back to its evidence.

## Attribution

Attribution must survive decomposition and recomposition.
Three relations are kept distinct:

| Relation   | Question                                              | Example evidence                               |
| ---------- | ----------------------------------------------------- | ---------------------------------------------- |
| Source     | Where was this encountered?                           | Corpus, revision, label, line.                 |
| Antecedent | Where was a corresponding idea previously documented? | Bibliography tag such as `[WhiteheadRussell]`. |
| Derivation | Which contributions were actually used?               | Proof references; investigator transcripts.    |

Structural similarity does not establish derivation.
Formal correctness does not establish scholarly provenance.
Uncertainty is recorded, not resolved by default.

## Investigator Conditions

For any investigation, record what each investigator was given:
exact context, prompts, tools, model identifiers, configuration,
corpus hashes and original outputs.

- Conversational independence (no shared context) is different
  from training independence (no shared training data).
  Model investigators rarely have the second.
- Primed and unprimed conditions are both legitimate;
  they must be declared.
- Independent investigators do not see earlier findings
  unless the design says so.

## Languages and Traditions

Status: **Proposed**.

Mathematics is not limited to English, and neither is this instrument.

- Acquire sources in their original language and script, and preserve
  the original bytes.
- A translation is a transformation. It is attributed to its translator
  and linked to its original; it never replaces the original.
- Identifiers stay language-neutral: corpus ids, labels and hashes
  do not depend on any natural language.
- Names of people keep their original form and script,
  with transliterations recorded as additions.
- Formal corpora are largely English-commented. Their coverage
  understates mathematics written in other languages and traditions.
- Embeddings and model investigators differ in quality across
  languages; that difference is a property to measure, not to ignore.
- A model may know a non-English source from training even if it is
  obscure. Absence of English citations is not evidence of absence.

The documentation tree (`docs/en/`) is organized to accept
other languages alongside English.

## Resource Stewardship

- Deterministic, local computation first.
  The Metamath inventory runs in about five seconds on a laptop.
- Every download has a dry run (`corpus plan`) and a byte budget.
- Acquisition is resumable and idempotent.
- No paid API call or large automated workload runs without
  explicit authorization.
