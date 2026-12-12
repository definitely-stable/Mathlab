# C3-generalized-product-cover — bounded integer certificates for k<=8

RESEARCH_INPUT. Strict child #932 d97c4da993d9271b85f57c1ba7267b53e640d41d, all three exact-head CI SUCCESS.
Original artifact16617752260 SHA256 381bfeb9fdbbfe76e2cefa6a2f0eee49d1fb7e9fe489fc6ce4f385c7e211f833 and CRC checked.
No main/parent/sibling edits.

## Trust boundary and exact reductions

Input is a qualified complete signed tensor, not merely positive witnesses.
Independent verifier reconstructs forbidden tuples and removes those
containing a proper forbidden tuple, including unary removals. Each
remaining edge has distinct owner groups and rank2..6. Check a safe
domain mask directly against every edge. For kept K, deleted X, residual
edges e minus K for e disjoint from X; empty edge contradiction,
singleton forces deletion, general strict subset subsumption by
submask enumeration. Keep/delete branches partition all assignments.
Prior cardinality cuts remain true in every descendant. Every leaf
retains a certified bound, no reliance on LP infeasibility.

## Component exact mode

For each incidence component of size <=12, enumerate all vertex subsets,
retain one witness per attainable vector of survivor counts. Include
all isolated allowed vertices. Convolve all vectors (not only Pareto
ones, to keep proof simple). Max product exact; charge subset and
convolution visits, cap500k, UNKNOWN no optimum. Independent audit
replays this bounded exact path. Real four-anchor W32/33/38 largest
components 143/145/166, so component mode is not used there.

## Weighted rational bounds and integer AM-GM

For each residual edge, deletion sum >=1; for literal odd binary
cycle length 3,5,7, deletion sum >=(length+1)/2. All rows checked
on free vertices. Integer numerators over 2^20, capacity per vertex
<= weight(group)*scale. Summation and integer ceiling yield
w dot s <= rhs for surviving counts (including kept vertices).
Weights in [0,4], nonnegative and not all zero; root primitive
directions in [0,2]^k for k<=4, bounded axis/pair/all-one directions
otherwise; child one and single-coordinate perturbations.
LP only proposes numerators, clipped to exact remaining capacities;
greedy fallback no numeric dependency. No solver status used as proof.

For an integer cardinality box [l,u], each cut tightens u_j using
other lower limits. If sum w*l>rhs discard. For positive support J
of a cut, AM-GM implies product(s) <= floor(rhs^|J| *
product(u_i outside J) / (|J|^|J| product(w_j in J))).
Take minimum of these and product(u), exact integer operations.
Priority search splits one widest relative interval (exact Fraction)
into disjoint integer intervals. A feasible upper corner is the
exact local relaxation max. All unexpanded boxes retain bounds.
Cap4096 work pops, default2048. floor is a verified global safe
incumbent; pruning <=floor cannot lose a better global solution.
The returned bound may be greater than exact relaxation max on cap.
Independent audit replays every lattice bound, all states and both
children, checks all weights and cycles. Global upper max leaves
and safe incumbent. COMPLETE iff upper==lower; BOUNDED otherwise.
Hard161 proof nodes, default81, no wallclock guarantee.

## Qualification

Brute small controls k3..8, rank6 unit closure, component exact/cap
fallback, integer lattice k1..8 exhaustive comparison, corrupted
branch/keep/cut/floor/work mutations. Genuine W32-41/W33-156/W38-425
requalified compiler + old certificate; initial safe domains exactly
from #932, independent reconstruction compared with parent reducer.
Standard-library general Research uses greedy proposals and small
proof budgets, specialized CI pinned NumPy/SciPy LP mode, requires
upper <=57330/80960/864900 from local preliminary LP study (not a
proof until integer qualification). All incumbent lower bounds kept.
No new W38 growth, general ASET bound, independent scientific review,
or merge. Scope fixed old assignment and fixed chosen free supports.

## First exact-head qualification; strengthened acceptance

Initial HEAD b28db2f320f6db2d5f1395c7ddb07b80beeb91f4, specialist48995079156/job150698230601
SUCCESS 3/3 in86.321s. Original ZIP16625047962 SHA256
ed8fcd0670b427f967785006f76659c6817a5b2a8782f7c11ebf283170de904c.
W32 [8448,40960], root55770, sizes6x16x8x11; W33 [23408,64000],
root80960, sizes11x7x16x19; W38 [734400,793600], root837339,
sizes36x24x34x25. All BOUNDED, no exact maxima. Each proof81 nodes,
41 leaves,785 cuts. Local independent set-based proof audit and full
integer 4D cardinality enumeration reproduced all global leaf bounds,
243 nodes,2355 cuts,132523 coefficients,21380 cycle rows,893 forced
deletions; parent counts/witnesses/supports/old certificates identical
to original #932 JSON. W38 root relaxation837000 (bounded lattice
837339), five nodes retain slack but global max leaf793600 exact
for relaxation,24 leaves closed. W32/W33 no relaxation slack above
incumbent, no closed leaves. This does not prove feasibility of the
relaxation's maximizing sizes. Follow-up adds the independent optional
NumPy audit to the specialist: full cardinality lattice and literal
set reduction, no imports from primary verifier/generator or solver,
int16 dot products bounded by816 and int64 volume. Locks demonstrated
bounds, keeps all prior gates. General Research remains dependency-free.
