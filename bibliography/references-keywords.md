# Reference Keywords

Keywords used in [references-curated.bib](references-curated.bib).

Keywords are supplied by the curator to support search and visualization.
They are not author metadata, and they do not constitute
a taxonomy of mathematics or of mathematical operations.

## Format

Each keyword has the form `prefix:value`, in lowercase, with words joined by hyphens.
Keywords are separated by commas.
An entry may carry several keywords with the same prefix.

| Prefix         | Describes                                                                                                                   |
| -------------- | --------------------------------------------------------------------------------------------------------------------------- |
| `type:`        | The kind of resource, where worth noting                                                                                    |
| `domain:`      | The area of mathematics                                                                                                     |
| `method:`      | The approach used or studied                                                                                                |
| `topic:`       | The subject or question addressed                                                                                           |
| `tool:`        | A named system, library, model or ontology                                                                                  |
| `relative-to:` | A base, parameter or restricted class a work's central claim depends on without eliminating                                 |
| `shadow-of:`   | A hypothesized higher-level object a work may be a partial view of; always paired with a status tag, never asserted as fact |

## Type

| Keyword              | Use                                 |
| -------------------- | ----------------------------------- |
| `type:announcement`  | Initial public report of a result   |
| `type:dataset-paper` | Publication describing a dataset    |
| `type:exposition`    | Explanation of existing work        |
| `type:software`      | Software or a code repository       |
| `type:standard`      | Published standard or specification |
| `type:web-resource`  | Maintained web page or list         |
| `type:survey`        | Review of a body of work            |

## Domain

| Keyword                       | Use                  |
| ----------------------------- | -------------------- |
| `domain:algebraic-geometry`   | Algebraic geometry   |
| `domain:category-theory`      | Category theory      |
| `domain:combinatorics`        | Combinatorics        |
| `domain:complex-analysis`     | Complex analysis     |
| `domain:geometry`             | Geometry             |
| `domain:number-theory`        | Number theory        |
| `domain:mathematical-physics` | Mathematical physics |

## Method

| Keyword                            | Use                                           |
| ---------------------------------- | --------------------------------------------- |
| `method:ai-assisted-discovery`     | Mathematical discovery with help from AI      |
| `method:analogical-reasoning`      | Using similarity between problems as a guide  |
| `method:automated-discovery`       | Computer generation of concepts or results    |
| `method:automated-theorem-proving` | Computer search for proofs                    |
| `method:formal-verification`       | Machine checking of formal statements         |
| `method:proof-planning`            | Guiding proofs with explicit high-level plans |
| `method:visual-analytics`          | Analysis through interactive visuals          |

## Topic

### Decomposition, Composition and Reuse

| Keyword                       | Use                                        |
| ----------------------------- | ------------------------------------------ |
| `topic:composition`           | Combining mathematical objects or maps     |
| `topic:cross-domain-transfer` | Carrying ideas or methods between areas    |
| `topic:decomposition`         | Breaking mathematics into parts            |
| `topic:knowledge-compression` | Packaging results in shorter reusable form |
| `topic:knowledge-reuse`       | Building on existing results               |
| `topic:modularity`            | Organization into separable, linked units  |
| `topic:proof-compression`     | Shortening proofs                          |
| `topic:recomposition`         | Assembling existing parts in new ways      |

### Reasoning, Proof and Discovery

| Keyword                           | Use                                         |
| --------------------------------- | ------------------------------------------- |
| `topic:concept-formation`         | Creating mathematical concepts              |
| `topic:conjecture-generation`     | Proposing conjectures                       |
| `topic:formal-mathematics`        | Mathematics written in a formal system      |
| `topic:formal-library-comparison` | Comparing proof systems or formal libraries |
| `topic:induction`                 | Proof by induction                          |
| `topic:mathematical-abstraction`  | General structures and viewpoints           |
| `topic:mathematical-exposition`   | Explaining mathematics to readers           |
| `topic:mathematical-practice`     | How mathematicians work                     |
| `topic:mathematical-reasoning`    | Reasoning about mathematical problems       |
| `topic:proof-strategies`          | Approaches to constructing proofs           |
| `topic:theory-exploration`        | Investigating consequences of a theory      |
| `topic:theory-formation`          | Developing mathematical theories            |

### Knowledge Organization and Representation

| Keyword                                    | Use                                                           |
| ------------------------------------------ | ------------------------------------------------------------- |
| `topic:component-level-representation`     | Representing parts within a work                              |
| `topic:document-structure`                 | Structural and rhetorical parts of documents                  |
| `topic:knowledge-graphs`                   | Knowledge stored as linked entities                           |
| `topic:knowledge-integration`              | Connecting separate bodies of knowledge                       |
| `topic:knowledge-representation`           | Encoding knowledge for use by computers                       |
| `topic:mathematical-knowledge-management`  | Organizing and maintaining mathematics                        |
| `topic:dependency-analysis`                | Extracting or studying dependencies between formal statements |
| `topic:premise-selection`                  | Choosing the facts a proof will use                           |
| `topic:research-infrastructure`            | Shared tools and resources for research                       |
| `topic:scholarly-knowledge-representation` | Encoding the content of scholarship                           |

