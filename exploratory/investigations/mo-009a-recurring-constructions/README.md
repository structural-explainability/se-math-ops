# MO-009A — Recurring constructions

Exploratory follow-up to MO-009, requested 2026-12-07. Open
`runs/snapshot-v3/observatory.html` for all 171 families and the parameterized
four-bit comparison. `evidence.json` retains formulas, hypotheses, source
comments, credits and pinned locations. Original investigations are unchanged.

## Method and observations

The fixed MO-009 snapshot contains 48,595 proofs. Grouping by identical distinct
recorded reference sets gives 171 non-singleton families containing 410 proofs:
145 pairs, 15 triples, one family of four, one of five, six of six, two of eight
and one of fourteen. Reference tables are not decoded execution traces.

Fifteen families have one literal ordered essential-hypothesis/conclusion
interface; sixteen have one after typed first-occurrence variable renaming.
Thirty span more than one source section. Thus neither common references nor
section proximity establishes statement identity or a unique mechanism.
The renaming comparison is a heuristic, not capture-safe alpha equivalence.
These runs use the original normalized interface fields; they do not join the
subsequently acquired disjoint-variable sidecar. MO-010B demonstrates that join.
Do not infer complete substitution admissibility from these cards.

### The largest family is an incomplete view of a 16-case construction

**Observation.** F001 comprises `mdandyv1` through `mdandyv14`, with shared
references `bothfbothsame`, `bothtbothsame`, `pm3.2i`, `wa`, `wb`.
Source inspection extends the family to `mdandyv0` through `mdandyv15`.
The two endpoints use only one of the truth-matching lemmas and therefore fall
outside the identical-reference group.

All sixteen have two representatives, ph equivalent to false and ps equivalent
to true, plus four Boolean-valued inputs ch, th, ta, et. Bit k of the case index
selects the truth value of input k. The conclusion conjoins four equivalences,
each relating its input to the corresponding representative. What changes is
the four-bit assignment; what persists is the representative-matching operation
and conjunction assembly. Four independent binary parameters explain sixteen
cases; requiring both kinds of matching explains the fourteen-member cluster.

**Interpretations, not a unique decomposition.** This can be described as
truth-representative matching, componentwise equivalence transport, or independent
local proofs assembled into a conjunction. A proposed n-input schema takes
representatives equivalent to F and T and an n-bit assignment, then guarantees
the conjunction of the n matching equivalences. An ordinary inductive argument
looks available, but no generalized theorem was formalized in this investigation.

### Corresponding constructions beyond the cluster

**Observation.** `mdandyvr0..15` replaces truth representatives with arbitrary
equivalences ph ↔ ze and ps ↔ si. The four inputs are transported through those
equivalences. Distinctness of the representatives is not required. The first
eight cases share `bitri`, `pm3.2i`, `wa`, `wb`; the remaining eight reference
complementary cases through a symmetry in representative roles.

`mdandyvrx0..15` has exclusive-or relations between the representatives and
transports input equivalences into exclusive-or conclusions. It again has eight
directly assembled cases and eight complementary wrappers. The source comments
describe these equivalence/exclusivity constructions; this is recovery of
documented mathematics, not an originality claim. Source credits identify
Jarvin Udandy, with dates in August and September 2016.

**Checks.** All 48 selected propositional interfaces hold in the implemented
finite Boolean semantics: zero counterexamples, with nonempty satisfying
hypothesis sets. Truth cases each have one satisfying assignment out of 64;
transport and XOR cases each have four out of 256. These checks test the recorded
propositional interfaces, not compressed proof execution or Metamath validity.
Across all 410 family members, 189 interfaces are supported and hold, 221 are
outside the checker's syntax bound, and none of the supported checks is vacuous.

### Other examples and negative results

- `3anbi12d`, `3anbi13d`, `3anbi23d` vary which two slots of a three-component
  conjunction are transported; the remaining slot uses reflexivity. A related
  family `3anim1i`, `3anim2i`, `3anim3i` varies one implication slot with two
  identity slots. Shared assembly and slot parameters are plausible analogies.
- `cgr3rotl`, `cgr3rotr`, `cgr3swap13` use swaps in a three-object geometric
  configuration. Their twelve essential hypotheses prevent treating them as
  interchangeable with the propositional examples. Permutation structure is a
  candidate analogy at a different level, not statement equivalence.
- `bj-imn3ani` and `bnj1224` form the extra family merged only by typed renaming.
  Source commentary already identifies duplication. This is an interpretable
  recovery, not evidence that renaming generally detects mathematical identity.
- Exact-reference grouping splits coherent parameterized constructions at
  uniform endpoints and symmetry wrappers. It also groups distinct interfaces.
  It is a discovery instrument, not a mathematical classification.

## Proof planning, alternatives and open questions

The existing notes `../mo-002-proof-planning/notes/1995-melis.md`, attributed to
Erica Melis (1995), motivate describing a candidate method by parameters,
preconditions, postconditions, constraints and proof schema. Here those fields
make the four-bit construction inspectable: inputs and equivalence premises;
chosen representatives; local transport; conjunction assembly; guaranteed
componentwise conclusion. This uses the project's notes, not a newly consulted
original paper.

The source may reflect exhaustive case generation or convenience lemmas rather
than a reusable high-level planning method. Shared references alone cannot
choose between those explanations. Nor does a Boolean truth-table check reveal
which substitutions a compressed proof actually executed.

Next capabilities: decode applications and substitutions; join mandatory `$d`
conditions for every candidate; distinguish generated wrappers from independently
assembled proofs; compare candidate schemas under substitutions preserving their
interfaces. The instrument should retain several useful abstractions rather
than force one decomposition.

See `EXECUTION.md` for the shared MO-009A/B/C run and checks.
