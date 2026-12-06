# Frontier 2026 C2-D6-general — critical-density obstruction and arc-book extraction

**Status:** RESEARCH_INPUT / ABSTRACT_CRITICAL_DENSITY_NO_GO / CONDITIONAL_LITERAL_D6_BOOK_GATE. Parent #863 at a0fcf2052856a70fcebd093caba34713e2091d8a; prior exact-head CI 19/19 SUCCESS, independent acceptance pending. Related #791, #792, #793, #794, #795. No main/GIO proof change, no universal container or ASET exponent claim, no external proof reproduction, Lean or Rust authorization.

## 1. Why ordinary HEAVY is a separate mathematical problem

Parent C2-D6 gives structural containers under concentrated heavy mass |Q|=O(r^(3-epsilon)) and E_Q>=r^4/8. With |Q|=Theta(r^3), its graph density alpha=m/n^(4/3) may only be a large fixed constant. The asymptotic small-p conclusion then does not follow. We distinguish the abstract graph obstacle from the actual GQ-derived physical graph.

Morris–Saxton, *The number of C_{2l}-free graphs*, [arXiv:1309.2927](https://arxiv.org/abs/1309.2927), DOI [10.1016/j.aim.2016.05.001](https://doi.org/10.1016/j.aim.2016.05.001): primary abstract/metadata checked again; its balanced supersaturation theorem is the parent method. Campos–Samotij [LIT-368 publisher](https://link.springer.com/article/10.1007/s00493-026-00214-1): primary abstract/metadata checked again. This slice does not independently replay either full proof. The structural conditional transfer below uses only the previously stated Theorem C input gate, subject to independent review of that gate. The NO-GO is self-contained and does not use either theorem.

## 2. A critical-density graph obstruction, with actual GQ as BASE only

Take an actual equal-order GQ(r,r), for example the existing symplectic dyadic family, with bipartite incidence graph G0, girth at least eight, degree d=r+1, v=(r+1)(r²+1) vertices of each type, m0=vd flags. Fix integer b>=3 independently of r. Replace each vertex by b independent clones, and each original edge by the complete bipartite bundle K_(b,b). Call the simple bipartite graph G_b. Bundle IDs are the original edges of G0, and the graph edges of G_b are distinct. These cloned graph edges are NOT Mathlab original flags or actual physical diagonals.

Then n=2bv=Theta_b(r³), m=b²m0=Theta_b(r⁴), maximum degree b(r+1)=O_b(r). The critical density
    alpha = m/n^(4/3) = (b^(2/3)/2^(4/3)) d/v^(1/3)
tends to b^(2/3)/2^(4/3) as r grows; choose b large enough to exceed any fixed density threshold, while keeping b fixed for the family.

### 2.1 Robust cycle count

For each original left vertex p, take its first three clones and the first clone of every original neighbor. This yields a K_(3,d) subgraph, edge-disjoint from those belonging to other left vertices. These auxiliary stars may share right vertices, which is irrelevant to edge disjointness. Delete any set Z of at most floor(m0/4) blown-up edges. For a fixed left star, call a leaf intact when all three of its edges remain. Each non-intact leaf consumes a distinct deleted edge within that star. Therefore at most v/2 stars can have fewer than floor(d/2) intact leaves (such a star loses more than d/2 leaves). For d>=6, at least ceil(v/2) stars each contribute at least binom(floor(d/2),3) distinct C6, choosing three intact right leaves and one fixed cycle on the resulting K_(3,3). Distinct triples and left stars give distinct cycle edge sets. Thus
    C6(G_b minus Z) >= ceil(v/2) binom(floor(d/2),3) = Omega(r^6).
The deletion budget is Theta_b(m), and the bound is asymptotic; small r with d<6 has zero from this formula, not a contradiction.

### 2.2 Every cycle repeats a base bundle

Project a simple six-cycle in G_b onto its original base vertices and edges. This is a closed walk of length six in G0. If its six base edges were distinct, it would be a closed trail containing a simple cycle of length at most six, contrary to girth at least eight. Hence every C6 in G_b contains two distinct blown-up edges in a common original bundle.

For ANY nonempty selected family F of cycles (no regularity requirement), assign each cycle one such pair. There are exactly m0 binom(b²,2) candidate pairs. It follows
    Delta_2(F) >= |F|/[m0 binom(b²,2)]
               = (2/(b²-1)) |F|/m.
Thus no asymptotically vanishing p with fixed multiplicative constant can satisfy the usual Delta_2 <= C p |F|/m. This blocks even small subfamilies. For an average-local-codegree approach define d2(e)=max_(f!=e) d_F({e,f}). Since a bundle contains b² edges, sum_e d2(e)>=2|F|/(b²-1) by charging all within-bundle pair incidences. Normalizing by total degree 6|F|, the order-two contribution before conventional constant factors is >=1/[3(b²-1)], which divided by p diverges as p->0. This obstruction concerns the usual degree criteria, not every possible formulation of hypergraph containers.

### 2.3 Stronger entropy obstruction to any constant-shrink cover

Choose one blown-up edge independently and uniformly from each bundle, forming a random transversal S of size m0. Each such S is C6-free by Section 2.2. For any proposed container C subset E(G_b) with |E\C|>=eta m, where 0<eta<=1 is fixed, write c_i=|C intersect bundle i|. Exactly
    Pr[S subset C]=product_i (c_i/b²)
                  <= exp(-sum_i (b²-c_i)/b²)
                  <= exp(-eta m0).
Any collection covering all C6-free edge sets must therefore contain at least exp(eta m0) containers of that shrink, by the union bound. In particular log count >=eta m0=Omega_b(r^4); a subexponential constant-shrink cover is impossible on this family, even allowing arbitrary nonconstructive containers. More generally the lower bound is |E\C|/b² in the log for a common omission budget.

This is a graph-level strengthening of the abstract six-uniform block obstruction in C2. **It is not a counterexample to GIO**: we have not represented these clone vertices by the two minimal typed alphabets, or their blown-up edges by distinct genuine flags with the exact incidence/rectangle constraints. The one-edge-owner lift alone cannot be reversed. Any attempt to deduce an all-case GIO NO-GO from this construction is invalid. No claim of novelty relative to the general literature.

## 3. A literal D6 path-book gate that avoids assuming graph degree or concentration

For actual fixed complete pair-injective typed maps and available original flags A, use only genuine historical D6 sixsets and their unique physical simple C6 up to reversal and rotation, verified by the accepted source inverse. Let F0 be any simple family of these sixsets. In particular the family may be the output of a previous robust degree extraction or a selected subset in large-D6/HEAVY; membership must be literal, not a cloned graph.

For l=1,...,5 and ordered physical corners u,v, let P_l(u,v) be the number of DISTINCT directed length-l contiguous arcs of cycles of F0 with these endpoints. Count distinct complete path tuples, not the number of cycles using a path. Every arc is proper in the typed coordinates. Include both directions; P_l(u,v)=P_l(v,u). P_1<=1 by physical simplicity. This definition may be much smaller than the full physical path count, and includes only arcs actually present in F0.

Choose positive integer capacities B_l, with B_1=1. A bad l-book has P_l(u,v)>B_l. Remove each cycle containing ANY arc in a bad book (use the frozen original F0 books, not recomputed after deletions). Let F_good be the retained original sixsets. Define
    W_l = sum_(u,v:P_l(u,v)>B_l) P_l(u,v) P_(6-l)(u,v).
Every removed cycle due to length l supplies at least two distinct ordered complementary path pairs (the two directions of its bad arc). Each such pair determines at most one unordered simple cycle when the interiors are disjoint. The product may also include incompatible paths, which can only increase the bound. Therefore
    |F_good| >= |F0| - sum_(l=2..5) floor(W_l/2).
Also compute exact union loss and the sharper per-length loss from actual cycle membership in the finite reference. Length 1 never causes a loss. No inequality asserts that W_l is small on arbitrary GQ.

## 4. Codegree proof for retained cycles

Fix j distinct original owner IDs, 1<=j<=5. Put them into distinct cyclic edge positions in at most (6)_j ways and choose one of two physical edges and one of two orientations per ID, at most 4^j. Inconsistent fixed adjacencies give zero. All missing edges lie in g nonempty cyclic runs, 1<=g<=min(j,6-j), of lengths l_1,...,l_g with sum 6-j. Their endpoints are fixed by the selected edges. For a retained cycle each such run belongs to a frozen book of size <=B_l. Thus the product of those capacities bounds the number of completions (overcounting is harmless). Original six-ID cycle inverse makes the lift injective. Consequently
    Delta_j(F_good) <= (6)_j 4^j max_(1<=g<=min(j,6-j), sum l_i=6-j) product_i B_(l_i).
Delta6<=1 by simplicity. This proof works in the full paired physical graph, not just a one-edge-owner block, and does not require bounded maximum degree.

Put u=floor((r²)^(1/5)), B_1=1, B_l=K_l u^l for l=2..5 with fixed positive integer K_l. The maximum gap product is O(u^(6-j)), since u>=1 and the total length is 6-j. If |F_good|>=c r^6 for constant c>0 and original N=Theta(r^4), all six target exponents (2,8/5,6/5,4/5,2/5,0) hold simultaneously. By the same exact conditional Theorem C gate as C2-mixed, with B>=6 fixed and tau=1152B/u<1 eventually, this gives a structural D6-free one-step cover on all original IDs, log count O(r^(18/5) log r), with constant-fraction shrink. No upper bound on |F0| is required; if |F_good|>Theta(r^6), the relative input gate becomes easier, or truncate to ceil(c r^6) while retaining codegree upper bounds. It also suffices to find a retained subfamily of the required size by another algorithm.

The missing analytic statement for ordinary HEAVY/large-D6 is a uniform positive lower bound for good cycle mass, e.g. a bound on the four W_l in this exact model, possibly after first selecting F0. Large number of cycles, ordinary graph density, first degree, or maximum physical degree alone do not prove this. Section 2 rules out such a generic graph-only argument. A future geometric proof must use actual typed symbol intersections, incidence constraints and the exact book distributions. Finite tests are a falsifier and a diagnostic, not asymptotic proof.

## 5. Next decisions and evidence

- Keep concentrated HEAVY #863 and small-D6 LOW #861 unchanged as conditional proof candidates. General HEAVY and large-D6 remain OPEN in actual Mathlab.
- Prioritize geometry-specific weighted book tail estimates (especially lengths 2 and 4 and the complementary product) or an alternative structural entropy argument. The new arc-book interface provides a precise sufficient gate, not a circular claim of success. Separately pursue actual signed coefficient transfer / C3 conflict-free packing without waiting for a universal container theorem.
- Reference `research/frontier_c2_d6_general.py`: explicit clone-bundle counterexample on genuine base GQ, exact transversal probability and codegree obstruction arithmetic, proper original D6 book selection, exact loss and gap-product bounds. `research/test_frontier_c2_d6_general.py`: independent bounded base-girth and transversal checks, literal star-cycle deletion counts, pair-codegree lower bound, exhaustive small bundle probability examples, genuine D6 source/physical census, all six codegrees and exact arc loss. No exhaustive large blow-up C6 census or numerical external theorem constants.
- Hosted exact-head Research/INDEX and independent analytic review mandatory; no canonical bibliography changes. Prior source-theorem provenance statements are not upgraded beyond the actual checks in this slice.
