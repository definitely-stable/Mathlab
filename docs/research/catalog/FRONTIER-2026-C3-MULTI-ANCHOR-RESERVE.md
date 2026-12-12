# C3-multi-anchor-reserve — exact simultaneous two-owner palette reserve

RESEARCH_INPUT. Child of #920 exact HEAD f78bc676b3154c34021f9695198e471daf591294.
Specialist and INDEX SUCCESS; full Research cancelled (foundation
shard), rerun requested, no full acceptance claimed. Draft only.

## Decomposition theorem

Fix certified old B, two distinct new supports x,y. All vectors
have weight4 and checksum4. Cancel common owners in equal subset
sums of order <=3. Checksum separates orders, distinct supports
exclude order1. Remaining disjoint balanced trade has order t=2,3.
If neither anchor occurs, impossible by old certification. Four
classes: x alone, y alone, both same side, both opposite sides.
Orient first active anchor positive. Write respectively
x=Q-L, y=Q-L, x+y=Q-L, x-y=Q-L. Fixed subset sizes (|L|,|Q|)
are (t-1,t),(t-1,t),(t-2,t),(t-1,t-1). Require disjoint fixed
IDs, so counts are exact disjoint signs, not overlapping witnesses.
The compatibility matrix is exactly the zero support of the sum
of the eight order/class counts, broadcasting single-anchor bins.
No probability or independence premise.

## Two exact independent compilers and third oracle

Projected fixed sum engine n<=160,d<=84 stores literal sums with
IDs at order0..3, exact nibble GF5 keys and full equality. Group by
projection outside active supports, join equal projections, discard
overlapping fixed subsets, lookup signed anchor pair key, count all
matching palette assignments. Old-only uniqueness checked raw and
independently. Caps for subset rows, charged work and matched
projection pairs, UNKNOWN no tensor.

Structural engine uses #906 twice (x anchor then y anchor with x
present as support), not coefficient dependent. Connected no-singleton
census complete for actual disjoint 2/3 trades: every connected
component must have equal positive/negative cardinalities (checksum,
imbalance at most3), and a 1v1 component would violate distinct
supports. Hence disconnected actual trade impossible. Orient first
active anchor positive, calculate fixed literal sparse residual, lookup
all compatible pair values. No reuse of projected subset-sum engine.
Structural cap independent. W38 uses this path beyond projected cap.

Sequential #884 on certified B+x for every individually allowed
x, plus both single spectra on B. All per-order counts must equal
y-alone + both-same + both-opposite for each allowed row; illegal
x rows all zero, but structural/projected joint counts still exact.
Independent #880 B verification. No assumption that individually
allowed values are jointly allowed.

## Maximum Cartesian safe rectangle

The initial intersection-closure implementation was exact but
hit its cap on W32 (first specialist 48955068090: 3/4 tests).
Replace it with independent-set DP on the bipartite graph of
incompatibility after deleting rows/columns without any compatible
cell (irrelevant to positive-area rectangles). For each induced
subgraph (L,R), store for each selected left cardinality a the
maximum possible right cardinality b and lexicographically least
pair of masks attaining (a,b). If no conflict edges, retain every
left cardinality with all available right vertices. Otherwise if
disconnected, convolve component tables, retaining best b for each
sum of a; no cross-conflict. If connected, choose maximum-degree
vertex, exhaust exclude and include branches; include removes all
neighbors and adds vertex to child's table. Memoize exact masks.
This proves by induction that each retained cardinality optimum
is exact. At equal (a,b), lex least masks preserved under union of
disjoint components, since sizes are equal and first differing
vertex determines order. Optimize area, tie larger min side then
lex domains; Pareto frontier from nondominated cardinality pairs.
Budget charges cache-miss states and table insert attempts; cap
returns UNKNOWN, no claimed optimum. Exponential worst case.
Initial local independent direct radix5 subset sum intersections
with overlap subtraction reproduced all counts without projection:
W32 [0,28,0,0,0,60,4,125],1336 compatible, max area494 (19x26);
W33 [0,23,0,0,0,42,0,15],1502 compatible, max943 (23x41).
No universal palette theorem.

## Qualification

Exhaustive all 512 binary 3x3 matrices; small literal dense GF5
all2601 assignments, same/opposite 2v2 controls, projection and event
caps; W32-43 and W33-158 from certified recolored incumbents,
W38-425 frozen prefix plus next two supports (no growth claim).
Record entire exact tensor, bit rows, maximal rectangle, old certificate,
and sequential/projection/structural ledgers. No main/parent edits.
