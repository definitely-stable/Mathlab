# GIO-003 / G6-F13-C1b — actual trace and simple cycle classes

Frozen parent [#832](https://github.com/definitely-stable/Mathlab/pull/832) exact HEAD 5b87aae6e3bcad3553e87acafd76dc2ef26f4104. All four PR gates SUCCESS: specialist #46938887820 (job #143667729445, 18/18 standard-axiom-only declarations), inherited F4 #46938887771, INDEX #46938887975, Research #46938887834. Additional specialist push #46937585494 SUCCESS. New stacked Draft only.

## Actual closed sequence / Walk bijection
For any positive n, use actual Mathlib walks of length n with equal start/end, indexed by their start vertex. A walk determines the sequence of its getVert values at Fin n. Cyclic closure follows from adj_getVert_succ and the endpoint at n. The sequence determines the root at zero and the whole walk by ext_getVert_le_length (the last vertex is the root). Conversely a closed sequence gives a periodic natural-indexed vertex sequence. Build a genuine walk by appending one adjacent edge at a time; prove its length and all getVert values through n. Since the periodic n-th vertex equals the initial vertex, copy its endpoint to obtain an actual closed walk. This is a bijection, not an assumed counting identity. Fintype.card_sigma and Mathlib adjMatrix_pow_apply_eq_card_walk identify the count W_n with the literal real adjacency trace for every positive n. No graph coloring or connectivity is needed for this identity.

## Actual unoriented six-cycles
The twelve index permutations are parametrized by (i,b):Fin 6 × Bool, taking j to i+j or i-j. Both preserve closed adjacency (reverse uses symmetry), and preserve injectivity. Evaluation at 0 and 1 distinguishes all parameters because 1 != -1 in Fin 6. Composition and inverse are explicit. For an injective rooted sequence, its orbit has exactly 12 elements. If two orbits meet then they coincide, by closure and inverse, so distinct orbit sets are disjoint. Define cycleClasses G as the finite image of rootedSix G under the orbit map. Its union equals rootedSix G, and each orbit has cardinality 12. This is the ordinary unoriented simple cycle notion: cyclic order up to rotation/reversal, not the set of six vertices, and chords need not be absent. No additional divisions or assumed regular fiber sizes. Thus R_6=12 C_6 with C_6 the actual cardinality of cycleClasses.

## Integrated result
F13-C1 now gives the candidate deterministic inequality for finite properly Boolean-colored simple graphs of degree at most D:
`trace(A^6) <= 12 C_6 + 6 D trace(A^4)`.
The selected frozen CORE corollary uses the same sampledAdj as F13-B, the proven F12-B point bit coloring and F13-A degree cap, not an abstract surrogate or additional source hypotheses.

## Acceptance and next
30 named candidate declarations, exact hosted Lean 4.34.0 / pinned Mathlib, strict full axiom ledger. PENDING exact-head specialist, INDEX, F4, Research. Next F13-C2: use Cauchy on A and A^3, identify trace(A^2)=2m with literal edgeFinset, and F4 sixth_walk_young to obtain trace(A^6)<=24 C_6+72 m D^2. The expectation bound, actual D6 inverse/cut probability and source mass budgets remain separate obligations. No full T3 or ASET claim, no ancestor/main mutation or merge.
