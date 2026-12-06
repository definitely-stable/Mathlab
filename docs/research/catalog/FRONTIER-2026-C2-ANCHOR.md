# Frontier 2026 C2-next — endpoint-simple BBo extraction and exact mixed role codegrees

**Status:** RESEARCH_INPUT / CONDITIONAL_LOW_BBO_TRANSFER / MIXED_PAIR_GATE_OPEN. Parent C2 #859 exact head 076016771ba68bd359d85bf8141311bf9ad47462; prior A/B1/C1/C1-local/C2 hosted CI 13/13 SUCCESS; independent acceptance pending. Related #791, #792, #793, #794, #795. Existing proofs and main unchanged. No new ASET exponent, external proof reproduction, Lean or Rust authorization.

## 1. Frozen literal model

Use the original actual thick GQ(s,t), fixed separately complete injective pair maps f,g, original flags I, A=I minus arbitrary deleted IDs and C subset A of actual paired owners. The physical graph H_C is simple, two opposite edges per owner, and has maximum degree d (use max(1,d)). No clone or recomputed damaged geometry. A produced aligned BBo sixset consists of the three residual owners of a proper physical 3-path (four distinct symbols on each typed side) and three distinct original anchors of the full nonincident projection q--ell--p--z. The path endpoints determine q,z by the unordered typed endpoint symbol pairs. Write left anchor (q,ell), middle (p,ell), right (p,z). Each sixset has exactly two directed inverse paths, reversals, with the same residual and anchor IDs. Use only the historical produced class in [GIO resilience](../GIO-001-RESILIENCE.md) and [balanced GQ](../GIO-003-GENERALIZED-INCIDENCE.md), not arbitrary BBo or coefficient-realized collisions. Roles are uniquely recovered by original factor multiplicities.

For each nonincident ordered source point-line pair (q,z), let B(q,z) be its number of produced sixsets with residuals in C and all anchors in A. Let P3(u,v) count all proper directed physical three-paths from u to v in H_C. There are exactly four ordered corner endpoint pairs for a fixed (q,z) (including reversal); different source pairs have disjoint endpoint sets by pair-injectivity. In each endpoint group count only valid produced inverse paths. This count sums to 2 B(q,z). Consequently

    B(q,z)^2 <= sum_(u,v in endpoint group) P3(u,v)^2,
    Q := sum_(q,z) B(q,z)^2 <= ||P3||_F^2.

The factor is exactly bounded by 1: (2B)^2 <=4 sum P3^2. No factor of two loss or assumption of path independence.

## 2. Endpoint-simple selection (new Mathlab proof candidate)

Let E=sum B(q,z)>0 and Q=sum B(q,z)^2. Cauchy--Schwarz gives

    #{(q,z):B(q,z)>0} >= ceil(E^2/Q).

Choose the lexicographically first original sixset in each nonempty bucket. The resulting subfamily F has exactly one edge per occupied pair and hence at least ceil(E^2/Q) edges. It uses no coefficient randomness and preserves genuine original IDs. For integer Q' >= Q the weaker ceil(E^2/Q') also holds. This is stronger as an endpoint-cap statement than merely deleting high-load buckets. For E=0 the reference returns empty, no division by zero.

Literal LOW subcase application: the inherited proof (balanced GQ manuscript sections 5,8, dyadic proof sections 4,7) constructs >= (w/2)r^6 proper directed surviving BBo paths, so E >= (w/4)r^6, and ||P3||_F^2 <= q3^2 L6 r^6 when D6_A < delta_b r^6. Therefore F has at least (w^2/(16 q3^2 L6))r^6 edges. More generally with E>=a r^6 and Q'<=c r^6, |F|>=a^2/c r^6. Constants depend only on fixed balance and inherited proof constants; no numerical values for existential external graph constants asserted. Also |F| <= V_P V_L = O_b(r^6). **Only** this small-D6 LOW subcase is established: HEAVY and large-D6 escape cases do not automatically supply this BBo family or moment. In the equal-order dyadic case use the corresponding frozen constants, not a balance substitution.

## 3. Exact anchor extension counts (FULL source)

For fixed distinct original flag IDs in a prescribed anchor subset, count all full nonincident source endpoint pairs whose unique projection contains those IDs. This is before any mask, path or bucket selection.

- One flag: exactly 3st. Each of three positions gives st choices (as already proved in GIO resilience).
- Two flags on the same line: exactly 2t. They must occupy left and middle in either order; t other lines through the middle point. Two flags on the same point: exactly 2s, by duality.
- Two flags with distinct points and lines: exactly 1 if one of the two cross incidences holds, otherwise 0. They can only be the two outer anchors; the middle cross flag is then forced. Both cross incidences cannot hold in a genuine GQ because that would give a 4-cycle. The other cross is absent, so the endpoints are nonincident and the projection unique.
- Three distinct flags: either the unique three-edge projection chain (one ordered point-line endpoint pair), or zero. The endpoints of that source chain have opposite types and are nonincident by girth at least eight; no alternative order apart from reversing traversal (point-to-line endpoint typing fixes orientation).

