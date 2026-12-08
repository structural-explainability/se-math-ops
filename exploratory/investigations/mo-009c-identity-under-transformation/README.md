# MO-009C — Identity under transformation

Exploratory follow-up requested 2026-12-07. Open
`runs/snapshot-v3/observatory.html` for explicit identity criteria, source cards
and separate proof-reference and commentary relations. This uses the current
snapshot, not a reconstructed historical sequence.

## Observations

`addcom` has 25 direct recorded references and 2,237 reachable labels under
the current reference relation. `mulcom` has one direct and one reachable label:
`ax-mulcom`. `axmulcom` has 22 direct and 3,292 reachable labels. Reachability
counts include syntax and other statement kinds; they are not proof-step counts
or a measure of intrinsic mathematical difficulty.

A shortest recorded route from `addcom` to the multiplication axiom is
`addcom → 1p1times → mullid → mulcom → ax-mulcom`.
`axmulcom` has no recorded route to `ax-mulcom` or `addcom` in this snapshot.
The current source identifies `axmulcom` as a construction-based justification
of the axiom; this commentary edge is not part of the proof-reference graph.

`mulcom`, `ax-mulcom` and `axmulcom` share their current formula and have no
essential hypotheses. Their statement kinds and reference sets differ. The
first is a public theorem alias, the second an axiom, the third a construction
theorem. Formula identity, interface identity, proof identity and foundational
role therefore need separate criteria.

The source says addition commutativity was formerly an axiom and credits ideas
of Eric Schmidt and the `addcom` contribution to Scott Fenton, January 3, 2013.
The current `mulcom` alias is credited to Norman Megill, March 10, 2008;
`ax-mulcom` to Megill, November 22, 1994; `axmulcom` to Megill, August 31, 1995.
Those are source-authored historical claims, not independently recovered commits.

## Candidate mathematical explanation

The direct `addcom` references support a doubling-and-cancellation proof plan.
Two expansions of the doubled sum give
`(a+b)+(a+b) = (a+a)+(b+b)`. Associativity followed by cancellation on the left
and right yields `b+a = a+b`, hence commutativity. The named dependencies include
`1p1times`, `adddid`, `addassd`, `addcan` and `addcan2`.

A proposed abstraction is cancellative associative addition with a doubling
endomorphism. This is a mathematical reconstruction from statements and source
references, not a decoded sequence of the compressed proof's substitutions.
It may be a useful planning schema, but alternative decompositions into local
rewrites and cancellations remain possible.

The use of a multiplication axiom through the selected doubling proof does not
show that every proof of addition commutativity needs that axiom. Conversely,
the construction theorem's independence of the public multiplication axiom in
this reference graph does not by itself supply a formally checked replacement
for every use of the axiom interface. Abstraction boundaries matter.

## Historical evidence still needed

The current acquired source contains no `ax-addcom` or `axaddcom` match. This
does not refute the source history: only the current snapshot was acquired.
To investigate the transformation rather than merely repeat its commentary we
need the earlier axiom statement, floating and essential hypotheses, mandatory
disjoint conditions, definitions and surrounding foundational context; the
replacement theorem and its proof at the transition; and dated change records
with contributor attribution. Before/after downstream references would help
separate statement preservation from changed implementation and dependency role.

No additional historical source was downloaded. Exact historical statement
identity, the full transition sequence and downstream preservation are therefore
unestablished, not disproved.

## Relation to Structural Explainability

The local `se-identity-ops/README.md` distinguishes declared identity criteria
from an operational identity mechanism. The local
`se-pilot-identity-preservation-cryptographic-migration/README.md` asks what
evidence establishes preservation under a declared criterion and distinguishes
unestablished from refuted. These research principles motivate the comparison;
the mathematics is not a validation of those other projects' empirical claims.

For this case, possible invariants include formula text, the admissible
interface, mathematical meaning under a declared interpretation, or a public
usable law. Proof structure and foundational role can change while some of
those invariants persist. Which criterion matters depends on the research
question. The view exposes the criteria rather than returning one undifferentiated
“same” judgment. MO-010B extends this question across formal systems, where even
literal formula identity is generally the wrong starting criterion.

The run uses the original normalized interfaces and flags the absence of `$d`
conditions in those fields; MO-010B joins the newly acquired sidecar for the
selected commutativity statements. Neither run claims cross-system formal
equivalence or reconstructs missing historical evidence.

Reproduction and shared execution disclosure: `../mo-009a-recurring-constructions/EXECUTION.md`.
