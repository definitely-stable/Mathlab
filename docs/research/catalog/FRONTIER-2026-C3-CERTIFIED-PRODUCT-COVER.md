# C3-certified-product-cover — exact integer proof of product bounds

RESEARCH_INPUT. Strict child #925 4871ab5737d490249e2c85247f7cebe49c9c5156; #920/#921/#925 all 3
exact-head CI SUCCESS. Original #925 artifact16610755899 SHA256
9e9cc83daa188d2c6b3d2ac12eddd4ce71d3f11fcca8af438ec7ccebd4fcbf59
and ZIP CRC independently rechecked. No main/parent/sibling edits.

## Local inequalities and rational packing

For each essential forbidden edge e (rank2/3), a cover deletes >=1
vertex. Each triangle of three literal binary conflicts requires >=2.
After choosing a deletion set R, retain only inequalities whose entire
support lies in remaining U; all remain valid for additional deletions.
Let each group i have nonnegative integer weight w_i<=4 and assign
each local inequality integer numerator a_j>=0 over denominator 2^20.
If sum of a_j for rows incident to v <= 2^20 w_group(v), then
sum_i w_i c_i >= ceil(sum_j rank_j a_j / 2^20), where c_i are
additional deletion counts. This follows by nonnegative weighted
summation and integer left side. Equivalently, survivor sizes s satisfy
w dot s <= w dot |U| - ceil(sum rank*a / 2^20). All operations in
checker exact integers. Each row reconstructed from input tensor;
no trust in solver objective, status, floating-point feasibility, or
claimed graph. Tensor must already be independently qualified.

## Proof tree and lattice upper bound

For any positive first two cardinalities, each verified cut gives an
integer upper bound on third (or rejects the first two if its third
weight is zero). Exhaust all first two sizes and take maximum product
of their largest allowed third size, capped by exact compatible cells.
This is a relaxation, not a claim every surviving size triple feasible.
At each proof node retain ancestor cuts, compute additional packings
on live rows. Branch on a live forbidden edge e: every cover extending
current removed set contains at least one v in e, so children deleting
each v exhaust all possibilities. Overlap between children harmless.
Best-first splitting by upper bound; at most 41 default nodes, cap81.
A leaf not expanded remains bounded, never treated as infeasible.
Global upper=max leaf upper; safe incumbent lower=product of verified
domains. Equality proves maximum; otherwise BOUNDED. Independent
checker reconstructs every node state, verifies all children, local
capacities, inequalities, lattice maxima, leaf max, graph identity.
No numerical optimizer required to check proof.

## Proposals and qualification

Optional SciPy linprog (HiGHS) proposes nonnegative dual numerators.
Floor scaled values, clamp to exact residual capacity, then fill
remaining capacity with integer greedy packing; every retained cut is
verified. Failed LP just yields greedy fallback, no UNSAT claim.
Root all primitive nonzero weight triples in [0,4]^3 (91 primitive directions); children nine fixed weights. Deterministic greedy
and perturb/reinsert lower proposal up to1500 attempts; safe check.
No solver timing or deterministic equality across solver releases
claimed. Specialist pins NumPy/SciPy; full standard-library checker
works offline. No dependency added to parent or runtime library. Full Research
runs all tests including genuine tensors with standard-library greedy
packing and audit; the specialist explicitly sets FRONTIER_PRODUCT_COVER_LP=1
and requires strengthened LP-derived bounds, so no numerical dependency
or test skip in the inherited foundation shard.
Caps explicit proposal attempts, weights, proof nodes; no claim of
wallclock bound or LP internal operation count. No full Pareto claim.

All256 small ternary hypergraphs checked against literal box oracle;
triangle rank2 control and malformed cut/tree mutation tests. Genuine
W32-42/W33-157/W38-425 parent tensors requalified through #925; verify
new proof JSON after serialization. Local exploratory calculations
(edge-only LP upper5616/5819, triangle upper4732/5775, lower3042/5060)
guide target thresholds; not used as proof. W38 expected exact41230
via integer packing certificates alone, independent of #925 DP.
No new W38 growth, global ASET bound, independent scientific review
or merge. Scope fixed three anchors, fixed old assignment.
