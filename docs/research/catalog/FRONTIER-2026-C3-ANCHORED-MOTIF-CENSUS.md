# Frontier 2026 C3 — anchored connected motif census and equality-partition Fourier weights

RESEARCH_INPUT / COMPLETE_FINITE_CENSUS_OR_UNKNOWN. Strict child of #903
exact HEAD 37292d7486824feed831713d0a5505f0d2d379e9; Research 48379016568, INDEX 48379016539,
specialist 48379016882 SUCCESS. Parallel #904 untouched.

## Complete coefficient-free anchored enumeration

Distinct typed weight-four supports, anchor x last, old n<=1024, d<=128.
For m=4,6 all possible realized disjoint balanced trades are among
connected m-owner subsets containing x with no singleton coordinates
(#903). This is a structural superset, independent of all coefficients
and of whether the old assignment is certified. Disconnected
no-singleton sets are excluded: each component >=3 owners by distinct
supports, so only 3+3 at m=6, inconsistent with signed checksum.

Maintain selected owners, branch-excluded owners, union U and repeated
mask R (update R'=R union (U intersection S_i), U'=U union S_i).
Singletons U minus R. With remaining j owners, reject if typed union
size exceeds m or typed singleton count exceeds 2j. If singleton
exists, select one with fewest available owners; any closed completion
must include one of these. If no singleton and j>0, any connected final
completion has an owner touching U outside selected set (a first edge
crossing the selected component); enumerate the union of such postings.
Partition completions by the first included owner in the ordered
candidate list: recurse with that owner, exclude all earlier siblings.
Restore exclusions at return. Induction proves no misses and no
duplicates, including already-closed partial subsets. Terminal leaves
require no singletons. No visited-state cache necessary. Counts of
old owner subsets at most binomial(n,m-1). With D=max old coordinate
load, at depth j selected owners incl anchor, branching <=4jD,
posting scans <=4jD, depth <=m-1. Thus O((1+D)^(m-1)) nodes+scans
for fixed m (constant factors and output excluded from wall time).
In genuine balanced GQ D=O_B(r^(5/2)) gives O_B(r^(25/2)) for m=6,
versus O_B(r^20) raw 5-subset enumeration at n=O_B(r^4).
Not a new ASET bound, not a measured runtime speedup.

## Exact compressed Fourier weights

#903 uses 5^(m-1) gauge-fixed characters and 3 or 10 signs.
Group characters by the partition of m owners into equality classes
of lambda_i. There are exactly 15 partitions for m=4 and 202 for m=6
(Bell(6)=203 minus the 6-block partition, since field size 5).
For a coordinate with incidence mask I and equality blocks B_j,
local factor F_I=(sum over five colors of
4^|I intersection B_j| (-1)^(|I|-|I intersection B_j|))/5,
including empty blocks for unused colors. It depends only on the
partition, not actual color labels. For each partition precompute
integer signed orbit coefficient (#phase 0 - #phase 1) for each sign
using original gauge-fixed enumeration; scalar multiplication
preserves the partition and permutes nonzero phases. Thus sum over
partitions of product of F_I times signed orbit coefficient, divided
by 5^(m-1), is exactly #903 count. Precompute all 2^m-1 local masks.
Native signed int64 safe: local product <=4^(4m) and sum absolute
character contributions <=5^(m-1)*4^(4m) <2^63 for m<=6.
No floating point. Per motif 15 or 202 orbit evaluations, explicit
orbit cap. Check exact divisibility and forest upper, Python additionally
checks local bound and saturation symmetry. Compare #903 original
character method on sampled actual and random motifs.

Full weighted census gives exact expected number of anchored signed
events under iid uniform 51-pattern assignments to ALL owners:
sum over motifs/signs C_sigma/51^m. Use rational arithmetic.
No conditioning on certified old prefix, no claim of probability
of union equaling expected count; union bound <=min(1,E).
If E<1, some joint assignment avoids all anchored events, NOT
necessarily old-only events, nor a continuation of fixed old values.
All realized signed events in certified fixtures must belong to this
universe and have positive sign weight. Distinguish combined q and
left saturation class; sign orientation uses actual anchor side.

## Gates

Native explicit work (nodes+posting scans), motif output and orbit
caps; if exhausted return UNKNOWN with no partial rows, weights or
expectation. Unweighted complete mode returns structural rows only.
Input validation and old n<=1024 retained. Independent exhaustive
subset oracle on W32 (and smaller random fixtures), compare original
#903 Fourier count, reordering invariance and forced closed-partial
branch, 63/64 and 127 bit boundaries, exact cap boundaries.
W32-44 full weighted and every realized event verified, exact expected
10734191276/17596287801 independently reconstructed by JS direct subset
enumeration. First specialist run 48397559664 confirmed complete larger
structural censuses, so extend to full weighted W33-79/159 and W38-425/768,
compare weighted/unweighted literal rows, original Fourier samples, every
realized event and #902 disjoint HH structural counts. Exact structural
counts (order2,order3): (24,15120), (3,1292), (23,36242), (10,663),
(1,314). All retain 20M work/200k motif/50M orbit caps on larger cases.
UNKNOWN is not a structural bound or nonexistence proof. No prefix extension, no main/sibling edits,
no dependent global assignment theorem. Independent review required.
