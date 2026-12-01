# GIO-003 / G6-F9 — Graph-local-minimum probability closure (candidate)
Parent: #824 at 1f1584a72150927a038377bcfe946035a9a42449; four exact-head checks successful. This is a separate stacked Draft on the parent branch. Issue #793 remains open.

## Statement
Let G be any finite simple graph on the actual owner IDs V and S an independent finite subset. Split the labels into S and its complement. Sample one independent continuous uniform priority per original vertex (the product of the two finite product laws). Assemble priorities on V. Let E be the event that every v in S has priority strictly less than every graph neighbor. Then
`Pr(E) >= product_{v in S} 1/(degree_G(v)+1)`.
No assumption of independent winner events; no restrictions on common neighbors, graph size, or minimum degree. Empty S, isolated targets and non-neighbor competitors are allowed. The split law is the actual probability space used by the theorem; a separate pushforward equality to the unsplit Measure.pi law is not asserted by the Lean statement.

## Proof
1. The event is the intersection of measurable strict coordinate comparisons for every cross adjacency. Independence of S implies this is exactly the original graph local-minimum event, not merely a surrogate.
2. With target tuple t fixed, the fiber is the product cylinder of sets A_j={u: every adjacent target i satisfies t_i<u}. Apply Tonelli (Measure.prod_apply) and finite product measure (Measure.pi_pi). This takes the direct-fiber route to F8's disintegration, avoiding measurable selection of an argmax. For an empty neighbor set A_j is the entire real line.
3. For nonempty neighbor set choose an attained largest priority t_i (only inside the fixed fiber argument). On the unit cube its tail is 1-t_i. The product of all adjacent target factors in [0,1] is at most that factor by F5. Multiply across distinct competitors. F6 reindexes the rectangular product into product_i (1-t_i)^d_i, with d_i counting distinct external neighbors.
4. The product target law is supported on the unit cube with mass one. The lower function is measurable, nonnegative almost everywhere and bounded by one almost everywhere; hence integrable. Convert the real integral to an ENNReal lintegral; apply monotonicity almost everywhere. F7 gives the genuine product integral = product_i 1/(d_i+1). The F7 and F8 marginal laws are definitionally identical restricted Lebesgue measures.
5. Every graph neighbor of an independent target lies outside S. The bijection from external neighbor subtype to original neighborFinset proves d_i = SimpleGraph.degree. Thus the final statement has actual graph degrees rather than arbitrary numeric inputs.

## Acceptance and scope
The submitted Lean code is a candidate until all named declarations compile and exact-head GitHub-hosted CI passes. The workflow compiles the actual inherited F5–F8 files as dependencies, checks every named F9 declaration and archives the axiom audit. No admitted steps or additional axioms allowed. No main/ancestor mutations, no full T3 formalization or originality claim for this classical-style probability inequality. Even a successful F9 does not establish the six-ID source inverse or formal HEAVY/LOW transfer. A separate consolidation audit is needed before merging.
