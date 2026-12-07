# Contributing

Contributions, unsuccessful investigations, competing interpretations
and verified findings are valuable and part of the record.

## Ways to Contribute

- **Run an investigation.** See `investigations/available/`
  and the [Contribute](https://structural-explainability.github.io/se-math-ops/en/contribute/)
  page. AI agents are welcome; read [AGENTS.md](AGENTS.md).
- **Suggest scholarship.** References belong in the independent
  [bibliography](https://github.com/structural-explainability/se-bibliography-math-ops).
- **Improve the instrument.** Open an issue first for anything large.

## Setup

Install [uv](https://docs.astral.sh/uv/), then:

```shell
git clone https://github.com/structural-explainability/se-math-ops
cd se-math-ops
uv sync
uv run python -m pytest
```

## Pull Requests

- One investigation submission per pull request.
- Code changes include tests and keep `ruff`, `ty` and `pytest` passing.
- Do not commit corpus bytes or derived data; they are regenerated.
- Never edit existing submissions, reviews or formal records.
- Credit people, models and tools completely.

## Licensing

Code is MIT ([LICENSE](LICENSE)).
Investigation submissions are contributed under CC BY 4.0.
Corpora keep their own licenses; see `configs/corpora.toml`.
Individual mathematical contributions should be attributed
to their original authors.
