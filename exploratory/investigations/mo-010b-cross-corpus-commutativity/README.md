# MO-010B / R-5 — Commutativity across Metamath and Mathlib

Exploratory investigation requested 2026-12-07. This is a source-supported
correspondence study, not a claim of novelty, exact statement identity, formal
equivalence, or historical transmission between libraries.

Start with `runs/snapshot-v2/observatory.html`. It is a standalone local page with
five comparison cases, separate dependency views, formulas and hypotheses,
mandatory Metamath disjoint-variable pairs, Lean source-signature reconstructions,
source excerpts, pinned revision links, attribution and provenance. Machine-readable
evidence is in `runs/snapshot-v2/evidence.json`; execution sizes and hashes are in
`metrics.json`. Earlier runs are retained, not replaced.

## Scope and method

The starting question was whether `addcom` and `mulcom` have corresponding
mathematical results in Mathlib. Name search was followed by source inspection,
interface comparison and bounded selection from existing dependency exports.
Candidates are explicit researcher proposals; no automatic matching score or
ground-truth correspondence database is implied.

Metamath revision: `22572c1dcbf0cdafb706813109f3791d853c9309`.
Mathlib revision: `6ab08a033f29692d52a38863426c26b85ddbd89e`.
The evidence records licenses, input hashes and source-file hashes. Metamath
source-local credits remain distinct from Mathlib module-header authors.

Metamath cards join normalized statements, essential hypotheses, mandatory
floating hypotheses and the acquired sparse mandatory-disjoint-pair sidecar.
An absent entry in that sidecar means no mandatory pairs under its documented
normalization convention. Reference-table labels are not decoded proof steps.

Lean selection streams the existing 705 MB dependency export twice: requested
roots and complex-instance auxiliary proofs, then their immediate neighbors.
It retains 234 declarations, not the full graph. Type references and value
references remain separate. Fifty-five first-hop names are outside the available
export; these are not classified as foundational axioms or proof leaves.
The source index and cached axiom audit are joined separately.

**Interface limitation:** the acquired Lean dependency export does not contain
full elaborated type expressions, inferred instance arguments or proof terms.
The displayed generic signatures are reviewed reconstructions from source, with
that limitation on every card. This investigation establishes the complete
available Metamath interface and the available Lean source interface, not a
complete cross-system elaborated-interface export.

## Observations and interpretations

### C1 — Addition commutativity

**Observation.** Metamath `addcom` says that for class variables A and B,
membership of both in CC implies `(A + B) = (B + A)`. `addcomi` instead carries
the membership assumptions as essential hypotheses. Their mandatory variable
types and empty disjoint-pair sets are exposed in the evidence.

Mathlib's generic `add_comm` has the source-reconstructed interface
`{G : Type u} [AddCommMagma G] : ∀ a b : G, a + b = b + a`.
The specialized complex-number law uses a commutative additive structure on
`Complex`. `Complex.addCommGroup` supplies such a structure; its source proves
the `add_comm` field by coordinate extensionality, simplification and `ring`.
`Complex.commRing` also carries additive commutativity.

**Interpretation.** The operand-swap law on complex addition is a strong
mathematical correspondence candidate. The hypotheses are represented differently:
explicit membership in Metamath versus typed operands and a structure dictionary
in Lean. The generic Lean projection alone is not the construction proof that
should be compared with the proof of Metamath `addcom`.

**Alternative derivations.** Metamath `addcom` exposes doubling, distributivity,
associativity and cancellation dependencies; Mathlib's concrete instance uses
the real-coordinate representation. A coordinate argument and a cancellation
argument can justify the same law under different available interfaces. We did
not translate either proof into the other system or isolate all elaborated
auxiliary constants belonging to one field of the Lean instance.

### C2 — Multiplication commutativity

**Observation.** `mulcom` directly references `ax-mulcom`; `axmulcom` is the
construction-based justification identified by the source commentary. The three
current statements have the same conclusion and no essential hypotheses.
Their roles differ: public theorem, axiom, and construction theorem.
The commentary link from axiom to justification is not a proof-reference edge.

Mathlib's `mul_comm` projects a law from `[CommMagma G]`. The concrete
`Complex.commRing` instance proves its multiplication law using the coordinate
definition and real arithmetic. The source `Complex.mk_mul_mk` exposes the
coordinate product explicitly.

**Interpretation.** Compare laws with laws, and construction justifications with
construction justifications. A one-edge Metamath alias versus a generic Lean
projection is a useful interface comparison; neither graph alone explains why
complex multiplication commutes. Different packaging does not imply different
mathematics, but it prevents a naive graph-isomorphism criterion.

### C3 — Generalization and specialization

**Observation.** Metamath `ablcom` uses an Abelian group G, its carrier B and its
operation .+, with membership restrictions on X and Y. `ablcomd` carries the
corresponding conditional context. Mathlib `AddCommMagma` and `CommMagma`
require only an operation and its commutativity law: associativity, identity and
inverses are unnecessary for the generic projection.

