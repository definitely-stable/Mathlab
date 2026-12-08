# Frontier 2026 C3 — local palette spectral energy and marginal bounds

**RESEARCH_INPUT / EXACT_CONDITIONAL_FINITE_SPECTRUM_AND_MARGINAL_LEMMAS.**
Strict child of #886 at `67ef53b15982b295e3b940f660804199ae830d9b`;
Research 48133780487, INDEX 48133780769, quotient specialist 48133780488 SUCCESS.
Sibling #888 independently freezes W38-1024 and radius-one repair; all three
exact-head CI SUCCESS. No sibling merge or dependency here. Related #794/#793/#795.

## 1. Exact local palette graph

For a fixed projection outside S of size four, the two inside checksum
slices for old (k-1)-sets and k-sets have 125 vertices each and checksum
difference 4. Prefix uniqueness through order 3 gives literal distinct
inside residues in each fibre. Full-support differences form a bipartite
translation graph between these slices, degree 51, 6375 edges.
Translate the two sides to the checksum-zero group G (dimension 3).
The adjacency is convolution with a translated palette indicator; its
singular values are the absolute character sums on the 125 characters,
represented by t=(a,b,c,0). Translation changes phases only.
For h_j=number of palette p with t dot p=j mod 5 and
C_i=sum_j h_j h_{j+i}, the exact squared singular value is

(2 C0 - C1 - C2 + (C1 - C2) sqrt(5))/2.

The 125 literal character histograms give the following exact types,
written as (u,v): multiplicity for squared value (u+v sqrt(5))/2:
(5202,0):1; (327,13):8; (327,-13):8; (27,9):6; (27,-9):6;
(27,1):24; (27,-1):24; (27,7):12; (27,-7):12; (2,0):24.
Thus lambda_2=sqrt((327+13 sqrt(5))/2)<sqrt(179), approximately 13.343.
The exact enumeration, trace identity and literal graph tests are executable.
This is a finite elementary calculation, not a novelty or optimality claim.

For a,b distinct inside residues in the two sides, decompose their indicators
into constant and zero-mean parts, and apply Cauchy-Schwarz and the operator
norm lambda_2 on the zero-mean subspace. The number H of full-support
cross-pairs satisfies

|125 H - 51 a b| <= lambda_2 sqrt(a(125-a)b(125-b)).

Use integer sqrt of 179 times the radicand for conservative integer bounds.
Combine with degree upper min(ab,51a,51b) and complement lower
max(0,a(b-74),b(a-74)). The density 51/125 is not an upper bound or lower
bound without error: singleton full- and partial-support controls disprove
both. This spectral bound is not claimed to be sharp for every (a,b).

## 2. Marginals give exact mass without all difference joins

For a fibre, let c_J be the cross-pair count agreeing on all slots of J.
It is an inner product of integer histograms restricted to J, including
multiplicities. Write C_i=sum_{|J|=i} c_J. Different checksum slices make
C_4=0. Inclusion-exclusion therefore gives

H=ab-C_1+C_2-C_3.

With only one- and two-slot moments, a rigorous upper is
min(ab-max_{|J|=1} c_J, ab-C_1+C_2, degree/spectral upper),
and a lower is max(0,ab-C_1,spectral/complement lower).
This is a per-fibre truncated Bonferroni bound, not an independence model.
Using three-slot moments makes the raw full-support mass exact. This
reorganizes #886 support inversion into small within-fibre inner products;
no full-residue join is required. It does NOT give the distinct forbidden
mask or literal witnesses, so it cannot replace #884 when these are needed.

Sum H over the matching projection fibres at k=2,3 to obtain H2,H3.
Under #884/#886 prefix conditions, the exact full-support disjoint mass is
E=H2+H3-max(0,n-3)H2. The upper ledger uses exact H2 (singleton/pair
marginals) and each upper on H3, subtracting the same exact overlap.
Thus any upper U<=50 implies >=51-U allowed values; E=0 implies all 51.
The bound can be much weaker than the distinct mask. No all-order or
asymptotic extension result is asserted.

## 3. Implementation and acceptance

Separate native radix-five streaming census derived from #886 enumerates
all old triples once; retain only four-digit inside codes of triples in
projection groups hit by old pairs. Each matching fibre has <=125 codes
by prefix uniqueness; matched duplicates fail closed. Store O(n^2) pair
and matched-code records, not the complete triple table. For each matching
fibre compute histogram inner products over the 14 nonempty proper slot
subsets and emit sizes and moments. No pair/triple residue cross-product.
Work O(n^3+125^2 * number of matched fibres) with fixed palette/dimension
(a loose constant bound; the histograms themselves are linear in row count
and fixed 125 bins). Not an end-to-end subcubic algorithm or runtime claim.
Explicit subset and matched-row budgets return UNKNOWN without a ledger.
Prefix correctness remains a separate premise, not proved by the stream.

Hosted tests: exact spectral census, trace, deterministic graph comparisons,
density-only falsifiers, strict improvement on a large local fibre; small
native cases against #886 including actual overlap and partial-support
control; compare five genuine W32/W33/W38 old-prefix receipts to #886
exact-head hosted logs (all old 75,202,816 triples at W38 n768).
No main/parent/sibling/GIO edits, no W38 extension. Independent review
and exact-head CI required. Next: use actual sparse-fibre profiles to decide
whether spectral or marginal bounds are useful; derive non-enumerative
bounds on projected histogram moments from typed GQ geometry/C2.
