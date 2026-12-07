# Frontier 2026 C3-hybrid-search — credit-funded resumable exact palette search

**Status:** RESEARCH_INPUT / EXACT_HYBRID_POLICY / FINITE_WORK_LEDGER. Parent #878 exact head 1a513457cfc235267dd3870a8d6c5e6e9ebe046c; 39/39 prior current-head workflows SUCCESS. Related #793, #794, #795, #169/#176. Main last verified f42aa108a2f9e15dadebf5c45fa4923cc435742b. No full W38 witness, asymptotic ASET exponent, external theorem or Lean claim. New hosted CI and independent scientific review pending.

## 1. Problem and choice of policy

#877 is an exact individual-pattern test using the persistent pair index; #878 extracts the complete forbidden mask by complement projection. Both require the old prefix to have all distinct-subset sums through size three unique. The objective here is to choose the FIRST allowed pattern in a fixed priority permutation of the 51 indices, or return -1 only if all 51 have been proved forbidden. Finding one extension is distinct from computing the entire mask. No unconditional choice of faster engine follows from the preceding asymptotic record bound.

A pilot one-shot policy (batch after two direct failures, budget equal to accumulated direct work) discarded incomplete batch state. It was ineffective in the independent control cases, motivating this new resumable policy. The selected default threshold two is an experimental parameter, not a theoretically optimal or universally faster threshold.

On each new support:
1. Check patterns in priority order by #877, rejecting only on a literal collision.
2. After k failures (default k=2, configurable 1..51), start one #878 batch cursor. Let d be the accumulated direct work for THIS support and b the accumulated batch work. Grant it d-b additional units; after exhausting credit, suspend it, retaining all projection groups and traversal cursors.
3. After each subsequent direct rejection, resume the SAME cursor with the new credit. If batch completes, choose the first allowed pattern in the original full priority order. If a direct test succeeds, discard the incomplete cursor and accept that pattern. If all 51 direct tests reject, report a known blocked support. Threshold 51 never starts batch.
4. A separate global charged-work budget applies. Exhaustion without a decision returns UNKNOWN; do not mark the unprocessed owner as a proved rejection. Empty prefixes can accept without a charged operation.

The batch engine is finite and can resume in the middle of pair-group construction, singleton targets and fibre visits, pair targets, pivot visits and fibre visits. It may terminate when all 51 forbidden bits are proved, or after full traversal. Partial forbidden masks are never interpreted as complete. No mutation of the accepted-prefix index while either query is active. The shared persistent pair index is updated only after acceptance. The standalone query mode accepts a caller-certified frozen prefix (checks supports and pair uniqueness, not old triple uniqueness).

## 2. Correctness and work guarantee

Both engines are exact by #877/#878. Direct rejections eliminate a prefix of the priority list; a complete batch mask determines the same minimum allowed index. A resumed batch is a deterministic uninterrupted traversal with pauses, not a random sample. Hence direct, batch and hybrid return the same decision whenever complete, even if all 51 are blocked. For a fixed owner order and priority generator, induction proves identical accepted/skipped owners and coefficients across completed constructions. No assertion that this greedy constructor accepts every owner. A blocked prefix is not global UNSAT.

Define charged units, independently of elapsed time:
- Direct: one per singleton pair-gate target, one per old-pair triple target, one per candidate posting visit.
- Batch: one per projected pair record built, singleton target, old-pair target, pivot visit, and matched fibre row.
Include empty target lookups at their target/visit unit; bounded dimension <=128 gives bounded coordinate loops per unit. Exclude shared accepted-index insertion, input parsing, cursor allocation (including its all-owner vector), hash probes/rehash variability, and output. Counts do not equate costs per unit, time, or memory.

Let D be the work of the pure direct first-allowed query, B the work of the pure batch query (same prefix and support), H=d+b for the hybrid. Direct work is a prefix of the pure direct work, d<=D. The credit rule maintains b<=d, and the resumable cursor never rebuilds so b<=B. Therefore

    H <= min(2D, D+B).