**Interpretation.** The Lean generic statement has a weaker structural premise
than this selected Metamath Abelian-group statement. This is a proposed
generalization/specialization relation, not an assertion that Metamath lacks
other weaker formulations. Addition/multiplication naming here can describe
parallel abstract interfaces; it does not identify the two concrete operations.

### C4 — Closure crosses declaration kinds

**Observation.** Metamath `addcl` and `mulcl` conclude membership in CC from
operand memberships. Mathlib's complex operations have codomain `Complex`.

**Interpretation.** A property expressed as a theorem in one representation may
be enforced by a function type in another. A theorem-to-theorem matcher would
miss this correspondence. It is not evidence that closure has disappeared or
that one system proves it without assumptions.

### C5 — Two-real-coordinate construction

**Observation.** Metamath `df-c` uses a Cartesian product of reals; `df-add` and
`df-mul` define coordinate operations. Mathlib's `Complex` has real and imaginary
fields, an equivalence with `ℝ × ℝ`, componentwise addition and the familiar
coordinate product. The `df-add` card retains all 21 mandatory disjoint pairs.

**Interpretation.** The construction pattern persists, while set-theoretic
ordered pairs and a typed structure differ. This does not supply a checked map
between the two constructions of the reals, a cross-foundational isomorphism,
or historical evidence of borrowing.

## Foundations and dependency evidence

The cached audit lists no axioms for generic `add_comm` and `mul_comm`. That
means the conditional dictionary projections introduce no audited axioms; it
does **not** remove their commutativity assumption. Selected concrete complex
instances and operations have audited dependencies on `propext`,
`Classical.choice` and `Quot.sound`. These are dependencies of these recorded
constructions, not a proof that each axiom is mathematically necessary for every
possible construction.

Metamath reference tables contain syntax and assertion labels; Lean type/value
exports contain elaborated constants, including instances and generated helpers.
For example, `addcom` has 25 recorded direct labels, whereas generic `add_comm`
has five type references and two value references. These counts do not share a
unit of mathematical complexity. No full Mathlib dependency closure was computed.

The reused verification record `20261207T214500Z` reports successful kernel
replay, no independent-kernel check, and an artifact-check tier completed with
findings. It reports 42 declarations outside its expected axiom list and zero
differences in its 2,475-declaration `Lean.collectAxioms` comparison. The selected
commutativity projections and complex instances are not those unexpected cases.

The dependency extractor `20261208T002203Z` explicitly says its claimed link to
that verification run was “not checked.” We retain that qualification and add a
separate comparison of the two **recorded manifests**: 115,622 shared artifact
paths, including 26,682 kernel artifact files, with no changed kernel artifact
hash/size records. One `.olean.hash` sidecar differs; 13 `mk_all` helper artifacts
occur only in the dependency run. Four input hashes match their run records.
This strengthens recorded artifact linkage; it is neither a new replay nor a
rehash of the compiled binaries, and does not erase the extractor's statement.

## Negative results and competing explanations

- Exact exported names `Complex.add_comm` and `Complex.mul_comm` were not found.
  The generic laws specialize to complex numbers; name absence is not law absence.
- `add_comm` is absent from the source-only declaration index but present in the
  elaborated export. `@[to_additive]` on `mul_comm` explains generation of the
  additive declaration. A source-only correspondence search would miss it.
- The old `Mathlib/Data/Complex/Basic.lean` path is a deprecated import stub in
  this snapshot. The relevant source is `Mathlib/Basic/Complex/Basic.lean`.
- The acquired `docs/1000.yaml` has no case-insensitive `commutativ` match; it
  supplied no seed correspondence for this investigation. This substring check
  is not a comprehensive semantic search of that list.
- Similar coordinate formulas support a construction analogy, not exact syntax,
  proof identity, formal equivalence or historical derivation.
- Differences in dependencies may reflect abstraction level, generated proof
  machinery, foundational representation or a genuinely different argument.
  This evidence does not assign every difference to one unique cause.

## Proposed research instrument and next capabilities

Represent a correspondence as an evidence-backed relation between **interfaces
at declared levels**. Record carrier, operation, assumptions, conclusion,
representation, source and candidate transport separately. Allow one-to-many
relations and relations across declaration kinds. Preserve negative evidence and
unknowns rather than forcing a total mapping.

The view implements that proposal with five explicitly scoped comparisons and
separate graphs. Selecting a source statement never silently equates its
reference semantics with the other graph. Pinned source links and file-local
attribution remain available beside the formulas.

Useful next capabilities, not performed here: a small selected export of fully
elaborated Lean types and instance arguments; field-level proof-term attribution;
decoded Metamath substitutions and mandatory-hypothesis applications; a declared
translation of carriers and operations with checked preservation obligations;
and historical snapshots surrounding Metamath's addition-axiom change.
The existing SE identity work suggests specifying the preservation criterion
before deciding identity. Here the operand-swap law is a candidate invariant;
syntax, assumption packaging, proof path and foundational representation are
separate criteria, with no universal identity judgment imposed.

See `EXECUTION.md` for checks, reproduction and tool/model disclosure.
