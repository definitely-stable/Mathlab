# GIO-002 P4D.2 — exact double-path completion and a LOW BBo tail theorem

Proof candidate, strict child of #941 at b2b1c7e803ce1695a6389c5e800e9e237b05c25d (3/3 exact-head CI SUCCESS). Actual D6 and constructively produced aligned BBo only, globally injective typed pair maps. A denotes available original owners, C subset A carries the physical graph used for D6 and the three residual BBo edges. Projection anchors need only be in A. No assumption of random label maps.

## 1. Parity-compatible pairs: exact physical representation

For syndromes {a,b} and {c,d} (a!=b,c!=d), an unordered pair of original owners has these syndromes iff it supplies a two-edge path through a common physical neighbor of either (a,c),(b,d) or (a,d),(b,c). Indeed, each typed pair of missing labels shares one symbol, so the common corner is uniquely determined by the two original owners. The physical edge at that corner is forced by the opposite rectangle diagonal. The two endpoints have the prescribed different coordinates. Conversely a path between either opposite pair has the required two syndromes. Distinct flags are automatic because the two physical diagonals of one owner are vertex-disjoint. The pair identifies its common corner and one of the two opposite endpoint pairs uniquely. Thus the raw number of unordered parity-compatible pairs is exactly c(a,c;b,d)+c(a,d;b,c), with c(u,v)=|N_C(u) intersect N_C(v)|. A particular four-set still requires disjoint source IDs and motif validity; the syndrome alone cannot choose the diagonal.

## 2. A single retained context for every occurring (2,2) four-set

In D6 the two omitted edges must be adjacent in both typed cycles, whose edge orders coincide in the actual rainbow physical C6. The four retained typed point edges form a simple path of length four; the line path has the same owner order. Their intersections force the four-edge physical path, up to reversal. Therefore the omitted two-edge path connects its unique endpoints u,v. Each common corner whose two typed symbols are new to the retained path and whose two owners avoid the four retained ones gives exactly one D6 completion, and vice versa.

In produced BBo, denote anchors L=(q,ell), M=(p,ell), R=(p,r) and residual path edges e1,e2,e3. In the point type, L plus the residuals form C4 while M,R are a doubled disjoint edge. In the line type R plus residuals form C4 while L,M are a doubled disjoint edge. Removing two anchors gives a syndrome (4,0),(0,4), or (4,4). Removing one anchor and one residual gives a 4 in at least one type, since in that type the anchor is the doubled disjoint edge. Removing two residuals yields (2,2) exactly when they are adjacent in the aligned residual path. Thus each occurring four-set contains all three anchors and exactly one residual outer edge.

The repeated original point and line in the retained four-set uniquely recover M and the other anchors. Its remaining owner is the retained outer edge. The closure point/line pairs and outer owner pairs intersect in exactly one symbol per type, forcing their common corner w. Let u be its opposite closure corner and v its opposite outer-edge corner. The residual path must be u,z,v,w, up to reversal. A common neighbor z of u,v is a valid completion iff the resulting four corners are separately rainbow in both types, avoid the isolated anchor pair symbols in each type, and the missing two source owners are distinct from the four retained ones. The fixed FULL projection and anchor survival already hold. This is precisely the produced BBo construction. Every such z gives one completion and conversely.

The two classes cannot share an occurring (2,2) four-set: D6 has four distinct point factors; BBo retains the repeated point and line. Thus the exact completion count of any occurring T in this stratum is a filtered common-neighbor count on ONE forced diagonal; d4(T)<=c(u,v), not the sum over both diagonals. There are exactly six (2,2) four-subsets per D6 and two per produced BBo (counted as motif incidences, not distinct four-sets).

## 3. Uniform full-graph physical degree bound

Let B be the FULL point-line incidence matrix, with row sum t+1 and column sum s+1. As in accepted #799, BB^T=(t+1)I+M_P, where M_P has nontrivial eigenvalues s-1 and -(t+1). On the orthogonal complement of the all-ones vector the largest singular value of B is sqrt(s+t). For any point set X and line set Y, decomposing their indicators into means and orthogonal parts gives

