# Independent assessment

OpenAI Codex (GPT-6) completed this assessment on 2026-12-23.
I had no prior project information and consulted no other conversations.
I used only the supplied instructions, candidate text and response template.
External links were outside the authorized scope, so I did not open them or test access.
I used no external references or proof assistant.

I read the statements and judged the rows individually.
I used PowerShell and JavaScript to display the packet, organize my judgments by ID, expand answer abbreviations, write and check the CSV, and compute checksums.
I used a patch to create these notes.
No answers were inferred from declaration names.

## Reading conventions

I compared within libraries and ignored local definitional bindings when comparing assertions up to renaming.
This affects PS05, PS08 and PS11.
I treated explicit assertions of infinitude for the full prime set as naming the theorem.
I did not count unboundedness alone, a named distribution theorem, or a declaration identifier as that attribution.
I treated derivatives without continuity, volume, fixed points, walks and pseudoprimes as different results.
I found no further declaration to add and have no objection to the exclusions.

I held the function, specified domain of interest and value order fixed for same-object comparisons.
I tested conclusions on arbitrary functions, retaining side conditions such as limits but dropping continuity.
Changes must preserve continuity on continuous inputs.
I allowed rules parameterized by the given bounds, points and target, including a family of segment applications for a range assertion.
The packet leaves some ambiguity about such families and about adjoining a second function.
I counted adding a constant comparison function as a change.

## Rules used in the CSV

- **D** sends S to the positive integers m with m ≤ s for some s in S.
  This is defined even for the empty set and does not test infinitude.
  On unbounded input it gives every positive integer.
  This explains why a changed reverse link can coexist with a strictly stronger distribution assertion.
  In the reverse direction for PS02, D supplies the finite window.
  Toward the reference I discounted artificial encodings that simply test the desired conclusion.
- **C** restricts the domain as indicated and clips values to the closed span of the endpoint values, using that span as codomain.
  Use min and max in the original order and dualize afterward where indicated.
  The operations are continuous since preimages of open rays are open, empty or universal.
  Strict interior targets survive unchanged and endpoints already have witnesses.
  With increasing endpoint values the least and greatest inputs now attain the two extremes, giving the required filter limits.
  Falling endpoints give an empty directed target and equal endpoints need no argument.
- **B** chooses bracketing points for each target and uses the closed segment between them.
  Tail conditions allow points sufficiently far toward each end, since finitely many eventual constraints hold together on a proper filter.
  Sort by input and dualize the value order for a falling bracket.
  Restriction and order duality preserve the required continuity.

For preconnectedness I used the elementary interval argument.
A separation between two ordered points would give a supremum of the left point's side within their segment.
Closedness puts it on that side, below the right point, and relative openness and density then give a larger point on the same side.
Point filters at members are proper and converge under any function to its value there.

## Limitations and uncertainty

A rising or falling jump means a two-valued step on a real interval missing the midpoint.
The opposite directed claim is vacuous.
A spike has equal endpoint values and one different interior value, so endpoint coverage need not give coverage between arbitrary points.
For whole-space claims even a missing interval value can be supplied elsewhere.
For tail claims a bounded function into the reals need not have the required limits, and an arbitrary ray need not itself be a closed bounded segment.

I used unsure where I could identify an obstacle but could not exclude other uniform changes.
In particular preconnectedness alone supplies no parametrized segment between two points.
This obstructs B without proving that every possible reduction fails.
The packet omits some ambient declarations, so I relied on the stated conventions and accompanying descriptions, including positive moduli and the interpretation of complex continuity in VS05.
These are mathematical judgments, not formal proof checks.
