# GIO-002 P4C — five-owner uniqueness and resilient degree balancing

Proof candidate, strict child of #936 at df30d8c3b5a259c9dc923d8af9ff7a1321d33e3b. Frozen accepted #791/#799 source resilience. No prior branch changes or new ASET exponent.

## 1. Five-owner uniqueness: a field-free uniform codegree theorem

Use the original named flags, globally injective typed pair maps f,g, historical D6 and constructively produced aligned BBo only. Each D6 projects separately to the six distinct edges of a simple typed C6: consecutive corners give the typed intersections, and rainbow coordinates give six distinct vertices. Each produced BBo projects separately to four distinct edges of a simple typed C4 (closure pair q or r plus the three proper residual path edges), together with a disjoint typed edge (p or ell) occurring exactly twice. This is precisely the produced-path disjointness and unique original-anchor construction in #791/#799. No assertion for other BBo topologies.

Fix any five distinct original flags T contained in a motif. In either typed multiset of five pair labels, the missing sixth pair is forced:

* D6: five distinct edges of a simple length-five path on six vertices. Its endpoints force the closing pair.
* BBo, remove a C4 edge: the disjoint pair still occurs twice, and the other three distinct edges form a length-three path. Its endpoints force the missing pair.
* BBo, remove one copy of the disjoint edge: five distinct edges form one C4 plus one isolated edge. The isolated edge is uniquely identifiable and must be repeated.

These signatures are mutually exclusive: a connected length-five path, a repeated pair, and a disconnected C4 plus isolated edge. Thus T cannot extend both classes; its two typed signatures uniquely force f(p),g(ell). Global injectivity forces p and ell, and the original incidence relation has at most one flag (p,ell). This proves Delta_5(H)<=1 for the UNION on every admissible original mask, including unequal orders. Delta_6<=1 by distinct source identity. The decoder only implements a necessary recovery condition, not sufficiency for arbitrary T; the actual reconstructed sixset must separately be a genuine motif. The bound is attained whenever H is nonempty. No randomness or asymptotic threshold is needed for this theorem.

## 2. Owner-rooted bounds

Let physical maximum degree D>=1 in the actual graph carrying the D6 cycles and BBo residual paths. Anchors may belong to a larger available FULL source set. Write s,t for GQ order. For a fixed original owner:
- D6: choose one of four directed real edges, then four arbitrary steps and the forced closing edge, at most 4D^4.
- Residual middle BBo: at most 4D^2 by choosing its orientation and the other two incident path steps. Either outer residual position: together at most 8D^2. Endpoints uniquely recover projection anchors.
- Each of the three named anchor roles: exactly st possible nonincident projections in FULL GQ (pencil expansion in #799), at most four ordered endpoint orientations each, and at most D^2 three-step paths with endpoints fixed. Thus each anchor degree <=4st D^2.

For j fixed distinct owners, assign them injectively to six ordered slots. D6 has at most (6)_j placements and 4^j orientations of fixed edges. Traverse gaps starting at fixed oriented edges; at least one free edge is forced by the next fixed edge or cycle closure. For j=1..4 the bound is (6)_j 4^j D^(5-j).

BBo split the j owners into a anchor slots and k=j-a residual slots (0<=a,k<=3); there are binom(j,a)(3)_a(3)_k placements.
* If k=3: at most 4^3 directed-edge choices, endpoints determine the projection and all anchors, independently of a.
* If a=0, 1<=k<3: fixed residual orientations (at most 4^k), extend the remaining path slots (at most D^(3-k)); endpoints force projection.
* If a>=1, k<3: one fixed named anchor allows <=st projections; two fixed anchor roles allow <=max(s,t) (left+middle fixes q,p,ell, varies r through p; middle+right dual; left+right fixes q,r, projection unique); three allow one. Choose four oriented endpoints and at most 4^k fixed residual orientations; fill path gaps with at most D^max(0,2-k) choices because one free edge must join already specified endpoints. Inconsistent fixed paths contribute zero.

Sum these finite placement bounds over a. For the union, in particular Delta_4=O(D+max(s,t)), Delta_3=O(D^2+st+max(s,t)D), and Delta_5<=1. These are valid for any subfamily carried by the degree-D residual graph, with FULL anchors allowed. On a low-degree core D=O_b(r), Delta_4=O_b(r), Delta_3=O_b(r^2). This is conditional on the subfamily actually being carried by that core; the prior LOW/HEAVY proof does not imply the complete obstruction family is so carried. For the unrestricted physical graph D<=min((a_P-1)(t+1),(a_L-1)(s+1))=O_b(r^(5/2)) by typed injectivity and source degrees. No general Delta_2=o(r^2) or container hypothesis is claimed.

## 3. Resilience implies a balanced subfamily (all-order extraction theorem)

General finite six-uniform H, integer T>=1, B>=0. Assume every deletion of at most B original vertices leaves >=T edges. Set L=ceil(6T/(B+1))>=1. Scan distinct edges once, accepting an edge when all six current loads are below L; stop at T selected. If it stops short with m<T, the saturated set S has |S|<=floor(6m/L)<=B, because 6m/L < B+1. Every unselected edge meets S (loads never decrease). At least T edges avoid S by resilience, and all such edges must already be selected, contradicting m<T. Hence there exists an exactly T-edge subfamily with maximum degree <=L. The greedy proof requires no random choice, fractional LP, regularity assumption or geometry. For an explicit family the scan is linear in total edge incidences, not an implicit large-order motif enumerator.

Apply accepted #799 to r=min(s,t), fixed balance b, arbitrary admissible f,g. For a pre-existing original deletion Z with |Z|<=floor(rho_b r^4)/2, use remaining budget B=floor(rho_b r^4)-|Z| and target T=ceil(delta_b r^6). Every further deletion of <=B vertices leaves >=T distinct motifs. Therefore a subfamily H' exists with exactly T=Omega_b(r^6) edges, maximum degree L=O_b(r^2), and Delta_5(H')<=1 by section 1. Average degree =6T/|A|=Theta_b(r^2), so max degree is of the same order as average (not a minimum-degree theorem). All constants inherited existentially, no invented numeric rho or delta. For j=2,3,4 the automatic bound is Delta_j<=L; stronger joint bounds remain open. The original degree cap does NOT cap physical graph degree or automatically give a container co-degree condition.

Uniform fractional weights 1/L give a feasible entropy certificate with total weight T/L=Omega_b(r^4), and KL lower >=(5175/51^6)T/L under the parent conditions. This recovers the optimal exponent of packing, not a better uniform coefficient than #791/#934. If H' is nonempty, every safe Cartesian box restricts >=ceil(T/L) original palettes. This is a structural strengthening of resilience, not a new ASET exponent. General greedy capacity arguments and path completion are elementary; no world-priority claim.

## 4. Evidence

Eight frozen parent configurations: actual W32 maps, W33 full and its one-deletion mask, Qminus24/dual, sparse W34 (not full). Reconstruct every original family and compare literal parent IDs and hashes; test all five-subsets by typed decoder and exact incidence lookup; role vectors independently sum to full source degrees; every rank envelope tested. Exhaustive synthetic typed relabelings, 256 finite subfamilies with deletion minima, degree-cap shortfall and mutations. Separate verifier checks literal selected edges, loads, saturation and maximality witness. Finite tests are not the all-order proof; a maximal shortfall does not assert global infeasibility. No full independent referee, Lean certification, asymptotic higher-codegree bound, label-permutation theorem or merge.
