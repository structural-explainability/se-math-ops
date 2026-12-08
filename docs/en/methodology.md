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
   (Implemented for Metamath).
2. **Extraction**: what a parser reads from the source,
   such as labels, proof references and credits
   (Implemented for Metamath).
3. **Interpretation**: what an investigator proposes the evidence means,
   such as a candidate mechanism or correspondence
   (Proposed).

An interpretation must point to the evidence it uses.
An extraction never silently becomes an interpretation.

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
