# Math Ops: Exploratory Structural Analysis

Work locally on this computer in: se-math-ops`

Local drafting, implementation and validation only.

## Research Context

Read the README, architecture, methodology, roadmap, decisions record, existing implementation and
exploratory research notes to understand the project.

Math Ops investigates the structural and compositional organization of
mathematical knowledge, particularly what persists and what changes under transformation.

We are interested in discovering mathematical mechanisms
from evidence rather than imposing a taxonomy in advance.

Interactive visualization is a primary research instrument.

Preserving attribution throughout transformation is a fundamental requirement.

## Concurrent Development

We are concurrently acquiring and integrating a second mathematical corpus.

- Preserve all existing work.
- Inspect current files before editing.
- Avoid interfering with corpus acquisition, normalization and registry development.
- Do not overwrite concurrent changes.
- Keep structural analysis and visualization components independently executable.
- Document shared-interface changes that may be needed rather than unilaterally changing them.
- Design for multiple corpora without assuming that every corpus represents proofs in the same way.

## Investigation

Using the acquired Metamath corpus, begin exploratory structural analysis
of mathematical proof dependencies.

Investigate:

- Most frequently referenced statements, with their mathematical expressions.
- Distribution of proof dependency counts.
- Frequently co-occurring proof dependencies.
- Recurring ordered proof-reference subsequences, where available.
- Dependencies crossing mathematical section boundaries.
- Direct versus transitive dependency relationships.
- Recurring dependency subgraphs.
- Unusual or infrequent combinations of dependencies.
- Differences between reference occurrence counts and distinct referencing proof counts.

Preserve traceability to original statements and their attribution.

Investigate what can be learned from existing normalized data before
introducing additional extraction requirements.

## Mathematical Observatory

Develop interactive analytical views that allow exploration of:

- Individual mathematical statements.
- Their direct and transitive dependencies.
- The proofs that use them.
- Frequently associated statements.
- Connections across mathematical sections.
- Recurring structural patterns.
- Unexpected relationships.

Support filtering, searching, neighborhood exploration and access to original source evidence.

Avoid presenting enormous, uninterpretable networks.
Provide ways to explore the complete network through meaningful selections and interactions.

## Scientific Requirements

Distinguish:

- Direct observations from interpretations.
- Mathematical mechanisms from formalization conventions.
- Proof reference sequences from mathematical reasoning sequences.
- Structural similarity from mathematical equivalence.
- Frequency from mathematical importance.
- Contributor credit from historical antecedents and actual derivation.

Do not assume that frequently occurring structures are fundamental mathematical operations.

Do not impose a mechanism taxonomy or claim that recurring dependency patterns
necessarily constitute equivalent mathematical mechanisms.

Investigate whether the evidence supports interesting candidate abstractions,
including alternative explanations.

Record interesting observations even when their significance is not yet understood.

## Research Record

Establish an exploratory investigation under:

`exploratory/investigations/mo-009-structural-analysis/`

Preserve:

- Research questions.
- Corpus revision and acquisition manifest references.
- Methods and analytical parameters.
- Observations and representative examples.
- Interpretations and alternative explanations.
- Limitations and follow-up questions.

This is exploratory research, not a registered confirmatory experiment.

## Implementation

Follow existing SE and professional Python conventions.

Use deterministic local computation where practical.

Provide independently executable CLI commands, automated tests and reproducible analytical outputs.

Use existing dependencies where suitable.

Avoid unnecessary computational expense, particularly unbounded graph enumeration and
materialization of complete transitive dependency relationships.

Do not initiate paid computation or external AI API calls.

## Report

Report:

- Actual observations and interesting mathematical examples.
- Analytical methods and limitations.
- Interactive views produced.
- Files created or modified.
- Commands executed and validation results.
- Execution time and resource consumption.
- Unresolved decisions and promising further investigations.

Do not invent demonstration findings.

Leave all work locally available for review.

Do not execute Git commands.
