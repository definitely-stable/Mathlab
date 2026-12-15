# GIO-002 P4D.7f — saturated-pair spectrum and robust excess D6

Proof candidate, strict child of #960 exact HEAD 693734d9ccb9c15ca19cfc3fea16399ac834e929 (3/3 exact-head CI SUCCESS, 81 specialist tests). Original ZIP16838366318 SHA256 ac2e635170b3512ac2dd1f63f96046a3379f0ce264ca8fdfda520d22bf1736f5, member a2735e2a29217c5737fa0e8f9681481680ed7befbca6d88c3ad7af9dae231f67, CRC verified; independent cross-pair and path audit of all 29 profiles on original #959/#956 certificates reproduced 1357 clean projections, 4071 anchor incidences and 1105 actual BBo. No global rank-two theorem or external scientific acceptance.

## 1. Spectral pair-cover lemma for ordinary bipartite graphs

Let G be a finite simple bipartite graph with m edges, maximum degree D, adjacency matrix A, and C ordinary unoriented simple C6. Let F be a graph of forbidden unordered pairs of distinct edges of G, maximum degree h, and suppose at most T simple C6 avoid all F pairs. A forbidden pair is adjacent if its two edges meet at a physical vertex. For each directed two-path u--v--w with its edge pair in F, the number of cycles containing it is at most (A^4)_uw. Because A^4 is positive semidefinite, (A^4)_uw <= ((A^4)_uu+(A^4)_ww)/2. Reversal preserves the bad path list, and at most Dh such directed bad paths start at any u. Therefore the number B_A of simple cycles containing an adjacent forbidden pair satisfies

B_A <= h D tr A^4.

This is the key gain over a pointwise D^3 bound per adjacent pair. For a fixed unordered nonadjacent forbidden pair, orient each edge in four possible combinations and fix one as the first edge. The two gap lengths are (1,3), (2,2), or (3,1). A gap-one edge is forced; a fixed-end three-path has at most D^2 choices, and two fixed-end two-paths have at most D^2 choices together. Hence B_N<=12 D^2 |F|<=6 h m D^2. The two bad-cycle sets can overlap. No independence of pair events is needed.

Write X=tr A^6, Y=tr A^4. A non-simple closed six-walk in a bipartite graph repeats a vertex at cyclic gap two (a gap four is the reverse gap two); at most six positions can be charged. For each position the count is sum_v d(v)(A^4)_vv <= D Y. Thus X<=12 C+6DY. Spectral Cauchy gives Y^2<=2m X. Young's inequality yields X<=24 C+72 m D^2. This explicitly derives the trace envelope, not a pointwise claim that improper walks alone are O(mD^2). Now

C <= T+B_A+B_N <= T+18hmD^2+sqrt(48) h D sqrt(m C).

A second Young inequality gives the exact convenient sufficient bound

**C <= 2T+(36h+48h^2)mD^2.**

This holds also for h=0, empty graphs, or T=0. It is an upper bound on the entire C6 census when a bounded-degree pair relation covers all but T cycles, not a lower bound for arbitrary graphs.

## 2. Transfer to actual D6 of a paired GIO CORE

Assume a genuine paired CORE C_0 of at most n r^4 original owners, max physical degree d r and max source conflict degree K, all n,d,K fixed. This is the original #799 LOW CORE (or any actual subcore with these bounds), NOT the wider #956 sparse degree r^(13/11). Let F be any forbidden pair graph on these original owners with max degree h, and at most T actual D6 avoid F.

A single random selector keeps J-local minima of independent continuous priorities, uses two independent coherent fair cuts of the complete typed alphabets, and chooses one of the two physical diagonals uniformly per surviving owner. For a genuine D6 its six owners have distinct original point and line factors and hence no internal J edge. Conditional on their priorities u_i, a common outside neighbor avoids defeating them with probability 1-max u_i >= product (1-u_i), over its incident owners. Multiply over all outside neighbors and integrate independent u_i: all six survive priority filtering with probability >= product_i 1/(1+d_J(i)) >= (K+1)^(-6). The two global cuts preserve that rainbow cycle with probability 1/1024, and the six diagonal choices with probability 1/64. Thus each actual D6 survives with probability at least c_K=1/[65536(K+1)^6]. No independence between distinct cycle events is claimed. Every simple selected C6 is actual D6: gap-two typed repeats contradict J independence, gap-three repeats contradict coherent bit parity; paired owner and cycle inverse is unique as in #799/#954. One chosen edge per owner transfers the pair graph without any multiplicity. Therefore some selector preserves at least c_K times the original D6 count. Its edge count <=n r^4 and degree <=d r, and at most T cycles avoid F. Section 1 implies

|D6(C_0)| <= c_K^(-1)[2T+(36h+48h^2)n d^2 r^6].

All these assertions also hold after arbitrary owner deletion from C_0. This is a new bounded-CORE certificate: a bounded-degree pair cover plus a bounded exceptional mass implies bounded D6/r^6 even if the original adjacent codegrees themselves are large.

## 3. Joint saturated-owner/pair extraction

On the entire actual D6 family of C_0, greedily select at most T distinct sixsets subject to rank-one cap L1 and rank-two cap L2. If the target is missed, every unselected sixset contains a saturated owner or saturated pair. Delete saturated owners W; |W|<=floor(6(T-1)/L1). Restrict the saturated pair graph to remaining owners. Each such owner was used <=L1-1 times by the selected family; every occurrence contributes precisely five pair incidences. Each saturated partner costs L2 incidences. Hence h<=floor(5(L1-1)/L2). All D6 in C_0 minus W that avoid this pair graph are among the already selected sixsets, fewer than T. By section 2,

