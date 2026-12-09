# Frontier 2026 C3 — sparse pencil cover cost and controlled native benchmark

RESEARCH_INPUT / EXACT_SPARSE_COST_EQUIVALENCE. Strict child of #897
exact HEAD 500f56bf72b1395dba7abb4fb97c3d16623fe0eb; Research 48265751015, INDEX 48265751021,
specialist 48265751183 SUCCESS. Parallel #898 untouched.

## Exact sparse cost

Each mixed triple U belongs to its unique same-type pair (p,q) or
(l,m). Store for each such pencil the sorted nonempty opposite slots,
represented by two uint64 masks in the bounded d<=128 native scope,
and packed pointers to existing triple posting rows, in opposite-slot
order. Rank of set bit c is popcount of preceding bits (including lower
word if c>=64). Build from exact existing triple map, validate strict
opposite order and one entry per nonempty key. Sparse posting entries
<=4n and owner occurrences unchanged; dense d^2 pencil headers explicit.

For a double-high target (4,4), there are 12 same-type pairs. Intersect
each pencil's mask with the four required opposite slots and enumerate
set bits. This is a bijection onto all nonempty mixed triple postings
contained in the target: each triple has exactly one same-type pair.
Thus W and all eight R_i from #897 are identical, including tie order;
zero lists contribute neither weight nor eligible owner. Retain the
same strict comparison to #893 and same forced star policy. Selected
nonempty lists <=30; canonical least eligible owner, exact full radix
keys and histogram rows unchanged. No probability, approximation,
or new asymptotic ASET claim.

## Selection work

For H double-high distinct keys and Z total nonempty triple occurrences
in their sparse cost computation, old 48H map probes and 192H weight
additions are replaced by 12H direct pencil accesses, 24H mask ANDs,
Z rank operations (one or two popcounts plus bit scan per operation),
and 4Z weight additions. Z<=48H and Z<=full triple posting cost because
every enumerated posting is nonempty. This compares counts, not equal
cost units. Explicit separate selection_cap charges pencil access and
each nonempty record; inherited work_cap charges posting and residual
rows, pair_cap/matched_cap unchanged. On exhausted cap return UNKNOWN
with no mass. Selection index construction and low-key selection not
charged by new cap; bounded input retained. In fixed dimension, selection
work O(H+Z) preserves #895 O_B(r^(17/2)) counted bound; word and map
costs in growing dimension not claimed. No full triple sum store.

Early cutoff lemma (not in native path): after reading any subset of
nonnegative weights, min_i(W_partial-R_i_partial) is a lower bound
on optimal star cost. If >= inherited cover cost, parent wins ties.
Skipping remaining weights would lose exact full triple/star ledgers;
defer a separate qualified cutoff mode. Also every double-high target
has two disjoint representative old supports, each contributes four
distinct triples. Every star omits three of the four triples of one
owner and none of the other, so star cost>=5. This is only a lower bound,
not a new completeness gate.

## Qualification

Tests compare all marginal rows AND exact inherited policy counters
against #897 on five genuine fixtures, small random certified inputs
in adaptive/forced mode vs full-stream #890, forced positive 128-slot
fixture spanning word 63/64 and 127, exact selection cap boundary and
old budget controls. Independent literal support-triple census bounds
HH costs, equals when pair projections distinct. Old prefix validity
is still a separately certified premise.
Separate benchmark job builds #893/#895/#897/new with same GCC flags,
same frozen W38-425/768 inputs, 1 warmup and 5 sequential rotated-order
runs per implementation on one hosted runner. Native end-to-end
process wall time includes pair/index construction and output, excludes
Python certificate/adapter overhead; compare all output marginal rows
on every run. Report all samples, median/min/max, platform/compiler.
No timing acceptance threshold, no CPU pinning/frequency guarantee,
no peak RSS measurement, no cross-machine/general speedup claim.
No main/GIO/parent/sibling edits or W38 extension. Exact-head Research,
INDEX, both specialist jobs and independent scientific review required.