### Attribution, Citation and Provenance

| Keyword                          | Use                                  |
| -------------------------------- | ------------------------------------ |
| `topic:annotation`               | Notes attached to resources          |
| `topic:argumentation`            | Structure of claims and arguments    |
| `topic:attribution`              | Credit for contributions             |
| `topic:citation-relationships`   | Why and how one work cites another   |
| `topic:component-level-citation` | Citing specific parts of a work      |
| `topic:evidence`                 | Support offered for claims           |
| `topic:provenance`               | Origin and history of information    |
| `topic:versioning`               | Revisions and versions of a resource |

### Number Theory and Historical Context

| Keyword                        | Use                                  |
| ------------------------------ | ------------------------------------ |
| `topic:function-fields`        | Function fields and their analogues  |
| `topic:historical-mathematics` | Earlier work giving context          |
| `topic:multiplicity`           | Methods based on order of vanishing  |
| `topic:prime-distribution`     | Distribution of prime numbers        |
| `topic:riemann-hypothesis`     | Riemann hypothesis and related forms |

### Absolute Geometry and Emergent Structure

| Keyword                   | Use                                                                                |
| ------------------------- | ---------------------------------------------------------------------------------- |
| `topic:absolute-geometry` | Geometry or arithmetic defined independent of a fixed base characteristic or field |
| `topic:emergent-geometry` | Spacetime geometry arising from, or dual to, a lower-dimensional description       |

### Literature Exploration

| Keyword                           | Use                             |
| --------------------------------- | ------------------------------- |
| `topic:information-visualization` | Visual presentation of data     |
| `topic:literature-exploration`    | Searching and browsing research |

## Tool

| Keyword                  | Use                                       |
| ------------------------ | ----------------------------------------- |
| `tool:cito`              | Citation Typing Ontology                  |
| `tool:coq`               | Coq proof assistant (now Rocq)            |
| `tool:doco`              | Document Components Ontology              |
| `tool:lean`              | Lean theorem prover and language          |
| `tool:mathlib`           | Lean mathematical library                 |
| `tool:metamath`          | Metamath language and set.mm database     |
| `tool:micropublications` | Model of claims, evidence and arguments   |
| `tool:mizar`             | Mizar system and mathematical library     |
| `tool:mmt`               | MMT language and system                   |
| `tool:nanopublications`  | Model of individually attributable claims |
| `tool:omdoc`             | Markup format for mathematical documents  |
| `tool:orkg`              | Open Research Knowledge Graph             |
| `tool:prov-o`            | W3C provenance ontology                   |
| `tool:survis`            | Visual literature collection browser      |

## Relative To

| Keyword                             | Use                                                                                          |
| ----------------------------------- | -------------------------------------------------------------------------------------------- |
| `relative-to:char-p`                | Depends on a fixed characteristic-p or finite field                                          |
| `relative-to:curve-choice`          | Depends on a fixed choice of curve                                                           |
| `relative-to:group-choice`          | Depends on a fixed choice of reductive group                                                 |
| `relative-to:frobenius-as-q-power`  | Depends on the q-power Frobenius specific to a finite field                                  |
| `relative-to:f1-route-choice`       | Depends on one proposal for the field with one element, among several inequivalent ones      |
| `relative-to:perfectoid-test-field` | Depends on an auxiliary characteristic-p perfectoid field to probe a characteristic-0 object |
| `relative-to:duality-frame`         | Depends on a specific physical duality or correspondence                                     |
| `relative-to:state-class`           | Depends on a restricted class of physical states                                             |
| `relative-to:dimension-choice`      | Depends on a fixed spacetime or ambient dimension                                            |
| `relative-to:unpublished`           | The specific relativity has not been made public and cannot yet be verified                  |

## Shadow Of

| Keyword                                   | Use                                                                                                       |
| ----------------------------------------- | --------------------------------------------------------------------------------------------------------- |
| `shadow-of:absolute-arithmetic-geometry`  | A hypothesized base-independent arithmetic geometry over Spec Z                                           |
| `shadow-of:absolute-shtuka`               | The specific candidate object claimed to realize the above                                                |
| `shadow-of:unified-entanglement-geometry` | A hypothesized single geometric object underlying all quantum entanglement, not only the holographic case |
| `shadow-of:frobenius-analog-over-z`       | A hypothesized operator playing Frobenius's role directly over Z                                          |

## Adding Keywords

- Reuse an existing keyword where it fits.
- Add a new keyword to this file when it is first used in the bibliography.
