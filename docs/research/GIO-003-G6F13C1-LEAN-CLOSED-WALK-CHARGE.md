# GIO-003 / G6-F13-C1 — rooted closed six-walk backtrack charge

Frozen parent [#831](https://github.com/definitely-stable/Mathlab/pull/831) exact HEAD 8941a5d8b151c194c7ba2f38b48d85af71cd17bd: specialist #46896237612 (job #143513278661), F4 #46896237477, INDEX #46896237579, Research #46896237626 all SUCCESS. Actual kernel ledger confirms all 25 F13-B declarations with only propext, Classical.choice, Quot.sound. New stacked Draft only.

## Actual closed sequence counts
For a finite simple graph G, closedSeq G z is adjacency of z(i),z(i+1) for every cyclic index i:Fin n. Define W_n as the cardinality of the finite set of such rooted oriented sequences. R_6 is the cardinality of the subset of injective closed sequences. These are literal finite sets, not assumed matrix traces, and no quotient by rotation or reversal is used. A proper Boolean coloring is explicit (both endpoints of every edge have different colors), as already proved for the selected physical graph.

## Cover of noninjective six-sequences
Suppose z is not injective. For two equal vertices the cyclic gap cannot be 1 or 5 by looplessness, and cannot be 3 by the proper two-coloring (three edge color changes). A gap 2 or 4 is a backtrack of the form z(i)=z(i+2), after reversing the choice of starting position in gap 4. Thus every closed six-sequence is either in R_6 or belongs to at least one of the six badAtFinset sets. This is a union cover, not a disjoint partition; repetitions with multiple backtracks may be counted multiple times only in an upper bound.

## Fixed position charge
Rotate to the prescribed position i:Fin 6, an injective change of root preserving cyclic adjacency. A backtrack at zero has z0=z2. Erase the two-step return and record the middle vertex: map z to (w,t), where w=(z0,z3,z4,z5) and t=z1. Then w is an actual closed 4-sequence and t is an actual neighbor of its root. Recover the rotated original exactly as (w0,t,w0,w1,w2,w3), hence the map is injective on the fixed-position bad set. The target finite set is the union of actual neighbors over closed 4-sequences. If all degrees are <= D, its cardinality is <= D W_4 by finite union and image cardinal bounds. Consequently each fixed position contributes <= D W_4 and the six-position union contributes <= 6 D W_4.

## Result and physical specialization
The candidate theorem is the literal natural-number inequality
`W_6 <= R_6 + 6 D W_4`.
It holds for every finite simple graph with a proper Boolean coloring, including empty vertex or edge sets. The selected frozen CORE specialization discharges the coloring and degree cap using F12-B physical_graph_two_cuts and F13-A frozen_core_degree_bounds; it assumes neither bipartiteness nor the degree cap as new source premises.

## Acceptance and explicit remaining obligations
18 named candidate Lean declarations. Exact-head hosted workflow compiles F4–F13B and this file, checks all named axioms and rejects proof holes. Acceptance PENDING kernel CI.
Next F13-C1b: establish W_4=trace(A^4), W_6=trace(A^6) for the actual adjacency matrix and R_6=12 C_6 for the literal unoriented cycle count (or a proved equivalent canonical representation). This slice deliberately does NOT assert these bridges. Then F13-C2: matrix Cauchy and Young yield trace(A^6)<=24 C_6+72 m D^2. Source D6 inverse and mass budgets remain separate obligations. No full T3 or ASET claim, no merge or main/ancestor mutations.