This holds for every complete query on a valid prefix, and sums over identical completed construction paths. The bound also applies to charged partial work relative to the complete direct/batch workloads on that same query, because neither cursor can exceed its corresponding complete traversal. It does NOT give a constant factor relative to min(D,B) (an individual direct test can itself be costly), a wall-clock bound, or a worst-case hash probe guarantee. Fixed-width storage remains O(n²) records, with an additional projected pair index only for a live batch. The credit policy avoids unbounded counted extra work relative to direct search, not unbounded time or RSS.

## 3. Independent finite observations

Independently reconstructed genuine W32/W33 prime-field geometries with the existing correlated maps. Used the #874/#875 certified old coefficient assignments and the complete masks independently verified in #878. Computed individual-query work using exact radix-five integers (dimension <=20, exact binary64 integer representation) and literal pair equality, appending pairs in the same increasing second-owner order as #877. Verified every individual classification against the frozen complete masks (153/153). Batch work is computed from the independently measured #878 complete traversal counters as 2*C(n,2)+n+posting visits+fibre rows, because these masks contain allowed patterns (no early all-blocked exit). Simulated the resumable credit schedule exactly from individual costs and B, not native wall time. Ascending priority is a natural fixed order; blocked-first is an explicitly adversarial stress order constructed with advance knowledge of the forbidden mask, NOT a practical selection heuristic.

| Prefix | Priority | Pure direct D | Pure batch B | Hybrid H | Hybrid direct trials | Batch completed |
|---|---|---:|---:|---:|---:|---|
| W32, n=44 | ascending |37910|15454|34187|3|yes|
| W32, n=44 | blocked first |212046|15454|34187|3|yes|
| W33, n=79 | ascending |27695|32972|27695|1|no|
| W33, n=79 | blocked first |52450|32972|77205|3|no|
| W33, n=159 | ascending |292280|325338|292280|1|no|
| W33, n=159 | blocked first |3649733|325338|657682|3|yes|

All three modes select 6, 0, 0 on the corresponding prefix under both priorities. On the stress cases W32 and W33 n=159, charged work reductions are about 6.20x and 5.55x relative to direct; the hybrid has higher work than direct in the W33 n=79 stress case (1.47x). Ascending W32 improves by about 9.8%, the other two ascending cases are unchanged. Pure batch has lower charged work in both high-block stress cases, illustrating the cost of online adaptation. No universal acceleration or measured runtime comparison. These are independent JS finite computations and arithmetic schedule simulation, not local execution of the newly committed C++.

The method card freezes all counters for hosted native reproduction, including partial batch work, switches and resumes. Do not select thresholds after looking at stress masks and claim prospective speedup.

## 4. Implementation and acceptance

`research/frontier_c3_hybrid_search.cpp`: bounded GCC C++17 native query and whole-construction modes, shared exact #877 bitplane pair index, independent #878-equivalent resumable cursor, pure direct/batch and credit-funded hybrid, global work budget and explicit UNKNOWN. Python adapter `frontier_c3_hybrid_search.py` validates ledger and frozen prefix, and supplies an independent arithmetic schedule reference. Native bounds N<=5265 and m<=128 are representational limits, not resource guarantees.

Hosted tests reproduce all six frozen work ledgers, priority equality, resume and exact budget boundary, all-blocked arithmetic control, fixed-seed W32/W33 direct/hybrid replay and independent radix-five sorting of accepted columns (full W33 required; W32 replay is not the previous magnitude-first witness). Small pure-batch whole construction and bounded W34/W38 final-prefix queries compare against parent batch masks and known certified allowed patterns. No full W38 search is part of the CI. Committed native implementation has not been locally executed; hosted CI is the next execution gate.

## 5. Next gate

Do not treat the hybrid policy alone as a route to full W38. Need an independent verifier with bounded memory beyond 425 columns and stronger structural filtering (e.g. multiple required coordinates and exact sparse/typed pair keys), then progressive W38 construction under explicit budgets. Full W38 has >24 billion triple sums, so any full-sort approach requires a carefully bounded partitioned or external-memory route and actual runtime/storage measurements. The complete mask still only describes local prefix feasibility, not asymptotic extendibility. No main/GIO or canonical literature mutation. Independent scientific review and exact-head hosted CI required.
