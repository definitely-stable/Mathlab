# Frontier 2026 C3-W38-delta — frozen hosted 832 and conditional delta verification

**Status:** RESEARCH_INPUT / HOSTED_832_RECEIPT / CONDITIONAL_DELTA_CANDIDATE.
Parent #885 exact HEAD `0ef5e5b92239b65258adc96f080b9b79cf0e75cb`;
Research 48129662023, INDEX 48129661703 and specialist 48129662006 SUCCESS.
Independent scientific review of parent still pending. Sibling #884
forbidden-spectrum remains independent; no mutation or implied merge.

## 1. Original hosted artifact audit

Artifact 16199018246, job 147702100037, original ZIP 2090 bytes,
SHA256 dffa88dfa809d740ef211f216a02f0431c43dd00007430cd723259d79b33fdf1
matches GitHub metadata and the downloaded bytes. Three literal members:
checkpoint.json, first.json, second.json. Both reports COMPLETE.
All 8 parent protocol tests SUCCESS. First extension 768->769, restarted
extension 769->785->801->817->832. Returned charged search work
668701 + 11980437 + 12896366 + 14282178 + 14923813 = 54751495.
Not an execution time or full cost. Recomputed canonical assignment
digests for all six boundaries from the downloaded original checkpoint,
including the exact #882 anchor. Freeze 64 suffix indices and source,
full-source and assignment digests in frontier-2026-c3-w38-832.json.
Final reported full independent coverage: 832 singles, 345696 pairs,
95642560 triples. Total 95989088 nonempty subsets.
Hosted replay of source identity and all sums is mandatory in this child.
No local native rerun performed.

## 2. Conditional theorem and counterexample to unconditional use

Let A be the unchanged certified first m original columns; B extends
A by n-m columns on the same ordered supports. Let O_k be the set
of k-subsets entirely in A and D_k the set with largest original ID >=m,
k=1,2,3. Then uniqueness of every k-subset sum of B is equivalent to
(i) uniqueness on O_k, (ii) uniqueness on D_k and (iii) disjoint sum images
of O_k,D_k. Checksum separates the different subset sizes. The proof is
the disjoint partition of the domain. In particular
|D_k|=C(n,k)-C(m,k). For k=3 and n=m+b this is
b*C(m,2)+m*C(b,2)+C(b,3).

Linear GF5 routing gives necessary equality of bucket labels for equal
full keys. Route pairs by largest ID as in #880. For each order and
bucket sort only D_k keys, reject duplicate, and if nonempty scan O_k
and binary-search the sorted exact radix-five keys. If D_k is empty,
skip the corresponding old bucket. Verify exact counts for old scanned,
old skipped and new enumerated. On collision return two literal sorted
distinct subsets, at least one with a new owner; adapter recomputes
dense GF5 equality and signature. Status DELTA_VERIFIED is conditional,
not certification of the old prefix. A rectangle with old-only pair
collision and m=n returns DELTA_VERIFIED while full verifier rejects.
This is intentional, and prohibits using a hash or delta status alone
as trust. Same original geometry of the old prefix is a premise;
the frozen path reconstructs it from the pinned genuine W38 model.

The new C++ verifier derives routing/key arithmetic from #880, not from
the search engine. It is not an independent reimplementation of #880.
The unmodified #880 full sort and dense small-instance oracle are
comparators. Parent #885 publication remains unchanged: full verification
on every checkpoint, delta is not a trusted replacement in this slice.

## 3. Exact resource accounting

Let d_b and o_b count new and old sums in one order/bucket. Delta keys
sorted = sum d_b; old keys scanned = sum_{d_b>0} o_b.
Key vector payload peak = 32 max d_b bytes rather than 32 max(d_b+o_b).
Same quadratic 4*C(n,2) byte pair-ID payload, and routing/columns/allocator
overheads are extra. Counted key work (not CPU time) is
sum d_b + sum_{d_b>0} o_b, at most total subset count. Comparison work is
O(sum_{d_b>0}(d_b+o_b) log(1+d_b)), plus routing, generation and I/O.
Old scan can remain cubic, and binary search can be slower than full
sorting. No O(b*n^2) end-to-end guarantee or benchmark claim.
For 768->832 exactly 20490976 new nonempty subsets vs 95989088 total.
Parent #885's seven full verification calls at 768,769,769,785,801,817,832
enumerated 580242277 nonempty subsets, derived from successful call
sequence and exact binomial counts, not a measured native counter.
This motivates the delta candidate but not unconditional speedup.
Cap applies to new bucket size and planned old+new key work; explicit
UNKNOWN on pair, plan, bucket or sum cap. No persisted cubic index.

## 4. Hosted qualification and continuation

Tests: frozen receipt, W32 dense oracle and streaming independent
signature census at multiple cuts/h, exact cross and new-new collision,
old-only counterexample, identity and four resource gates.
Specialist workflow independently full-verifies 768 and 832 and compares
conditional delta at 832; outputs full and delta count ledger and frozen
checkpoint. Then uses unchanged #885 to attempt 896,960,1024 with bounded
32-owner segments and exact full verification per published checkpoint.
Honest BLOCKED/UNKNOWN/timeouts can stop before target. Publish 832
qualification artifact before continuation, and continuation artifact even
on normal step failure; external cancellation still can prevent upload.
No later size claimed until original artifact checked. Research and
INDEX also required. No main/parent/GIO/canonical literature mutation.
No full W38, ASET exponent, global UNSAT, Lean or novelty claim.
