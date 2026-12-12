# C3-conditioned-cover — disjoint branch certificates with odd-cycle cuts

RESEARCH_INPUT. Strict child #928 7a753ece6dd1427d5fb3ac9b3d50778fc86966e3, all three exact-head CI SUCCESS.
Original artifact16614755534 SHA256 1eb5a6ccec06a96f25acce827157d7563b1a8ce4418fba3596d4a415c1886c34 and CRC rechecked.
No parent/main/sibling edits.

## Exact conditioning

Let A be individually allowed vertices, K kept, X deleted, disjoint.
For every original essential edge e disjoint from X, require one
deletion in e minus K. Empty residual edge means no extension.
Singleton forces deletion; repeat to fixed point. Remove duplicate
edges and supersets of a pair (after singleton closure remaining
arity is 2 or 3). These operations preserve exactly the satisfying
extensions. Branch on an unassigned vertex incident to a live edge:
keep or delete. Children partition all assignments, unlike #928
overlapping edge branches. Every ancestor size inequality continues
to hold in each child. Prior complete #928 certificate, when present,
is checked independently and supplies a global cap and root cuts.

## Odd-cycle inequalities

A simple cycle of 2k+1 residual binary edges requires >=k+1
deletions on its vertices: sum all edge inequalities, divide by2,
round upward. Chords do not invalidate this. Enumerate triangles,
pentagons and heptagons, bounded by 256 unique supports (hard512),
50k path visits per node, shortest first. Missing cycles only weaken
the bound. Verifier checks each literal cycle with distinct vertices
and all consecutive residual binary edges including closing edge.
Rows are free vertices only; integer packing capacity as in #928.
RHS uses all remaining vertices including K, because packing
bounds additional deletions. Cardinality lattice enumerates sizes
between kept counts and remaining counts; exact third size bound.
No floating objective or infeasibility status accepted.

## Generator and proof contract

Greedy conditioned completion and maximal reinsertion proposes safe
lower bounds, with independent full graph validation. Optional
SciPy HiGHS dual proposals clipped/floored to integer capacities,
91 root directions, nine child directions and up to three additional
directions chosen near reciprocal current size maximizer. Best-first
disjoint branching, 81 nodes default hard161. Every unsplit node
retains a verified upper bound; global upper max leaves, capped
by independently checked prior. COMPLETE iff upper equals lower,
otherwise BOUNDED. Prior proof embedded, not a bare claimed number.
Checker reconstructs reductions, verifies states, every cycle,
rational weights, lattice bounds and both branches, rejects missing
children and false states. No dependency on numerical solver.
Node and path caps not wall-clock caps. No claim that incomplete
cycle discovery or bounded search proves global infeasibility.

## Qualification

All 256 small ternary hypergraphs vs literal box enumeration,
residual unit/conflict controls, 5/7-cycle and malformed-cycle
checks, tree mutations. Genuine W32-42/W33-157/W38-425 tensors
requalified via #925, prior #928 re-generated and verified, safe
incumbents retained and upper never worsens. General Research uses
dependency-free greedy proposals, specialized CI pinned LP mode.
Record full certificates and raw bounds even if no improvement.
No new W38 growth, general ASET bound, independent scientific
acceptance, merge, or universal polynomial complexity claim.
