# GIO-002 P4D.7d — weighted D6 triangles, K3,3-free local obstruction, global factor coupling

Proof candidate; strict child of #958 exact HEAD effef529af80995e87fdbc6e7f23eeb8623378fd (3/3 exact-head CI SUCCESS). Original artifact 16797870684 archive SHA256 8d0ea62b41da4a34bac2d9a9e0b4d115241c473cda3ae67574c490629d84e8be, member SHA256 b3d6ae521aa1550f1b7489dcfb1776a58efe6acbd02f9fbb74cc71dea5174e22, CRC and literal equality with previous locally verified certificate confirmed. Parent #956 certificate also rehashed. No global rank-two theorem or new ASET exponent.

## 1. Exact weighted alternating triangle

For a triple of physical corners T={u,v,w} with distinct coordinates in both types, set L_uv(T)=N(u) intersect N(v), excluding every corner with either coordinate equal to any center coordinate. Define L_uw and L_vw dually. A compatible leaf choice selects one from each list, with all three leaves separately distinct in both coordinates. Write a,b,c for list sizes and X(T) for the number of compatible choices. Each such choice forms the genuine rainbow physical cycle u--leaf_uv--v--leaf_vw--w--leaf_uw--u. Its six owners are distinct by injective paired labels; conversely a D6 has exactly two alternating center triples. Distinct leaf choices within one T give distinct sixsets. Consequently sum_T X(T)=2|D6|, including when a cycle has chords.

For fixed leaf x in L_uv, remove from B=L_uw and C=L_vw every vertex sharing either coordinate with x. Call the resulting lists B',C'. The number of extensions at this T is exactly

|B'||C'| - sum_i deg_B'(i)deg_C'(i) - sum_j deg_B'(j)deg_C'(j) + |B' intersect C'|.

