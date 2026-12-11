# C3-exact-transversal-block — exact four-owner residual constraint compilation

RESEARCH_INPUT. Strict child #912 3eb388d70c2fb12cf35e33ac02ecf6d6c572f68c; exact-head Research 48696496451,
INDEX 48696496462, specialist 48696496454 SUCCESS. Parallel #913/#914 untouched.

## Exact necessary structural bound

For every realized signed anchor event at fixed old assignment I,
every all-palette repair must change at least one of its old owners.
Enumerate all subsets of the union of witness edges by increasing
cardinality up to four, preserving every minimum transversal.
A minimum set contains no owner outside the union (otherwise delete
that owner). Complete enumeration proves minimum tau and all blocks.
W32-44 after #910: 8 disjoint signed events (not pairwise disjoint),
8 forbidden values 2,10,15,27,28,33,37,43, tau=4, 31 blocks.
Maximum disjoint packing=3 (separate local diagnostic); exact tau
strictly improves packing bound. If a tau-block repair succeeds, it
is a global Hamming minimum; if every tau-block is exhausted, lower
bound rises to tau+1. Neither claim global UNSAT.

## Exact finite old and anchor constraints

Small envelope N<=49 including anchor, dimension<=15, block<=4.
Native independently enumerates every connected 4/6-owner subset with no
singleton coordinate and all 3/10 balanced sign splits. All possible
disjoint collisions included: a closed component has >=3 distinct
owners, so disconnected six would be 3+3, impossible under signed
checksum. The first implementation included those harmless candidates;
explicit connectivity now agrees with #906 even for disconnected anchors.
Support pruning by singleton count>4*remaining sound. Old sums
certified before search, distinct support and checksum exclude
order-one and unequal-order collisions; cancel overlaps. Every
event represented by literal old owner bitmask, sign mask and
baseline signed GF5 residual (anchor excluded). Nibble encoding:
each coefficient 0..4, addition 0..8 has no interdigit carry;
( digit +3 ) high bit detects >=5, subtract 5 at those digits.
Negation via reduction of digitwise 5-x. Exact, not hash equality.

For fixed block R and each event, subtract baseline contributions
of active owners from residual. Let A subset R be its actual mutable
participants, signs sigma. Need sum_A sigma_i v_i = -fixed for old
events; for anchor events need -fixed - sigma_x x_p for some p in
51 palette. Outside union of active supports the RHS must vanish.
Precompute signed anchor palette projections outside each active
union to enumerate only compatible p. Group by A and sign mask;
deduplicate full exact GF5 right-hand-side keys. Constant violation
rejects block. For each group split active owners into two halves
of <=2, enumerate each signed sum and mixed-radix tuple index;
join exact complementary keys. Mark forbidden subtuples in a table
for A, union across signs and events. This is equivalent to all
old/anchor equations, including those created by multiple changes.
DFS over domain values checks every table when its last variable is
assigned; complete exhausted block has no feasible tuple. A first
solution suffices to attain the proved lower bound; no need to
enumerate later blocks. No claimed lex minimum among all blocks.
Memory bounded by prod_i(1+|D_i|) table cells (<=51^4) per block.
Compilation may still be expensive; caps not a walltime bound.

Explicit subset-node, signed event, compilation and search counters;
UNKNOWN yields no partial assignment or lower-bound increase.
Initial/final complete #880 verification, independent #884 spectrum,
#906 anchored event count and baseline literal witnesses. Native
global enumeration independent of #906. Small full Cartesian
differential including illegal old assignment, exact caps, triangle
packing-vs-transversal. Genuine W32 all 31 candidate blocks (stop at first solution). First
specialist 48777594422 SUCCESS found first block (1,4,15,35), new
values (14,4,8,8), all51 allowed. Add portable independent positive
certificate checker: validate actual baseline witnesses, exhaust all
smaller hitting sets and compare all 31 at distance4; independently
verify baseline/final old sums and every anchor extension by literal
GF5 sums. No native compiler or census needed for proof of minimum.
Check maximum packing3, reject mutated witness list and assignment,
JSON roundtrip, disconnected 3+3 control. If negative, all blocks
must exhaust; no independent formal UNSAT proof beyond exact native
algorithm and differential tests. No W38 extension,
no asymptotic ASET claim, no main/parent/sibling edits. Independent
scientific review and exact-head CI required.
