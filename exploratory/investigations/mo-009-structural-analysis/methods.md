# Methods and limitations

## Snapshot identity

- Corpus: `metamath-set-mm`, version `2026-12-07-22572c1d`.
- Revision: `22572c1dcbf0cdafb706813109f3791d853c9309`.
- Raw `set.mm` SHA-256:
  `fd6d00168ded9a389b3945f55c697783fdf5d2694735578efa22997df0ce9ea3`.
- Manifest: `corpus/manifests/metamath-set-mm/2026-12-07-22572c1d.acquisition.toml`.
- Existing normalized inventory:
  `corpus/derived/metamath-set-mm/2026-12-07-22572c1d/`.
- License: CC0-1.0, as recorded in the acquisition manifest.

Each report records exact SHA-256 values for `statements.jsonl`, `inventory.json`,
`sections.json`, and the acquisition manifest. The loader hashes inputs before
and after reading to reject concurrent replacement. The builder checks corpus,
version, revision and source hash against the manifest. The reproduction check
also hashes the acquired raw `set.mm` bytes and confirms the expected hash.
These are identity/integrity checks, not proof checking or an independent audit
of the existing normalizer.

## Questions

Which statements recur? What is the breadth distribution of recorded reference
tables? Which statements co-occur? Which repeated labeled subgraphs and rare
combinations are visible? How much structure crosses source sections? How do
direct relationships differ from reachability? What information was lost during
normalization? Can specific examples motivate candidate abstractions without
prematurely declaring mathematical mechanisms?

## Operational definitions

1. A vertex is a source label within one corpus revision. An edge points from a
   proof to a distinct normalized reference-table label. Hypotheses and syntax
   statements remain vertices. Duplicate labels and unresolved references are
   rejected. This is an adapter-defined graph, not a universal proof format.
2. Reference frequency counts distinct proof tables listing a label. Repeated
   occurrences inside execution cannot be counted from the input.
3. Histogram values are distinct outgoing references for every `$p`, including
   four syntax theorems and all zero-reference proofs. Median uses the ordinary
   arithmetic mean of middle values for even samples. The p90 is the sorted
   value at zero-based index `floor((n-1)*0.9)`; no interpolation.
4. Pair vocabulary: top 100 assertions for the initial run; top 300 for the
   expanded/final run. Assertions have keyword `a` or `p` and typecode `|-`.
   Ranking uses distinct-proof counts, ties by label. Every proof participates;
   reference sets are intersected with the vocabulary before enumerating pairs.
   Support and marginals use all 48,595 proofs, including syntax proofs.
5. Expected pair count is `count(a)*count(b)/N`; lift is observed/expected.
   Rare observed pairs have support one or two, sorted by increasing lift and
   then labels. Zero-support pairs are counted separately, not labeled observed
   rare combinations. This baseline has no statistical-significance claim.
6. Recurring subgraphs are exact labeled outgoing stars of size at least two,
   grouped by sorted complete reference set. This is a deliberately narrow
   pattern family, not general graph-isomorphism or induced-subgraph mining.
7. Crossings compare deepest recorded section IDs. Counts are directed,
   proof-section to referenced-statement-section. Section headers are editorial
   evidence, not a mathematical-domain ontology.
8. Transitive queries use cycle-safe BFS with shortest distances, default
   10,000 reached vertices excluding the starting vertex. Results expose a
   truncation flag. No all-pairs transitive closure is materialized. Reverse
   queries use the reverse index. The browser uses the same limit.
9. Reports retain 100 ranked entries per view and at most five representative
   proofs per group, selected deterministically in label order. These examples
   are inspectable witnesses, not representative statistical samples.

## Reproducibility and expense

No randomness, added Python dependencies, network acquisition, paid computation
or external model API calls are used. Runtime computation uses the standard
library. Graph storage is O(V+E). Pair storage is bounded by K(K-1)/2 with K at
most 300; pair work is proportional to the sum of squared vocabulary-intersected
reference-set sizes. Exact-star keys retain O(E) references. On-demand closure
does not compute the transitive relation for every vertex.

The self-contained HTML embeds the full snapshot and builds a reverse index in
the browser. Its 41.8 MB size and browser memory cost are real limitations; a
future local indexed service could avoid duplicating all data in memory. The
measured 836 MiB working-set peak belongs to Python reproduction, not the browser.

## Scientific limitations

The parser's compressed tables can differ from executed label use, omit mandatory
hypotheses, and cannot preserve repetition or execution order. No proof checker
was run. Full normalized comments and attribution fields are preserved, but
their correctness is inherited from normalization. Bibliography tags, comment
cross-references, contributor credit and reference-derived relationships remain
distinct. Names are not resolved to identities. Structural similarities,
frequencies and low-support pairs are observations, not originality claims,
mechanism classifications or equivalence proofs.

The multi-corpus boundary is explicit: this loader accepts only the existing
Metamath inventory schema. Another corpus requires an adapter that declares its
edge and sequence semantics. The graph container itself is corpus-local; no
label-only merges across corpora are performed. Registry and normalization APIs
were not changed.