Here each degree is a count of the corresponding typed coordinate, and the final term corrects double counting precisely when two leaves are identical. Thus no sixset materialization is necessary to compute a root load. Summing the formula over x and T gives the exact adjacent-pair marginal d_A(S) of each occurring adjacent two-owner pair S (the common corner and free endpoints are forced, as in #954). In particular sum_S d_A(S)=6|D6|. This is a more specific accounting than the raw proper-four-path bound in #954.

Let k bound the number of neighbors of a physical corner with one fixed coordinate. By #952, k<=K+1 when max degree of J_C is K. For a pair of wing lists of sizes a,b, the number of ordered incompatible leaf pairs is at most 2k min(a,b), by charging a first or second coordinate collision. Union bound over all three pairs: if 0<a<=b<=c are the sorted list sizes, then

X(T) >= abc [1-2k(1/b+2/c)] >= abc(1-6k/b).

In particular X(T)>=abc/2 if the MEDIAN size b>=12k, even if a=1. The proof does not require three large wings, common triple neighborhoods, independence, or disjoint lists before filtering. The lower bound is not useful when b is small.

## 2. Adjacent-pair tail and conditional balancing

Let W_uv=sum_{w} |L_uw(T)| |L_vw(T)| over rainbow triples T with all three lists nonempty. Every adjacent root with free endpoints u,v has d_A(S)<=W_uv. Hence the exact adjacent energy F_A=sum_S d_A(S)^2 obeys

F_A <= sum_{unordered u,v} |N(u) intersect N(v)| W_uv^2.

Removing motifs containing any adjacent pair of degree >h deletes at most sum_{S:d_A(S)>h} d_A(S) <= F_A/(h+1) distinct motifs. Unlike the raw q threshold, the exact marginal can distinguish different retained roots at the same endpoint pair. If a surviving rank-one-capped D6 family of Theta(r^6) in a sparse graph as in #956 has F_A=o(r^(8-eps)), then h=floor(r^(2-eps)) costs o(r^6) motifs and caps its adjacent-pair degrees by h. Distance-two pairs already have degree <=32h3 by #954 with the sparse proper-three-path cutoff; opposite pairs still require a separate common-neighbor tail or a different extraction. If additionally the #954 two-path moment criterion A2=o(r^(7-eps/2)) holds, threshold h2=floor(r^(1-eps/2)) costs o(r^6) and caps opposite-pair degree by 16h2^2. Together with h3=O(r^(20/11)) this gives conditional subquadratic rank two, retaining rank-one and higher-rank caps by monotonicity. These moment hypotheses are NOT established globally. No D6-only resilience is inferred.

## 3. Stronger genuine local obstruction: three disjoint wings, no K3,3

Inside the induced source matching of #958 choose 2(a+b+c) owners, with sizes either (m,m,m) or (1,m,m), m=Theta_b(r). There is enough matching capacity Omega(r^2) and minimal alphabet capacity Theta(r^(3/2)). Prescribe three center symbols in each type and a distinct leaf symbol for every leaf. Each leaf in the uv wing has exactly two chosen edges to u,v (and similarly for uw,vw), using typed pairs {center,leaf} in both types. All prescribed point labels and line labels are distinct. As in #958, choose complete injective minimal maps by Hall completion forbidding both prescribed symbols at unused factors incident to the opposite selected factors; the left/right missing-degree estimates are unchanged because the number of selected flags is O_b(r). All chosen owners are FULL-J isolated. Restrict the paired graph to these owners: the nonisolated component is the triangle with parallel two-edge paths replacing each of its three sides, and the other diagonals are isolated edges. There is NO K3,3: only the three center vertices can have degree >=3, and their triple common neighborhood is empty. This also excludes every common-triple block of #958 of size >=3.

Every ordinary C6 in the component must use all three centers and one leaf from each wing, hence exactly abc genuine D6. For (m,m,m), count=m^3; for (1,m,m), count=m^2. Maximum physical degree is 2m; proper P2<=max(m,2); proper P3<=2m since a center to leaf path can use at most two other centers. For either choice Delta1=Delta2=m^2 (fix both edges of one leaf in the smallest wing), Delta3,4<=m (three fixed edges involve at least two leaves; different leaves from same wing cannot cooccur), Delta5,6<=1. Any M-cycle subfamily has Delta2>=ceil(3M/(a+b+c)) by the three same-leaf pairs per cycle; for the thin wing every cycle contains the same fixed two-owner pair and Delta2=M. Thus high adjacent concentration can survive the *absence* of K3,3, bounded proper-three-path counts, linear local physical degree and zero FULL-J degree. This is a local obstruction, not the entire FULL graph or the entire post-trim #956 working graph, nor a global counterexample with Theta(r^6) cycles. It precludes reducing arbitrary pair concentration solely to the #958 common-triple blocks.

## 4. Global factor-reuse energies and exact cross-block coupling

Consider ANY owner-disjoint collection of rainbow wing blocks with three centers and pairwise coordinate-distinct leaves across all three lists in each block. All 2(a_i+b_i+c_i) owners form a point-line matching inside that block, since the center and leaf symbol sets are disjoint and every chosen pair is distinct in both types. Let M be total selected owners; let P(p),L(l) count the number of blocks using each point or line. Then sum P=sum L=M, P<=t+1 and L<=s+1 by owner disjointness. Define E_P=sum P^2, E_L=sum L^2. Exactly (E_P-M)/2=sum_{i<j}|P_i intersect P_j|, dually for lines. If D bounds physical degree, each a_i+b_i,a_i+c_i,b_i+c_i<=D, so their sum gives a_i+b_i+c_i<=3D/2. AM-GM implies 24 a_i b_i c_i <= D^2 [2(a_i+b_i+c_i)], giving 24 sum cycles<=D^2 M. The weaker bound sum cycles<=D^2 M/3 covers #958 K3,m blocks and mixtures as well. If total cycles Omega_b(r^6) and D=O_b(r^(13/11)), then M=Omega_b(r^(40/11)), E_P,E_L=Omega_b(r^(47/11)) by Cauchy. Both point and line max reuse Omega_b(r^(7/11)).

More importantly the FULL incidence matrix B gives a weighted cross-block coupling. Put I=sum_{(p,l) in FULL flags} P(p)L(l), mean mu=(t+1) M^2/V_L. The known GQ singular values (BB^T=(t+1)I+M_P with point SRG nontrivial singular bound sqrt(s+t)) give exactly

(I-mu)^2 <= (s+t)(E_P-M^2/V_P)(E_L-M^2/V_L).

Subtract the self-block incidence sum I_self=sum_i e_FULL(P_i,L_i). Then I_cross=I-I_self counts ordered incidences between distinct block point/line occurrence sets, *with multiplicity*. By C4-freeness, a k by k induced bipartite submatrix with e>=k edges satisfies (e-k)^2<=k^3: sum_v binom(d(v),2)<=binom(k,2), then Cauchy. Here each block has k<=3D owners, so I_self<=M(1+sqrt(3D)). Meanwhile E_P,E_L<=O_b(r M), giving |I-mu|=O_b(r^(3/2) M) and mu=Theta_b(M^2/r^2). At M=Omega_b(r^(40/11)), the relative error is O_b(r^(-3/22)), and the self-block term is o(mu). Thus in the stated macroscopic block regime:

I_cross=Theta_b(M^2/r^2)=Omega_b(r^(58/11)).

These are incidences of actual GQ, not independent samples or invented edges. The same estimates hold for #958 blocks or a mixture with wing blocks if k<=3D and factor matching per block holds. This is a global necessary structure, not a proof of enough D6/BBo or a bound on total global adjacent-pair concentration. Multiplicities can be large; do not identify I_cross with distinct new surviving owners or assert it is outside the chosen owner union. Connecting these couplings to actual projection triples with controlled codegrees is the next barrier.

## 5. Executable gates

29 frozen CORE/sparse profiles from #956/#958. Producer uses a middle-corner posting index, exact marginal formula and deterministic greedy owner-disjoint wing packing; independent verifier enumerates literal D6 via proper-three-path joins, then checks triangle counts, all adjacent marginals, exact tails, block supports and cycle multiplicities, factor reuse and rational spectral inequality. Greedy packing not asserted maximal. Additional controls reassign actual induced matching flags from #958, preserving complete minimal alphabets and FULL conflict isolation, and independently check absence of K3,3 and exact D6/degree profile. Bounded completion search (16 permutations) may fail, reported as NOT_FOUND_OR_INELIGIBLE only. Small fixtures are not all-order proof; no external scientific acceptance. Next: exploit cross-block projection couplings and examine the residual concentration not captured by owner-disjoint wings; separately investigate a broader BBo fallback when D6 has bounded but non-small mass. No general container theorem or merge.
