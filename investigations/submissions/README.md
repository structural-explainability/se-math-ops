# Submissions

One directory per submission:

```text
submissions/INV-NNNN/SUB-YYYYMMDDTHHMMSSZ-<handle>/
├── submission.toml   metadata (schemas/submission.schema.json)
└── output/           original outputs, verbatim
```

- `submission.toml` records people, models, tools, conditions,
  corpus hashes, claims and declarations.
- `output/` holds exactly what the investigator produced.
  Do not clean it up. Transcripts are welcome.
- One submission per pull request.
- Once merged, a submission is never modified.