In particular for the endpoint-simple family the anchor-only maximum codegrees satisfy

    A1 <= 3st, A2 <= 2 max(s,t), A3 <= 1.

The exact pair count is not inferred from a maximum physical degree or from a random source map. It respects unequal s,t.

## 4. Sharper residual codegrees, no endpoint cap required

Let R_j be the maximum codegree in the residual-owner role only. Every residual path is proper in both typed coordinates, so adjacent owner rectangles intersect in exactly one corner; nonadjacent owners have disjoint typed supports. A fixed owner has two physical edges. If it is the middle edge, <=d^2 choices for the two extensions per edge; if it is an end edge, two directions to extend two edges, <=2d^2 per edge. Thus R1<=6d^2 (undirected paths, no extra reversal).

For two fixed residual owners:
- If adjacent, their unique common corner determines both opposite corners. The missing edge extends one of the two outer corners: <=2d.
- If nonadjacent, they are the end edges. Choose the inner corner of each rectangle (<=4 each), the middle physical edge is then forced by simplicity, and so are both outer corners. <=16.
- Other intersection patterns cannot occur in a proper path.

Thus R2<=max(2d,16). For three fixed residual owners, the two adjacency intersections determine the unique middle owner and the full physical path up to reversal. The full projection and anchors are uniquely determined, or invalid. Hence R3<=1. These bounds hold on the entire produced family, not only F, and do not assume pairwise independence or bounded source degrees. A source residual triple is never a signed-partition multiplicity.

## 5. All mixed role bounds after endpoint selection

For a fixed j-set of original distinct IDs, partition it into a residual subset of size a and anchor subset of size b=j-a, 0<=a,b<=3. With the convention R0=A0=infinity, the number of F edges satisfying that role allocation is at most min(R_a,A_b) (or the only finite term when one index is zero). The allocation of a given edge is unique; sum over possible allocations. For j=1..5,

    Delta_j(F) <= sum_(max(0,j-3)<=a<=min(3,j)) binom(j,a) min(R_a,A_(j-a)),
    Delta_6(F)<=1.

This is a universal conservative upper bound; role feasibility may further reduce it. For d=O_b(r) in the inherited LOW core, and s,t<=br, it yields:

    Delta_1=O(r^2), Delta_2=O(r^2), Delta_3=O(r),
    Delta_4=O(r), Delta_5<=20, Delta_6<=1.

In particular exact formulas include
    Delta_1 <= R1+A1,
    Delta_2 <= R2 + 2 min(R1,A1) + A2,
    Delta_3 <= 2 + 3 min(R2,A1) + 3 min(R1,A2),
    Delta_4 <= 8 + 6 min(R2,A2).

Delta_5<=20 counts 10 allocations of each of the two possible role sizes (2,3) and (3,2). Delta_6=1 for a nonempty simple family (not the sum 20). For comparison, the target from C2 at p=r^(-2/5) is r^2,r^(8/5),r^(6/5),r^(4/5),r^(2/5),1. Orders 1,3,5,6 pass in exponent, orders 2 and 4 remain OPEN. In order 2, ONLY the mixed (1 residual,1 anchor) term is not yet subquadratic. In order 4, ONLY the mixed (2 residual,2 anchors) term remains O(r) instead of the needed O(r^(4/5)). This is a sufficient-target diagnosis, not an actual counterexample to improving these degrees on GQ.

A conditional next gate: prove on a further positive-density subfamily Delta_(1,1)=O(r^(8/5)) and Delta_(2,2)=O(r^(4/5)), without losing endpoint simplicity, or derive an appropriate average-local-codegree alternative. For the full theorem one also needs a compatible D6/HEAVY route. No container theorem invoked here, and even satisfying codegree exponents alone would not prove every container hypothesis. No weighted extraction or dependent-palette conclusion.

## 6. Additional LOW consequence

The endpoint-simple F has O(r^2) first degree and Theta(r^6) edges, so under the already accepted uniform independent checksum-4 palette, one frozen valid sign per produced edge has p>=5175/51^6. The C2 bounded-differences argument applies unchanged; it does not need independence of overlapping edges. The family has a constant-fraction-of-r^4 deletion budget by degree charging. This is another proof of the LOW part of the C2 count concentration, not a stronger tail exponent or deterministic coefficient obstruction.

## 7. Evidence and limits

- `research/frontier_c2_anchor.py`: full anchor pair extension formulas, literal endpoint bucket census, independent proper-walk second moment, deterministic one-per-endpoint extraction, role codegrees and integer bounds; reuses actual source/physical two-oracle comparison from C2.
- `research/test_frontier_c2_anchor.py`: direct incidence chain counts independent of the stored projection table, all flag pairs on genuine W32, W33, Qminus24, dualQminus42 and W34; exhaustive 3-subset checks on bounded W32 anchor universe; genuine BBo finite fixtures and original IDs under available/core masks; synthetic nonuniform endpoint bucket tests and independent per-role incidence checks. Finite tests are not proof of all-order LOW constants. No reimport of LIT-366..369 or modification of canonical bibliography.
- Exact-head GitHub-hosted CI, independent review of the analytic proof, and parent acceptance required. C2-next is not acceptance of #795 or #794.
