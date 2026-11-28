# GIO-003 frontier checks for T3 and the Lean selector

These checks use the frozen F3 and F8 draft branches and the local graph selector developments F9 through F16. They preserve the scope of the paper's balanced-GQ theorem.

## T3 source certificates

F3 is a conditional transfer for a simple thick biregular incidence graph of girth at least eight, with fixed balance, quadratic Moore excess and two uniform spectral certificates. On a typed factor graph with adjacency $A$, let $P$ project off the constant vector. Require $W\succeq0$, $W\succeq P(A-\ell r I)P$, and a bound $Mr^4$ on $2\operatorname{tr}W$ plus the sum of the largest positive off-diagonal entries per row, with the row capacity determined by the minimal pair alphabet. Both sides of the geometry require a witness. [F3 statement and proof](https://github.com/definitely-stable/Mathlab/blob/e3ac1e432c1b0d6c3d1df835c3ac417c0365c7b4/docs/research/GIO-003-G6F3-STANDALONE-ORIGINAL-T3.md)

**GQ-PDS.** Take the published induced subgraph with $q(q^2-2)$ vertices on each side, obtained by deleting a perfect dominating set from the incidence graph of the order-$(q,q)$ parent. It is $q$-regular with girth at least eight. For $q\ge3$, set $s=t=r=q-1$. The excess over the fixed-degree Moore count $q((q-1)^2+1)$ on each side is $2q(q-2)=2(r^2-1)$.

If $B$ is the child's incidence matrix, it is a submatrix of the parent's matrix $B_0$. Extend a centered child point vector by zero. Its extension is centered on the parent, and the parent bound on $B_0B_0^\top$ there is $2q$ by the classical point SRG eigenvalue $(q-1)$ plus the degree $(q+1)$. Therefore

$$
\|B^\top x\|^2\le\|B_0^\top \widetilde x\|^2\le 2q\|x\|^2 .
$$

The child point adjacency is $BB^\top-qI$, since girth excludes multiple common lines. Both the centered point and centered line spectra are bounded above by $q\le2r$, using the same argument for the dual. Thus $W=0$ works on both sides with $(b,C,\ell,M)=(1,2,2,0)$. This uses the actual induced source and its parent. [Abreu et al., Theorems 1.2(ii) and 1.3](https://arxiv.org/pdf/1111.3279v1) · [Mathlab G6-E1](https://github.com/definitely-stable/Mathlab/blob/d82b8d78/docs/research/GIO-003-G6E1-PDS-SUBGQ-INTERLACING.md)

**Wenger $W_2(q)$.** The source has $q^3$ vertices on each side, degree $q$ and girth at least eight. With $s=t=r=q-1$, its excess is $2q(q-1)\le3r^2$. Theorem 2.1 of Cioabă–Lazebnik–Li gives nontrivial adjacency eigenvalues of absolute value at most $\sqrt{2q}$ for this connected bipartite graph when $q\ge3$. Squaring gives the two typed incidence Gram spectra after removal of the principal direction. Subtracting $qI$ bounds both centered collinearity adjacencies above by $q$. The witness $W=qI$ has no off-diagonal loss and costs $2q^4\le11(q-1)^4$ since the worst ratio for $q\ge3$ is at $q=3$. Hence $(b,C,\ell,M)=(1,3,0,11)$ works. [Cioabă–Lazebnik–Li, Theorem 2.1 and girth discussion](https://arxiv.org/pdf/1402.3341v1) · [Mathlab G6-D7](https://github.com/definitely-stable/Mathlab/blob/4d7cd8f8/docs/research/GIO-003-G6D7-LOCAL-PSD-ROWTOP.md)

These are two existing source families that satisfy the stated F3 hypotheses. This comparison verifies the bridge to the actual incidence geometries and the uniform constants for both types. A new T3 result would require a materially weaker source condition or a new qualifying family beyond the previously established cases. [Issue #793](https://github.com/definitely-stable/Mathlab/issues/793)

## F9 graph specialization of the F8 probability result

Fix an actual finite simple graph $J$ and an independent target set $S$. Use as competitors the subtype

$$
\mathcal K=\{j\notin S:N_J(j)\cap S\ne\varnothing\},
$$

and use the subtype $S$ for target indices. The target and competitor sets are disjoint, and omitted vertices are adjacent to no target. Restricting the one global independent priority array to these two sets gives the product law used in F8. For every competitor define

$$
m_j(u)=\max_{i\in N_J(j)\cap S}u_i .
$$

The maximum is over a nonempty finite set and is measurable. The event that every target is a strict local minimum is exactly $\bigcap_{j\in\mathcal K}\{U_j>m_j(u)\}$. Both implications follow by passing between each neighbour constraint and the finite maximum. The hypothesis that $S$ is independent is what puts every target neighbour in $\mathcal K$. In the product of pointwise lower bounds, each $1-u_i$ occurs exactly $d_J(i)$ times. This is a finite reindexing over incident target–competitor pairs, including degree zero.

The local branch `build/gio003-f9-graph-selector` at `ea02db5ce73e14efdea029d8e2fea6b54eab8f11`, based on F8, now formalizes the literal graph-event equivalence, measurable finite maxima, the law of the two restricted arrays and disintegration under the original full-vertex priority law. The declaration `global_local_minima_disintegration` in `formal/gio003_f4/Gio003F9.lean` passed the local Lean 4.34.0 check with the pinned Mathlib revision. [F8 hosted check](https://github.com/definitely-stable/Mathlab/actions/runs/45569067261) · [Formalization issue #796](https://github.com/definitely-stable/Mathlab/issues/796)

## F10 degree-product and degree-cap bounds

Local commit `008cae43fafbc25e26f8f43258b1a07221a772cd` on `build/gio003-f9-graph-selector` proves the bounds

$$
\Pr(S\subseteq\operatorname{Min}_J)\ge\prod_{i\in S}\frac{1}{1+d_J(i)}\ge(K+1)^{-|S|}
$$

under one independent uniform priority array on all vertices of $J$, with $K$ bounding the degrees of the independent targets. The statements `global_local_minima_lower_bound` and `global_local_minima_lower_bound_of_degree_le` are in `formal/gio003_f4/Gio003F10.lean`. The degree comparison uses the target priorities being in $[0,1]^S$ almost everywhere and Lean’s almost-everywhere integral monotonicity.

`lake build Gio003F10` passed locally. The audited declarations rely on `propext`, `Classical.choice` and `Quot.sound`. The Lean coverage reaches the priority bound in Lemma 2. F11 adds the two symbol cuts and their joint law with the priorities.

## F11 global cuts and path survival

Local commit `72c4f94adfac75193d1fdfacd8aeef3742240fdf` on the same branch constructs the two global fair cuts independently of the owner priorities. For a path of length $n$ with distinct symbols in both coordinates, the cut factor is exactly $4^{-n}$. With distinct independent owners of degree at most $K$, the combined probability is at least $(4(K+1))^{-n}$. For a proper six-cycle the two cuts alone retain it with probability $1/1024$.

`lake build Gio003F11` succeeded locally and the six checked declarations use the same three standard axioms. The Lean theorem takes the physical corner sequence, distinct owners and conflict-graph independence as hypotheses. F12 supplies the owner-independence hypothesis from the physical path model, and F13 proves the expected-trace bound.

## F12 and F13 proper paths and expected trace

Local commits `4926046f9160c8810e5474d8112231436a34f608` and `4a3c1f35bed47b0ca7d2e420edfde8eb206d64d8` are on the same branch. F12 proves that a proper path in the physical graph has distinct original point and line factors and independent owners in the conflict graph. It applies the shared law to finite path families and sums the second moments over ordered endpoint pairs. F13 recovers the unique owner assignment for every proper corner sequence, includes the full finite path family, and bounds the surviving counts by the walk counts of the actual selected graph. It proves (6), with $q_i^2=[4(K+1)]^{2i}$, by the Frobenius trace identity and monotonicity of the integral.

Both Lean targets built locally with the pinned toolchain. These statements take the injective pair labellings and conflict degree cap as input. F14 supplies the pointwise six-walk decomposition.

## F14 pointwise sixth trace

Local commit `840d62ae53eba027af7bd8f56531f2920e39ea3a` in the same development proves $\operatorname{tr}(M_G^6)\le 12C_6(G)+6\Delta\operatorname{tr}(M_G^4)$ for the selected graph under physical degree cap $\Delta$. The first cut supplies the vertex colouring. Lean accounts for all six cyclic slots and proves exactly twelve rooted directed representatives per simple cycle modulo cyclic shift and reversal.

F15 supplies the original owner-set comparison, and F16 bounds the expected simple six-cycle count.

## F15 and F16 selected six-cycle expectation

Local commit `0f81a9921565212b9891e75d0047683d90dd5e2b` proves that the selected simple six-cycles are proper and that each set of original owners determines at most one unoriented proper cycle. The expected count is bounded by $|\mathcal D_A|/1024$ whenever the mapped owner sets of the core are contained in the ambient family $\mathcal D_A$. The count is the sum of survival indicators over the proper cycles in the full physical graph on the core flags. The target `Gio003F16` builds with the pinned toolchain.

The next step is to integrate the pointwise sixth-trace estimate and derive the expected fourth- and sixth-trace inequalities. The geometric projection, deletion and mixed-count estimates remain outside the Lean proof.

## Executed finite checks

For the local F9 revision above, both `lake env lean Gio003F9.lean` and `lake build Gio003F9` succeeded. The four audited declarations use `propext`, `Classical.choice` and `Quot.sound`. For F10, exact enumeration on $1{,}100$ labelled graphs on zero to five vertices checked the probability inequality for $13{,}225$ independent target sets and verified probability zero for $20{,}642$ target sets containing an edge.

- In a clean archive of F3 `e3ac1e432c1b0d6c3d1df835c3ac417c0365c7b4`, `python -m unittest discover -s research -p 'test_gio_t3f3_standalone_t3.py'` passed all 25 tests. These checks exercise the conditional transfer and its fixtures. [Pinned tests](https://github.com/definitely-stable/Mathlab/blob/e3ac1e432c1b0d6c3d1df835c3ac417c0365c7b4/research/test_gio_t3f3_standalone_t3.py)
- From the `research/` directory of a clean archive of `e1333191a5c263fba2b9a4d6bedbfde641e2b5d4`, run `python -m unittest -v` with these four selectors, each prefixed by `test_hyp105_original_harris_product_selector_referee.TestOriginalHarrisProductAllHReferee.`: `test_independent_all_abstract_five_owner_J_graphs_r2_r3`, `test_abstract_owners_in_J_conflict_are_not_Harris_association_scope`, `test_one_original_owner_priority_minimum_exact_degree_identity` and `test_three_owner_shared_outside_neighbors_give_strict_Harris_gain`. All four passed. The exhaustive five-owner test checks 1,024 graphs. These are finite probability checks on graph events. [Pinned selector tests](https://github.com/definitely-stable/Mathlab/blob/e1333191a5c263fba2b9a4d6bedbfde641e2b5d4/research/test_hyp105_original_harris_product_selector_referee.py)
