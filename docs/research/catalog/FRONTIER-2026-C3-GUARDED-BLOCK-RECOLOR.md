# C3-guarded-block-recolor — exact atomic two-owner domain optimum

RESEARCH_INPUT. Strict child #909 cd56bae0c5e515b5cbd5ecb7f2bafe1e3dddeb48, all three exact-head CI SUCCESS.
#907 and #908 qualified, no sibling merge. Original #909 ZIP 16435535823
SHA256 5f526276da14ebaf66d2fd2e19446e60276a5c76b0f5ff5cb6e14b1cb4380124,
CRC and member guarded.json SHA256 8b196d11e86b228b7273714c6d11c608087fe433bfee4a3eb68fef7846dae0fb verified.
W32 mass 39->14, W33 2->0, W38 31 accepted / 5 rejected.

## Exact guard composition

Let certified old assignment I, two mutable owners a,b with finite
domains D_a,D_b, and B be all other owners. Hereditary uniqueness
certifies B. Exact spectrum on B+a yields A subset D_a of admissible
a values. For each p in A, exact spectrum on certified B+a(p)+b yields
B_p subset D_b of admissible b values. The rectangle feasible set is
exactly union_p {p} x B_p: necessity by heredity of any final certified
assignment; sufficiency by two complete insertion gates. No need for
either corresponding single move on the original full assignment to
be feasible. At most 1+|D_a| <=52 all-palette spectrum queries, vs up
to 2601 per-combination full checks. No runtime ratio claim. Old owners
outside the block never change. Optional minimum number of changed
owners and nonworse anchored score are explicit constraints.
An atomic swap control has both one-owner moves unsafe but joint
swap safe. This is not a new global CSP theorem.

## Factorized anchored objective

Use complete #906 unweighted structural anchored census and all
balanced signs. For fixed event, subtract fixed owners, let R' be
its intersection with the mutable block. Outside anchor, all signed
currents must cancel. For R' empty the event is constant; for singleton
use exact outside-coordinate keys; for two, index second owner's
projected palette contributions and join complementary keys for first.
Each matching pair determines unique possible new pattern from
anchor residual; reject if outside palette. Distinct signed events
count separately, not union probability. Accumulate constant, unary,
binary 51-bin terms; summing these gives exact objective for every
domain pair. Even illegal old candidates have a literal objective,
but cannot enter feasible set. Select lexicographically minimum
(mass, forbidden count), then changes, then palette IDs. Exact optimum
only on supplied block/domains/constraints. If all branches exhaust
without eligible candidate NO_FEASIBLE (not global UNSAT).
Any cap/timeout UNKNOWN without candidate or optimum; mandatory
independent #880 initial/final checks and #884 final anchored spectrum.
No dependence on conditional forest or MITM approximation, no new
asymptotic exponent or >1344 W38 continuation.

## Qualification

Random literal differential all domain pairs against dense GF5 old
uniqueness and anchor objective. Exact atomic swap with disjoint anchor,
forced both changes, impossible domain and caps. Genuine W32-44
starting from #909 final, full 51x51 block chosen from most incident
active owners. Genuine W38-768 force unsafe 335:22->31 with 42 removed
and all 51 values of 42, require two changes and no worse anchored mass.
Report exact scoped NO_FEASIBLE if no solution. Hosted receipts with
literal assignments, all candidate scores, stage admissibility sets,
complete old and final anchored verification. No main/parent/sibling
edits. Exact-head and independent scientific review required.
