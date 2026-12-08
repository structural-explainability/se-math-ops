# Basel in Two Libraries

!!! note "Exploratory record: open working material, not a finding"
    These pages draw investigation MO-010C, which compares how Metamath
    set.mm and Mathlib formalize the 69 theorems both libraries list from
    Freek Wiedijk's list of 100 theorems. Each page is built from
    evidence recorded at pinned snapshots, and each chart has a table view.
    Readings are labeled as investigator reading. The record, its scripts
    and its evidence are in
    [`exploratory/investigations/mo-010c-basel-two-libraries/`](https://github.com/structural-explainability/se-math-ops/tree/main/exploratory/investigations/mo-010c-basel-two-libraries).

Each picture opens its interactive page. Pick a theorem from the menu
where one is offered; hover any mark for its source names.

## Shoulders over time, and reach

[![Shoulders over time: share of Basel's proof closure credited by each date, set.mm and Mathlib](../../../assets/screens/mo-010c-views-light.png#only-light)](views.html)
[![Shoulders over time: share of Basel's proof closure credited by each date, set.mm and Mathlib](../../../assets/screens/mo-010c-views-dark.png#only-dark)](views.html)

How much of each proof's closure was already in the library, by date, as
each library records credit. Below it, the reach matrix: which listed
theorems each proof's closure reaches, in set.mm, in Mathlib, or in both.
[Open the page](views.html) · findings sections 3 and 13.

## The proof's own part and its boundary

[![Leibniz's series: the proof's own part and its references, set.mm and Mathlib side by side](../../../assets/screens/mo-010c-boundary-light.png#only-light)](boundary.html)
[![Leibniz's series: the proof's own part and its references, set.mm and Mathlib side by side](../../../assets/screens/mo-010c-boundary-dark.png#only-dark)](boundary.html)

The lemmas or module written for a proof, and every reference out of
them. Targets the text names and listed theorems are drawn; the rest are
counted under the source's own kinds. Opens on Leibniz's series (#26).
[Open the page](boundary.html) · findings sections 7 and 14.

## Witness paths by library area

[![Witness paths for Basel: one strip per path, cells colored by library area](../../../assets/screens/mo-010c-strips-light.png#only-light)](strips.html)
[![Witness paths for Basel: one strip per path, cells colored by library area](../../../assets/screens/mo-010c-strips-dark.png#only-dark)](strips.html)

For Basel (#14) and Leibniz (#26), one shortest reference path to each
listed theorem reached, step by step, colored by where each step sits in
its library. Steps the source text names are outlined.
[Open the page](strips.html) · findings sections 5, 6 and 15.

## One theorem as a tool for another

[![Four tool pairs: references from each proof's own part to its tool, set.mm and Mathlib](../../../assets/screens/mo-010c-toolpairs-light.png#only-light)](toolpairs.html)
[![Four tool pairs: references from each proof's own part to its tool, set.mm and Mathlib](../../../assets/screens/mo-010c-toolpairs-dark.png#only-dark)](toolpairs.html)

Four pairs where one listed theorem is used to prove another: how many
references separate each proof from its tool, in each library.
[Open the page](toolpairs.html) · findings sections 12 and 16.

## Sources

set.mm is released under CC0 and Mathlib under Apache 2.0. Credit is shown
as each source records it: set.mm contribution notes, and Mathlib module
headers, which name a module's authors rather than each declaration's.
