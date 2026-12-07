# Investigations

Independently executable research investigations,
their submissions, and their reviews.

```text
investigations/
├── available/      briefs: INV-NNNN/investigation.toml + BRIEF.md
├── submissions/    INV-NNNN/SUB-<UTC timestamp>-<handle>/
└── reviews/        INV-NNNN/SUB-.../REV-<UTC timestamp>-<handle>.toml
```

Schemas: [`../schemas/`](../schemas/).

## Rules

- A brief is versioned. A changed brief gets a new version number.
- A submission is preserved exactly as merged. It is never edited.
- A review is added; it never edits a submission or another review.
- Verification status is derived from reviews.
  AI reviews are recorded as opinions only.
- Failed and partial submissions are kept.

Exploratory work lives separately in [`../exploratory/`](../exploratory/).

Status: structure and schemas exist; automated validation of
submissions and reviews is not yet implemented.
