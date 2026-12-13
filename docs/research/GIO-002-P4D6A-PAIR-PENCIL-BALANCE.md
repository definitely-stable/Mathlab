# GIO-002 P4D.6a — conditional linear pair balance by FULL pencil filtering

Proof candidate; strict child of #951 at 9ec970b28c0be0187603afecee75125772309aa4 (3/3 exact-head CI SUCCESS). Actual produced BBo only, in the specific BBo-producing LOW of #799 with the frozen FULL heavy and FULL conflict-degree tests and D6_A<delta_b r^6. Not the entire low-mass branch of #946. No general ASET exponent, external acceptance or merge.

## 1. Exact FULL pencil energy

For every original line l and point-symbol x put m(l,x)=number of points q incident to l with x in f(q). Dually n(p,y)=number of lines r incident to p with y in g(r). All counts are FULL, before deletion, not in the damaged geometry. Global injectivity implies two distinct point pairs share at most one symbol; partial linearity gives a unique line for collinear points. Hence

sum m^2 = 2N + 2 e_col,P(f), sum n^2 = 2N + 2 e_col,L(g).
E_pencil=sum m^2+sum n^2=4N+2e(J)<= (4n_b+2J0)r^4.

Fix integer H>=1. A FULL nonincident projection q--l--p--r is bad if any of the two x in f(q) has m(l,x)>H or any of the two y in g(r) has n(p,y)>H. For a fixed bad incidence (q,l,x), there are exactly st choices of the other projection factors (choose p !=q on l and r !=l on p; girth eight ensures q not on r). The dual holds for (p,r,y). Therefore the number B_proj of bad projections obeys

B_proj <= st [sum_{m>H}m + sum_{n>H}n] <= b^2(4n_b+2J0) r^6/(H+1).

No independence or random map hypothesis. Each projection has a unique all-anchor triple, and #951 bounds the sum of squares of BBo degrees of these triples by 2 S3 <= A_b r^6, A_b=q3^2 L6 in the BBo-producing LOW core. Cauchy therefore bounds the number of BBo lost by removing every motif on a bad projection by

B_lost <= sqrt(B_proj * 2 S3) <= sqrt(b^2(4n_b+2J0) A_b/(H+1)) r^6.

Freeze H with H+1 >= 256 b^2(4n_b+2J0) A_b/w^2. Loss <= w r^6/16. Combine with the two fixed #951 filters (common-neighbor h and all-anchor degree a, both fixed constants) costing at most w r^6/8. From >=w r^6/4 initial BBo, at least w r^6/16 remain. Because FULL tests and all three BAD sets are fixed, the #951 monotone mask argument continues to hold: for |Z0|<=rho r^4/2, every further deletion of <=floor(rho r^4)-|Z0| original owners leaves >=w r^6/16 in the same GOOD family. No resilience claim for the final capped subfamily.

## 2. A coordinate-neighbor lemma in the paired CORE

Let k=1+max degree of J_C. For a fixed physical corner u and a fixed first coordinate x, all physical neighbors v with v.first=x have owners sharing the original point with label {u.first,x}. Their line labels all contain u.second. Thus these owners form a clique of J_C, and there are at most k neighbors. The true dual fixes second coordinate. In #799 C has max J_C degree <=K, hence k<=K+1=O_b(1). This lemma does not follow from the larger low-mass core of #946 without its own conflict-degree cutoff.

## 3. Complete pair role bounds after the three filters

Write L=(q,l), M=(p,l), R0=(p,r) for anchors; the proper residual path u0,u1,u2,u3 has edges e1,e2,e3. D bounds the physical degree, R=max(s,t). A fixed unordered original pair can participate in different roles across motifs, so sum the following bounds, not take their maximum.

AA (two anchors): adjacent anchors determine one of two assignments and at most R remaining pencil choices; outer anchors determine q,r and FULL projection in at most two assignments. Every projection has at most a surviving motifs. Bound 2Ra (a pair with shared original factor cannot be outer anchors).

RR (two residuals): choose ordered positions (6), and orient the two fixed physical edges (4 each). Adjacent edges leave at most D extensions; separated ones force the middle edge. The entire residual path forces FULL projection. Bound 96 max(1,D).

Mixed roles: choose which fixed owner is anchor (2) and orient a fixed residual edge (at most 4). If that residual is outer, orient it from closure endpoint u; its position at either end is absorbed by path reversal. Given M, possible q on l with x=u.first and r through p with y=u.second number at most H each by the new FULL filter. Therefore at most H^2 projections for each oriented fixed edge, with <=a motifs each; bound 8H^2 a. Given L, q and l fixed, p ranges over <=R choices, then <=H lines r through p containing y; dual for R0. Bound 16RH a (two outer anchor types).

If the fixed residual is middle, orient it as u1,u2. Given M choose u0 among at most D neighbors of u1. The filter again allows at most H^2 projection choices, each forcing u3 as the opposite closure corner of u0; the two unknown physical edges are then fixed. Bound 8DH^2. Given L, q fixed, so the first coordinates of u0,u3 must be the two symbols of f(q), with two assignments. For each, the coordinate-neighbor lemma gives at most k choices on each side of the middle edge. Those endpoints force FULL projection. Dual for R0; bound 32k^2, including both outer anchor types.

Thus Delta2 <= 2Ra +96 max(1,D)+8DH^2+8H^2 a+32k^2+16RH a. All terms O_b(r) in this LOW core, because H,h,a,K are frozen and D<=T0 r. Rank-three and rank-four bounds from #951 survive monotone filtering; rank five <=1 from #939. Apply P4C to GOOD with target ceil(w r^6/16) and remaining deletion budget to obtain exactly Theta_b(r^6) distinct BBo, Delta1=O_b(r^2), Delta2,3,4=O_b(r), Delta5<=1, Delta6<=1. This is a joint profile, not separate selections. Constants existential (and very conservative); no claim these filters at small numeric H work for every GQ.

## 4. Consequence and remaining work

The average degree is Theta_b(r^2) since there are Theta_b(r^6) selected motifs on Theta_b(r^4) original owners. The normalized ratios Delta_j/(d tau^(j-1)) all tend to zero for tau=r^(-1/4), j=2..6: bounds O(r^(-3/4)), O(r^(-1/2)), O(r^(-1/4)), O(r^(-1)), O(r^(-3/4)). This is the numerical codegree condition relevant to classical 6-uniform containers, NOT a proved container/valid-coefficient counting result: a signed palette lift, size/shrinkage conditions, and appropriate theorem must still be checked. D6-rich and moderate HEAVY are unresolved; no unconditional rank-two or rank-three result is asserted.

## 5. Executable gates

Nine frozen literal parent graphs with all 4082 motifs, 1859 BBo. Producer reconstructs paths via source-first inverse and checks FULL pencil energy, coordinate cap, all six pair role bounds, actual three-filter unions and final cap extraction. Independent verifier rebuilds FULL incidence projections, reconstructs all physical paths from literal flags and labels, recovers both parent filters as well as new FULL filter, checks exact role mass and selected codegrees. Exact rational formal ledgers (not numerical external constants); finite profiles H=h=a in {1,2,4,8}; finite degree cap R^2 is illustrative only. Mutations and FULL/CORE separation. Finite tests are not all-order proof; no world-priority claim. Next: signed palette container qualification for this conditional LOW branch; in parallel, D6-rich and ordinary HEAVY joint ranks 2/3.
