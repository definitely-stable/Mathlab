# Frontier 2026 C3-W38-verifier — exact signature partition with bounded sorting payload

**Status:** RESEARCH_INPUT / EXACT_PARTITION_THEOREM / FINITE_ROUTING_LEDGER. Parent #879 exact HEAD 72b8ab269d0bdd79556b80fa6d17ebad28423f2a; prior 41/41 current-head workflows SUCCESS. Related #793, #794, #795, #169/#176. Main last verified f42aa108a2f9e15dadebf5c45fa4923cc435742b. No full W38 witness, asymptotic ASET exponent, external theorem or Lean claim. Independent scientific review and new exact-head hosted CI pending.

## 1. Independent verifier problem and exact partition

For a fixed full coefficient assignment on named, distinct weight-four supports in GF(5)^m, with nonzero coefficients and checksum 4 per column, verify distinctness of all sums of distinct subsets of size 0..3. The four cardinalities have distinct checksums 0,4,3,2 mod5; check orders 1,2,3 separately. Any equality between distinct subsets of the same size is a real collision; cancel common owners if a disjoint witness is needed. No assumption of the prefix invariant, and no search hash table, projected forbidden palette, or posting index is used.

Fix a deterministic h-by-m matrix L over GF(5). Let sigma(v)=Lv. Encode the h residues in radix five as a bucket label in 0..5^h-1. Equal vectors necessarily have identical sigma; the converse is not required. Therefore a finite family of full vectors is pairwise distinct iff within every signature bucket its full vectors are pairwise distinct. In particular, even h=0 (one bucket) is exact; the routing matrix does not need to be injective, random, full rank or balanced. No fingerprint ever certifies equality or inequality inside a bucket.

Use a fixed integer mixing function of coordinate and signature-row indices to choose entries of L. This is a deterministic routing heuristic, not a probabilistic correctness assumption. Increasing h refines the partition because previous rows are retained. The maximum bucket size cannot increase. A uniform bucket size or 5^h-fold reduction is NOT guaranteed.

## 2. Exact enumeration with an index of pair IDs, not full triple keys

Let n be the number of input rows, numbered 0..n-1 in their original input order. For each old unordered pair i<j store the packed integer j*n+i in the group at sigma(v_i)+sigma(v_j), using digitwise GF(5) addition. Build each group in increasing j then i order. The bound n<=5265 implies j*n+i<2^32, so one uint32_t suffices. Reserve group sizes in a preliminary pair counting pass. No full pair-sum keys are retained in this routing index.

For target signature b and a chosen largest owner k, retrieve the group at b-sigma(v_k). Its initial segment of packed values < k*n consists exactly of pairs i<j<k. A lower_bound yields its length. Thus the exact number of triples in bucket b is
    T_b = sum_(k=0)^(n-1) #{p in pair_group[b-sigma(v_k)] : p<k*n}.
The same segment enumerates every matching triple exactly once, since every triple has one largest owner. This proof includes overlapping supports, cancellations, repeated signature values, and equal full sums; no collision is excluded in advance. Sum T_b = binom(n,3). Counts for orders 1 and 2 follow directly from the singleton and pair groups. Freeze the complete routing ledger, including empty buckets, before sorting. Require exact total counts at each order and exact generated count per bucket.

For every order and every bucket, generate the full keys only for that bucket, sort them, compare adjacent full keys, and release the key vector before the next bucket. Full keys are two unsigned 128-bit radix-five blocks (42 digits each); this representation is injective for m<=84, since 5^42<2^128. Sparse updates use literal column coordinates and residues, not the routing signature. A duplicate full key triggers re-enumeration of that bucket to recover two distinct original ID subsets. The Python adapter independently recomputes their dense GF(5) sums and signature; shared IDs are permitted for equal-sum witnesses, but no repeated ID within a subset.

## 3. Resource gates and complexity

Let B=5^h, M=max_(order,b) bucket size, T=binom(n,3). Routing index holds binom(n,2) uint32 IDs (4 bytes each), plus O(B+n*m) bookkeeping and input columns. A bucket holds at most M full keys (32 bytes per key on the intended GCC ABI). Thus exact record payload is 4*binom(n,2)+32*M bytes; additional container, allocator, stack, input and process overhead is excluded. No RSS cap is claimed. There is no disk spill. Native bounds: n<=5265, m<=84, h<=6. Separate explicit pair-count, B*n planning lookup, maximum-bucket-record and total-enumerated-sum gates. Pair and plan caps are checked before building pair groups. Bucket and sum caps are checked against the exact census before enumeration. Allocation failure/timeout is not acceptance; native nonzero exit or Python exception fails closed.