|D6(C_0 minus W)| <= c_K^(-1)[2T+(36h+48h^2)n d^2 r^6].

The code records the exact residual family, saturated pairs, actual remaining forbidden degree and exceptions, not just the numerical bound. The selected family is not claimed resilient. Successful extraction preserves rank-four O(r) and rank-five <=1 from #943/#939 on this same bounded-degree CORE, and rank-three <=rank-two. No reliance on D6-only resilience of the UNION theorem.

Fix a positive deletion coefficient beta, budget B=floor(beta r^4), and target T=ceil(gamma r^6) for fixed gamma>0. Choose L1=ceil(6T/(B+1)), so W<=B and L1<=ell r^2 for fixed ell (e.g. ell=6(gamma+1)/beta+1). For integer u>=1 choose L2=ceil(r^2/u). Put t=gamma+1 and freeze

A_*=c_K^(-1)[2t+n d^2(36(5ell+1)+48(5ell+1)^2)].

If g_r=min_{|Z|<=B} |D6(C_0 minus Z)|/r^6, then a shortfall would imply g_r<=A_* u^2. Consequently whenever g_r>A_* u^2 the target MUST be reached. This is the strict condition; equality is not enough. For a sequence with g_r -> infinity, take u=floor(sqrt(g_r/(2A_*))) (for sufficiently large r), or any slower diverging integer sequence meeting the inequality. The selected family has size Theta(r^6), Delta1=O(r^2), Delta2<=ceil(r^2/u)=o(r^2), Delta3<=Delta2, Delta4=O(r), Delta5,6<=1. If g_r=Omega(r^sigma) for fixed sigma>0, Delta2,3=O(1+r^(2-sigma/2)). Constants depend on fixed beta,gamma,n,d,K. The minimum g_r is a mathematical hypothesis/possible exact certificate, not an efficient computation or numerically qualified all-order assertion.

## 4. Conditional sparse signed-palette containers in robust excess

Use the positive D6 signed event from #934 (one fixed sign event already has positive count); for each selected D6 choose ONE actual forbidden six-coordinate assignment in the GF(5) 51-pattern palette, before choosing coefficients. Lift one edge per motif to the 51N palette vertices. Distinct original supports imply simplicity, and Delta_j(lift)<=Delta_j(original); d_lift=Theta(r^2). Globally valid assignments are independent transversals, converse not asserted. This avoids requiring a complete D6 signed-palette catalogue or the exact BBo lift from #953.

Let eta=max(1/u,r^-1); Delta2,3=O(eta r^2), Delta4=O(r), Delta5,6<=1. Set tau=eta^(1/6), epsilon=eta^(1/4). Saxton--Thomason Definition 3.2 and Corollary 3.6 as used in #953 give delta(G,tau)=O(eta^(1/2))=o(epsilon) (even the weaker Delta4<=O(eta r^2) suffices). Thus log container count O(N tau log(1/tau) log(1/epsilon))=o(N), all independent transversals covered by edge-sparse list boxes. Each nonempty box restricts Omega(N) original columns, because at least (1-epsilon)|F_D6| motifs must touch a restricted column and Delta1=O(r^2). This is a conditional existence theorem, not explicit large-order generation or a uniform ASET result. No uniformity of beta across geometries is inferred.

## 5. Remaining quantifier gap

The bounded-CORE branch of #960 applies after a fixed predeletion within rho_Lambda r^4/2. The present robust-excess theorem assumes g_r diverges for a FIXED beta. These conditions do not automatically exhaust all sequences: the raw D6 count can diverge but collapse under a small deletion. A failed extraction gives bounded residual count Lambda depending on beta and u, while #960's permitted deletion radius rho_Lambda can shrink with Lambda. One cannot first choose beta and then claim beta<=rho_Lambda/2 without checking that circular dependence. No uniform all-LOW rank-two or container theorem claimed. Next: decouple the saturated-owner deletion budget from the moment coefficient, perhaps use path-weighted projection deletion costs or localize mass on saturated owners, rather than iterating the circular constants. The large-mass argument may also apply in other fixed-linear-degree bounded-conflict subcores, but not without those hypotheses.

## 6. Executable gates

29 frozen CORE/sparse profiles from #959/#956; four illustrative pair caps per profile, 116 saturation receipts. Producer builds a deterministic coherent selector containing the first residual D6 if any (not an estimate of the random expectation); independent verifier reconstructs actual C6 via bipartite triple intersections, traces by different walk postings, checks saturated-vertex deletion and bounded-degree pair cover, and verifies both separate bad-cycle bounds. Tests exhaust 256 eight-sixset subfamilies with 27 cap/target choices, 512 subgraphs of K3,3 with five pair relations and two exception scopes, rational constants and mutations. Independent local audit on original parent literal JSONs, using opposite-three-path joins for source D6, direct simple-cycle DFS and dense integer matrix powers for the selected graphs: 116 profiles, 67 target reached /49 shortfalls, 4588 selected-cycle occurrences, 1495 saturated-owner occurrences, 9977 saturated-pair occurrences, 4901 residual forbidden-pair occurrences, 1972 residual D6 /571 free exceptions, 2078 selected physical-edge occurrences, 108 nonempty selector cycle families with 110 C6 in total, 40 adjacent-covered /43 nonadjacent-covered /50 union-covered cycles, all 116 selector covers qualified. Exhaustive independent scans: 3283 successes /3629 shortfalls, and 5086 of 5120 graph relation/exception checks cover-qualified. Regression gates freeze these counts. Totals are across different profiles, not one globally disjoint family. These finite profiles are not numerical asymptotic qualification; positive selector instances test nonempty mechanics. All 81 parent tests preserved; no merge.
