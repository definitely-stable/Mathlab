# Frontier 2026 C3 — forbidden spectrum and canonical eligible pivot

**RESEARCH_INPUT / EXACT_CONDITIONAL_MULTIPLICITY_LEMMAS / NO_ASET_EXPONENT.**
Strict child of #882 at `223591e391f9e59dc6ab3a381e1a4621bd2a7d02`;
parent Research 47969714816 and INDEX 47969714965 SUCCESS. Main unchanged.
Related #794, #793, #795, #169/#176. New exact-head hosted CI and independent scientific review required.

## 1. Exact model and motivation

Keep the complete fixed typed pair supports and 51 checksum-four GF(5) patterns.
Let A consist of n distinct named original owners, with all subsets of size at most
three having distinct sums. This is a premise, independently verified for frozen
prefixes; pair uniqueness alone does not establish it. Let x have a new distinct
four-coordinate support. For each of its 51 patterns, M2(x) and M3(x) count
unordered positive/negative groups of sizes two or three, disjoint in named IDs,
with x on the negative side. Orientation is fixed, not divided by two again.
The exact forbidden palette is the support of M2+M3. Prior #878 returned one
witness per value, not the multiplicity. A large total witness count need not
forbid many distinct values; total below 51 suffices for extension, but not conversely.

## 2. Two all-n conditional elementary lemmas (not novelty claims)

**M2 <= 5.** Write each trade x+a_i=b_i+c_i. All negative old IDs a_i are
distinct by old pair-sum uniqueness. For two distinct trades i,j, if neither
a_i belongs to {b_j,c_j} nor a_j belongs to {b_i,c_i}, then the equal old triples
{b_i,c_i,a_j} and {b_j,c_j,a_i} are distinct: a_j occurs in the first but not the
second. This contradicts old triple uniqueness. Thus each unordered pair of
trades is covered by at least one directed containment. Each trade has at
most two outgoing containments. For t>0, binom(t,2)<=2t, hence t<=5.
**GF(5) strengthening: M2 <= 4.** If t=5 then all ten possible outgoing
containments are used, every pair is covered exactly once, and both positive
owners of each trade are among the other four negative owners. These
containments form a regular tournament on five vertices (outdegree 2).
It is the cyclic tournament up to relabelling: label vertex 0's two
outneighbors 1,2 with 1->2. Vertex 2 must point to both remaining vertices;
name them 3,4 so 1->3, 4->1. Vertex 3 must point to 0 and 4; vertex 4
points to 0 and 1. This gives i->i+1,i+2 modulo five.
Set b_i=a_i-x in the additive GF(5) vector space, and let T shift the five
indices cyclically. The five equations imply (I-T-T^2)b=0. The operators
commute, and in characteristic 5, (I-T-T^2)^5=I-T^5-T^10=-I,
since T^5=I. Thus b=0, implying all a_i=x, impossible.
So t=5 is excluded. The code enforces the stronger GF(5) bound.
Independent exhaustive test enumerates all 1024 labelled tournaments and
checks the 24 regular cases by modular Gaussian elimination.
No sharpness, attainment or worldwide priority asserted.

**Raw overlap ledger.** Let H3 count pairs (P,Q) of old two-sets P and old
three-sets Q with x+sum(P)=sum(Q), without requiring disjointness. For n>=3,
H3=M3+(n-3)M2. Two common old IDs would imply x equals an old column, impossible
by distinct support. Exactly one common old ID gives a unique reduced 2v2
trade and one extension owner outside its three old IDs; conversely every
such extension produces a raw hit. No overlap contributes M3. Since old
triple sums are unique, each P has at most one Q: H3<=binom(n,2).
For n<3 both M2,M3 vanish. Consequence M3<=binom(n,2)-max(0,n-3)M2.
This bound applies per value, not to the total of all 51 values.

## 3. Complete projection join with no triple table

Reuse exact projection groups of #878. For old negative singleton i, match
positive pair Q with the same outside-S projection and disjoint IDs. For old
negative pair P, let Req be the union of (nonzero coordinates of sum(P) outside S)
and (coordinates in S zero in sum(P)). For a positive triple Q, each coordinate in
Req must occur in at least one of its columns: outside S its required nonzero sum
is fixed, inside S the new column is nonzero. Choose the shortest posting for a
coordinate in Req, with coordinate-order tie break. If Req is empty use all old IDs.
Among the positive triple owners in that posting, exactly one is least.
Enumerate pivot e and residual pair q by the old projected join, rejecting
overlap and nonpalette values; count only if e is the least *eligible* owner of
the positive triple. Counting every pivot would overcount; using the least owner
without checking eligibility would miss valid trades. For fixed negative P and
positive triple Q there is exactly one retained pivot, so the complete disjoint
trade count is exact. Old pair keys are unique and the projection checksum fibre
cap 125 is unchanged. Record one literal witness per nonzero value, not all witnesses.
Quadratic pair records, bounded work in the existing posting/fibre units;
index construction is not charged in that budget. UNKNOWN yields no counts/mask,
and external timeout is not BLOCKED. This is not a new speedup or a sampler.

## 4. Falsification and next step

Native GCC C++17 reference derives from the frozen #878 source, with canonical
eligible pivot and per-order counters. Python validates exact witnesses and
both bounds. Separate radix-five oracle independently enumerates old subset
dictionaries on genuine W32/W33 and compares all 51 counts, raw-overlap
identity, and inherited complete masks. Small zero-projection case and empty
prefix, malformed support and zero-budget controls. W38 frozen 425 and 768
prefix diagnostics compare inherited masks and emit complete spectra; the
full W38 multiplicities are not independently enumerated by the cubic oracle.
An independent JS exact-integer radix-five census reconstructed PG(3,2) and
PG(3,3) from the literal isotropic lines and fixed correlated maps; used the
frozen assignment indices and checked all old pairs/triples and each of the
51 new values, including actual owner overlap. These finite outputs are
frozen regression receipts, not hosted CI or W38 multiplicity evidence:

| Geometry | Old n | Forbidden | Allowed | Sum M2 | Sum M3 | Sum H3 | max M2 | max M3 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| W32 | 44 | 29 | 22 | 2 | 37 | 119 | 1 | 2 |
| W33 | 79 | 2 | 49 | 0 | 2 | 2 | 0 | 1 |
| W33 | 159 | 27 | 24 | 0 | 37 | 37 | 0 | 3 |

The exact selected frozen value is allowed in each case. The first example
demonstrates that raw triple hits may substantially overcount disjoint
six-owner trades (119 versus 37). Counts for W38 await hosted native results.
No W38 extension beyond 768, full-domain UNSAT, asymptotic transfer, main/GIO
mutation or literature promotion. Next: use actual spectra to decide whether
the bottleneck is coefficient-value saturation or work, then persistent
checkpointed continuation and an independent combinatorial upper bound on
distinct forbidden values under structural restrictions. Neither M2<=5 nor
the raw-overlap identity alone proves extension, even for one large owner.