Planning takes two pair-signature passes O(h*n²), plus O(B*n*(h+log n)) for all lower bounds; memory O(n²+B+n*m+M) fixed-width records. Verification requires generating all n+binom(n,2)+T keys even when memory is small, plus bucket sorting cost bounded by O((n+binom(n,2)+T)*log(max(2,M))) and enumeration lookup overhead O(B*n*(h+log n)). A collision can stop early; re-enumerating its one bucket adds at most one bucket's work. No claim that full W38 is fast. Default sum budget 30 million and default bucket budget 150000; full W38 verification would require explicit larger budgets, an actual candidate assignment, and measured resources. PLAN_ONLY emits counts, never verifies uniqueness. UNKNOWN emits no verification on refused preflight. VERIFIED requires every bucket and all cardinalities covered. Independent host tests use h=4 and a 25000-key cap for the existing 425-column certificates.

## 4. Independent routing observations (not native execution)

An independent JavaScript implementation reconstructed the four actual geometry/map instances, computed the same linear signatures, and counted subsets by a different algorithm: maintain signature-count vectors A1,A2,A3, append each owner in decreasing order 3,2 and update counts by translation with its signature, then increment A1. This counts all distinct subsets once without constructing pair-ID groups or using largest-owner prefix searches. All exact integers are within binary64 integer range (counts and checksum products). The frozen card stores totals, maxima, nonempty counts and weighted bucket checksum mod 1000000007 for h=2,3,4, for each order. Hosted tests also compare every bucket against a separate Python streaming DP.

| Fixture | n | h=2 max triples | h=3 max triples | h=4 max triples |
|---|---:|---:|---:|---:|
| W32 |45|601|137|40|
| W33 |160|26974|5558|1200|
| W34 |425|510182|102602|20807|
| W38 first 425 |425|509093|102210|20723|

For the W38 prefix h=4, maximum triple bucket 20723 instead of 12704100. Key payload 663136 bytes and pair-ID payload 360400 bytes, combined 1023536 bytes (~0.976 MiB) versus 406531200 bytes (~387.70 MiB) for the old full triple key vector alone. These are counts and payload arithmetic, not measured RSS, latency or new witness coverage. Existing certificates remain the input.

Separately plan the FULL actual W38 support universe with all patterns 1111 (diagnostic, not a witness). At h=5 (3125 buckets), exact totals (5265,13857480,24310639080), maxima (7,4648,7789344). Pair-ID payload 55429920 bytes; peak full-key payload 249259008 bytes; combined 304688928 bytes (~290.57 MiB), compared with a hypothetical full triple key vector 777940450560 bytes (~724.51 GiB). Actual candidate distribution may differ; no bound from this diagnostic on future coefficient assignments. Full W38 plan-only hosted test must never return VERIFIED.

## 5. Implementation and acceptance

New native GCC C++17 verifier in research/frontier_c3_w38_verifier.cpp; Python adapter and independent census in research/frontier_c3_w38_verifier.py; tests in research/test_frontier_c3_w38_verifier.py. Preserve original support row identity, reject invalid palette values, duplicate supports and out-of-range dimensions. Exact per-bucket plan, independent signature DP and frozen independent counts, full sorting of already certified W32/W33/W34/W38-prefix with bounded payload, budget refusal, deliberately degenerate h=0, synthetic 2v2 and genuine D6 3v3 negative controls, literal original-ID witness checks. Full 5265-owner diagnostic is plan-only. No change to previous search or verifier gates, no main/GIO or canonical literature mutation. Committed native implementation not locally executed in this turn; exact-head hosted CI is next execution gate. Independent scientific review remains pending.

## 6. Next gate

After successful exact-head CI, advance C3-multi-pivot: exploit multiple mandatory coordinates and exact residual support to reduce candidate-query work, with disjointness and cancellation safeguards and full-mask equivalence. Then construct progressively larger genuine W38 prefixes under explicit search budgets; verify with this independent partitioned method, report measured wall time/RSS separately, and do not claim full W38 until all original flags have accepted coefficients and all distinct-subset sums are verified. Asymptotic extendibility remains open.