e(X,Y) <= (t+1)|X||Y|/V_L + sqrt((s+t)|X||Y|).

The degree of a physical corner (x,y) in the FULL actual graph is exactly the number of original incidences between the point fibre carrying x and the line fibre carrying y: each owner contributes one diagonal at that corner, with unique edge identity. A deletion or residual restriction only decreases it. Since the fibre sizes are at most a_P-1,a_L-1=O_b(r^(3/2)), the mean term is O_b(r) and the spectral term O_b(r^2). Consequently D_full=O_b(r^2) uniformly, improving the earlier elementary O_b(r^(5/2)) envelope. For common neighbors of u=(x,y),v=(x',y') with distinct typed coordinates, the first owner's fibres also exclude the closure labels {x,x'} and {y,y'} if present. The same mixing bound applies with those reduced fibre sizes. In particular Delta4=O_b(r^2) for the entire genuine family by sections 1–2 and the other parity strata in #941. This is not a subquadratic bound.

## 4. LOW BBo high-common-neighbor mass

Let C_uv count distinct retained BBo contexts in stratum (2,2) having forced unordered missing endpoints {u,v}, in any fixed subfamily carried by residual C with available anchors A. The missing endpoint playing the closure role is one of u,v; the retained outer edge at the other endpoint has at most its physical degree possible neighbors w. Once w is given, the two closure corners determine q,r by typed injectivity; FULL unique projection fixes all three anchors. Hence

C_uv <= d_C(u)+d_C(v) <= 2D.

For unordered off-coordinate endpoint pairs put E2=sum c(u,v)^2. For any integer h>=0, let B_bad(h) count distinct produced BBo motifs for which at least one of their two (2,2) retained contexts has raw c>h. Count incidences to upper-bound distinct motifs:

B_bad(h) <= sum_{c>h} c(u,v) C_uv
         <= sum_{c>h} c(u,v)(d_C(u)+d_C(v))
         <= 2D E2/(h+1).

The last step uses integer c>=h+1. No independence, no approximation. In the BBo-producing LOW branch of accepted #799 (D6_A<delta_b r^6), D<=T r and the ordered proper two-path matrix satisfies ||P2||_F^2<=q2^2 sqrt(n L6) r^5. Every off-coordinate two-edge path is automatically proper separately in both types, so E2=||P2||_F^2/2 on these endpoint pairs (P2 is zero on same-coordinate endpoints). Thus B_bad(h)<=T q2^2 sqrt(n L6) r^6/(h+1). The accepted LOW proof supplies at least w r^6/4 distinct produced BBo with residuals in C and anchors in A. Freeze an integer h with h+1>=8 T q2^2 sqrt(n L6)/w BEFORE the geometry and deletion. Remove every bad motif. At least w r^6/8 survive, and every (2,2) four-set in this surviving subfamily has degree <=h. All other four-set strata retain the O_b(r) bounds from #941. The threshold is existential through the accepted constants; no numerical effective threshold claimed.

This is a genuine new conditional constant bound in the troublesome stratum, in the BBo-producing LOW branch only. It also works for each permitted fixed deletion with its own inherited core; no single extracted family is asserted resilient under further deletions. The D6-rich and HEAVY branches are not covered by the BBo context count: a D6 retained context is a four-edge path, not one outer edge and a unique projection. No subquadratic Delta2/3, unconditional constant Delta4, joint container criterion, or ASET exponent follows.

## 5. Evidence and next gate

Eight exact parent graph hashes and occurring (2,2) four-set counts; extra genuine W33 with even-ID residual C and FULL available anchors, including BBo with anchors outside C. Independently enumerate literal unordered owner pairs and both-diagonal paths, exact retained-context completions versus previous source/physical motif census, all role mass identities, exact rational mixing bounds and threshold tail receipts. Standalone verifier reconstructs graph from serialized original flags and typed maps, checks endpoint binding, actual completion sets against literal motifs, counts/energy and tail inequalities without producer or geometry imports. Finite tests are not all-order proof, no independent scientific acceptance or world-priority claim. Next: D6 retained-four-path mass (including HEAVY), then LOW/HEAVY transfer and joint lower-rank codegree control.
