# GIO-003 / G6-F12-B — literal physical graph and expected edge count

Frozen parent [#828](https://github.com/definitely-stable/Mathlab/pull/828) HEAD ddc2b99daca7547d033d44bf686cabe7c23233e3: specialist #46817919353 (job #143244098390), F4 #46817919358, INDEX #46817919448, Research #46817919375 all SUCCESS. Actual kernel log confirms 15/15 F12-A declarations with only propext, Classical.choice, Quot.sound. New stacked Draft only.

## Actual graph
For a fixed CORE C of original incidences and an outcome omega of the F11 selectorLaw, define the simple graph on the actual physical vertex type X × Y. Distinct physical endpoints v,w are adjacent exactly when there exists a selected original owner a with point-label pair f(a.point)={v.x,w.x} and line-label pair g(a.line)={v.y,w.y}. No new randomness. Both typed pairs cross their respective global cuts by F11's ownerSelected predicate. This implies no loops, symmetry, and the explicit two Boolean proper colorings (either coordinate gives a bipartition). Extra unused physical vertices may be isolated.

## Literal edge counting
Orient each unordered physical edge from point bit false to point bit true. The orientation is unique because endpoints have different point bits. For each selected owner with two distinct labels of each type, enumerate its two oriented diagonals ((x0,y0),(x1,y1)) and ((x0,y1),(x1,y0)), where x0 has point bit false, x1 true. They are distinct because y0 != y1. This enumeration is derived from the exact unordered labels and does not change the selector. The finite sets of oriented diagonals for distinct owners are disjoint by F10 physical_owner_unique under separate pair-injectivity of f and g. Their union has exactly 2 * |selectedOwners| elements. Prove a bijection from this union to the literal Mathlib graph edgeFinset using Sym2: the swapped orientation cannot be in the union, and every graph edge has one orientation by the point-bit coloring. Thus pointwise for EVERY outcome,
`m(G_omega)=2|C_omega|`.
No replacement of the actual graph count by an unverified owner count.

## Exact expectation
The count is the finite sum of real indicators of the selectedEvent of F12-A, doubled. Each indicator is integrable on the actual probability law by the F12-A event measurability and probability normalization. Its integral equals the true event probability in real numbers. F12-A gives exactly 1/[4(1+d_a)] for every original owner a, with d_a the degree in the original CORE conflict graph. Finite integral linearity, not independence of winner events, yields
`E[m(G_omega)] = 2 sum_a 1/[4(1+d_a)] = W_C/2`.
Empty CORE is allowed. All pair-size hypotheses are quantified over actual owners; injectivity is required on the two original label maps for physical edge uniqueness.

## Acceptance and limits
17 named candidate Lean declarations, pinned hosted kernel compilation of F4–F12A and this file, complete strict axiom ledger. No formal acceptance until exact-head CI. This slice is about the literal graph and expectation, not the physical maximum-degree bound, absence of improper short paths, spectral moment trace identities, Jensen, six-motif correspondence or full T3. Next formal step: transfer F11 proper-path survival to actual adjacency, establish local degree bound and finite walk-count integrals before Jensen and trace estimates. No main/ancestor mutations or merge.
