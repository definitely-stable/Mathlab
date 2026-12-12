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

## First qualification and acceptance lock

First HEAD e629f4c7a90f85a6992c7bf474078995e8ff94be, specialist run48971793799/job150624049209
SUCCESS 3/3 in61.239s; INDEX SUCCESS. Original artifact16615328759,
SHA256 e98aea99e9d68c4deff6410d2a700cb8e2048783f8a7a5fab022c4020638efcf.
Local independent set-based residual reduction and full integer
3D lattice checks reproduced every node and all cuts; embedded
prior certificates identical to original #928 ZIP objects.

* W32: [3042,4563] -> [3042,3432], root4186, 81 nodes /41 leaves,
  258 forced deletions,1006 cuts,68419 coefficients,20711 cycle rows
  (629 triangles,10359 pentagons,9723 heptagons across nodes).
* W33: [5060,5775] -> EXACT5060 (11x20x23), root5720,63 nodes /
  32 leaves,182 forced deletions,709 cuts,23162 coefficients,1870
  cycle rows (70 triangles,300 pentagons,1500 heptagons). Every leaf
  upper <=5060; six leaves upper5060. No claim of unique optimum.
* W38: EXACT41230 via independently validated inherited certificate;
  root already closed, no new LP calls or new proof of tensor.

Full original root pair graphs have respectively 15/5/0 triangle
supports and 221/51/0 pentagon supports. Cycle counts in proof are
across node states, not distinct original cycles. Independent local
check verified CRC, graph identity, prior proof, all145 new nodes,
74 leaves,1715 cuts,91581 numerators,22581 cycle rows,440 forced
deletions. New specialist regressions require W32 upper<=3432 and
W33 exact5060, W38 exact41230. Preserve prior checks and enforce
recorded node/cycle/path caps. Path work is generator telemetry,
not a mathematical premise or independent replay of discovery.
