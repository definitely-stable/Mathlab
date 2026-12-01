# GIO-003 / G6-F11 — global typed cuts and proper-path survival

Parent: #826, exact HEAD 94f9dda1d1e0f28bb5f51f6fc4be5a66b0802d8f. Four exact-head checks SUCCESS. Specialist #46725261425, job #142921332133: all 12 F10 declarations audited with only propext, Classical.choice, Quot.sound. New stacked Draft only.

## Exact model
For a fixed CORE C of original incidences and finite typed alphabets X,Y, use the fixed product probability law
`mu_C × (mu_X × mu_Y)`, each factor the finite iid real uniform product law of F7. Define the bit of a real coordinate as 1 iff it is greater than 1/2. Thus each typed symbol has one fair bit, independently across different symbols and across types and independent of all owner priorities. The typed arrays are separate even if X=Y. The underlying real arrays are merely a concrete realization of global fair bits; no resampling per edge/path. All input paths and label maps are fixed.

## Exact cut probability for a proper path
For a typed injective sequence z:Fin(n+1)→A, a cut succeeds iff every consecutive pair receives different bits. Such an assignment is exactly one of two alternating patterns determined by the bit at position zero (proved by finite induction). They are disjoint, including n=0. Each pattern is a cylinder on the n+1 distinct actual symbols in the image of z, with unrestricted unused symbols. Each cell has true uniform measure 1/2, by the explicit restricted Lebesgue law. Product measure gives (1/2)^(n+1) per pattern. Add the disjoint masses to obtain 2^(-n), not by claiming the overlapping edge events independent. For the two typed arrays the joint probability is 4^(-n).

## Actual path owner selection
A retained original owner a is selected iff it is a strict local minimum of J_C and its point and line label pairs both cross their respective global cuts. This single predicate governs both physical diagonals of the owner. For a path with exact unordered pair labels, the conjunction over its original owners is exactly the product event: all owner minima, all consecutive point cuts, all consecutive line cuts. The proof does not assume pair-injectivity for this event identity; F10 provides separate uniqueness of physical owners when the maps are injective. For a proper path, F10 gives distinct original owners and the priority probability lower bound on the same global law. Multiplication by the independent cut probability yields
`Pr(path owners selected) >= 4^(-n) product_{a in S} 1/(1+deg_J(a))`.
If degrees ≤K, the exact cardinality |S|=n and termwise monotonicity give
`Pr(path owners selected) >= 4^(-n)(K+1)^(-n)`.
The Lean bound expresses the product using ENNReal.ofReal of the degree factor and half^n * half^n (half = ofReal (1/2)). In particular q2=16(K+1)^2, q3=64(K+1)^3. No finite-size cap on n. Edge-case n=0 is included.

## Acceptance and scope
18 named candidate Lean declarations. Exact-head hosted CI must compile all inherited files and F11, require a complete matching axiom ledger, and reject admitted steps or axioms outside the standard three. No full T3 claim. The actual physical selected graph, exact one-owner marginal via uniform minimum, edge expectation W_C/2, Jensen, trace counts, C6 inverse, source geometry and HEAVY/LOW remain separate formal obligations. This slice is about path-owner survival, not a fully formalized adjacency matrix or ordinary graph supersaturation. No ancestor/main mutation or merge.
