# Melis (1995): Analogy-Driven Proof-Plan Construction

Date: 2026-12-07

Status: Preliminary research notes

Investigation: MO-002

## Source

Erica Melis (1995).
[A Model of Analogy-Driven Proof-Plan Construction](https://ijcai.org/proceedings/1995/24).
IJCAI.

## Observations from the Source

### Representation (p. 183)

Proof methods are represented using parameters, preconditions,
a postcondition, constraints, a proof schema, and an execution procedure.

The representation supports reasoning at a level above individual
deductive steps.

### Decomposition (p. 185)

A method may be replaced with a subplan containing multiple methods,
while retaining the original subplan's root and leaves.

Decomposition serves two purposes:

- Identify transferable portions of a method.
- Recover a verifiable constituent when a reformulated method
  cannot be verified.

### Reformulation (pp. 184–185)

Transforming the representation of a mathematical argument
may expose correspondences that symbol substitution alone
does not reveal.

## Math Ops Interpretations

These interpretations extend beyond the source author's stated objectives.

Melis's decomposition method provides an example of structural
transformation with explicitly identified preservation conditions.

The internal organization changes while the external deductive
interface remains intact.

Failure of transfer may reveal constraints on a mechanism
or distinguish transferable from nontransferable constituents.

## Research Opportunities

- Investigate alternative decompositions that preserve
  the same deductive interface.
- Investigate how constraints change during decomposition.
- Explore compatible recompositions without requiring
  a predetermined target theorem.
- Investigate whether mechanism representations can emerge
  from corpus analysis rather than being supplied in advance.
- Preserve scholarly provenance throughout these transformations.

## Open Questions

- Can suitable method boundaries be recovered from formal proofs?
- Under what criteria are alternative decompositions equivalent?
- Which properties survive decomposition and recomposition?
- Can failed transfers expose otherwise implicit constraints?
- How far has subsequent scholarship developed these capabilities?

## Follow-up

Trace backward and forward citations.

Investigate computational implementations and opportunities for reuse.

Compare Melis's method representations with structures
recoverable from Metamath and other formal mathematical corpora.

## Attribution

Source observations derive from Melis (1995).

Math Ops interpretations and research questions arose during
AI-assisted exploratory discussion on 2026-12-07.

No originality or experimental validation is claimed.
