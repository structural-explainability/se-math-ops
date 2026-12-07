# Reviews

One file per review:

```text
reviews/INV-NNNN/SUB-.../REV-YYYYMMDDTHHMMSSZ-<handle>.toml
```

Schema: `schemas/review.schema.json`.

- `method` is one of `human`, `machine-check` or `ai-opinion`.
- A `machine-check` names the checker and its version.
- An `ai-opinion` never changes a submission's verification status.
- Judgments are per claim and cite evidence.
- Reviews are never edited. A correction is a new review that
  names the review it supersedes.
