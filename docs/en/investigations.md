# Investigations

Math Ops offers research investigations that anyone can run
on their own, with or without an AI agent,
and contribute back with attribution intact.

Status: the structure and schemas are **Implemented** as files.
Submission validation tooling is Proposed.

## How It Works

```mermaid
flowchart LR
    I["Investigation brief<br>investigations/available/"] --> S["Submission<br>original output, conditions,<br>declarations"]
    S --> R["Reviews<br>added, never edits"]
    R --> V["Verification status<br>derived from reviews"]
```

1. **Pick** an investigation from
   [Available Investigations](investigations/available.md).
2. **Run it** yourself or give its brief to your agent.
   Record exactly what the investigator was given.
3. **Submit** a directory under `investigations/submissions/`
   by pull request.
4. **Reviews** are added under `investigations/reviews/`.
   A submission is never edited after it is merged.

## What Every Submission Preserves

| Element                                                  | Why                                       |
| -------------------------------------------------------- | ----------------------------------------- |
| Contributor attribution (people, models, tools)          | Credit and disclosure                     |
| Investigation id and brief version                       | What was asked                            |
| Conditions (context supplied, primed or unprimed, tools) | What the investigator could know          |
| Corpus ids, versions and SHA-256                         | What evidence was used                    |
| Original output, verbatim                                | The record itself                         |
| Claims, each typed and pointing to evidence              | Separates observation from interpretation |
| Declarations (rights; complete disclosure)               | Set by the human contributor only         |

## Verification Status

Set by reviews, never by the submitter.

| Status       | Meaning                                                  |
| ------------ | -------------------------------------------------------- |
| `unreviewed` | Received; no review yet.                                 |
| `reviewed`   | At least one human review recorded.                      |
| `checked`    | A named machine check passed (e.g. a Metamath verifier). |
| `disputed`   | Reviews disagree or a counterexample is recorded.        |

AI reviews are recorded as opinions.
They never change verification status on their own.

## Relation to Exploratory Work

Exploratory and literature work lives in `exploratory/` and is maintained
separately; see [Exploratory Records](investigations/exploratory.md).
