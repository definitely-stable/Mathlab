# Frontier 2026 C3 — exact weighted range scheduling

**Status:** RESEARCH_INPUT / CONDITIONAL_MINIMAX_SCHEDULING /
AUDITED_W38_1088_RECEIPT. Strict child of #896 exact HEAD
`296050670b70fba135d3e6c0693c88ae0d6215ec`. Research 48240014606,
INDEX 48240014530 and specialist 48240014490 SUCCESS; all five
specialist jobs SUCCESS. Independent review absent. Parallel #895
exact HEAD 6a67099bcee30c28d026da485d6b0e11e9bfbd8f has three
successful workflows; no sibling merge or dependency.

## 1. Audited parent results

Downloaded all four original #896 archives, checked byte SHA256,
CRC and membership:
- candidate 16252929086, 1996 bytes,
  4f2f926b60e29e03241c39752839d9d9b0ee6c5bb95575376fb8912ba8f3aaaf;
- shard 0 16253777338, 2176 bytes,
  b471f671cfab43956f22ce6a07a1ba609485bf8a77e9baf338c0486d201ec915;
- shard 1 16254586044, 2178 bytes,
  4d6007916f57c8c195af542504e312108edd806198f0210097302a1cb6186768;
- aggregate 16254496491, 8441 bytes,
  70c66d6e1863f94c9d3b312b52b7e1fe6a34dcce0e4b6a73a7ab54d504958522.

Separate candidate and shard JSON members are byte-identical to
those in aggregate. Recomputed canonical assignment digests at
1062/1088, literal 1062 prefix equals original #894 archive,
verified row sums, interval cover and binomial totals. Qualification
FULL_SHARDED_EXACT, counts (1088,591328,214060736), total 214653152.
Search work 48598040, max single order/bucket 343998. Actual range
loads [0,312): 107158120; [312,625): 107495032. Exhaustive local
enumeration of all 624 two-range boundaries on the original raw
bucket rows independently confirms optimum max load 107495032 at
boundary 312. The old equal-bucket plan is ALREADY optimal on this
instance: no actual load reduction or measured speedup claimed.
Freeze 26 literal appended values, source/assignment/native hashes
and exact worker totals. Reconstruct source and fully reverify in
the new hosted prepare job; hashes alone are not equality proofs.

## 2. Minimax theorem and exact algorithm

For each bucket b let w_b be the sum of independently counted
order-1,2,3 subset cardinalities in that bucket. All weights are
nonnegative integers. For k nonempty contiguous worker ranges
covering [0,B), minimize L=max_worker sum_{b in range} w_b.
An elementary lower bound is max(max_b w_b, ceil(sum_b w_b/k)).
At a fixed integer cap L, greedily take the longest feasible
nonempty prefix then repeat. If a single weight exceeds L, no
partition is feasible. Otherwise this greedy algorithm uses the
minimum number of ranges: the first cut is at least as far right
as that of any feasible partition; replacing the first range by
the greedy prefix cannot increase the number of remaining ranges
because weights are nonnegative. Induction proves the claim.
A partition into at most k ranges is feasible for exactly k
ranges when k<=B, by splitting nonempty ranges without increasing
loads. This predicate is monotone in L. Binary search from the
elementary bound to sum_b w_b finds the exact optimum. The
implementation checks feasibility at optimum and infeasibility
at optimum-1 (unless optimum is zero), and deterministically
splits ranges if needed. O(B log(1+sum w)) operations for binary
search, plus O(Bk) worst-case simple reconstruction; no wall-time
or asymptotic verification-cost reduction claim. Equal-bucket
partition is an admissible comparison, so the optimal maximum
key count is never greater.

The objective is exact key enumeration count, not sort comparison
count or measured time. Replicated global pair-index and planning
costs remain. Whole buckets stay indivisible; arbitrary noncontiguous
assignment or heterogeneous workers are outside this theorem.

## 3. Resource policy

Reuse unchanged #896 native equality engine. Existing default
1088 Python envelope preserved; explicit max_n opt-in bounded
at 1152, with pair cap C(1152,2)=662976 and planning cap 720000.
h=4, B=625, max 500000 exact keys per bucket per order, max
200000000 sums per worker unchanged. Check every bucket and
optimal peak load before any worker; plan infeasible cannot
qualify. For 1152, total expected (1152,662976,254140800),
254804928 overall, ideal two-worker lower bound 127402464.
Peak bucket cannot be assumed from average. Aggregate independently
recomputes the census and optimal plan, validates every received
range and count through parent aggregate, and requires exact
observed maximum equal to planned optimum. Trusted exact-head
workers, not a Byzantine-proof protocol.

## 4. Falsification and hosted experiment

Five test methods: exhaustive independent cut enumeration for all
weight vectors of length 1..6 over {0,1,2}, all valid k; skewed
and zero weights/invalid inputs; native aggregate matching planned
ranges and missing-receipt rejection; actual 1088 optimum and
explicit opt-in envelope; tampered plan/anchor rejection. Re-run
unchanged #896 tests. No new native local execution claimed;
local independent exhaustive 1088 cut audit completed.

Hosted prepare fully reverifies 1088 with both original intervals,
then uses unchanged #882 strict extend (200M counted search work,
180 s timeout) toward 1152, with literal preservation of old
assignment. Candidate remains UNVERIFIED_CANDIDATE. A partial
or infeasible candidate cannot trigger qualification. Both matrix
workers recompute and check identical optimal plan, use native
whole-bucket exact equality, then final aggregate recomputes
plan and requires complete coverage. Exact PR head checkout.
Artifact includes candidate, both raw worker receipts and final
qualification. No new >1088 certificate claimed at creation.

Next: audit 1152 raw receipts if complete; assess exact marginal
oracle #895 and conditional delta/sharded composition separately.
At 1280, average triple bucket size exceeds 500000 for h=4;
a larger routing dimension or explicit new bounded bucket policy
is required, not just more workers. Total cubic work still open.
No main/parent/GIO/canonical literature mutation; no new ASET
exponent, global UNSAT, novelty or measured speedup claim.
Exact-head Research, INDEX, specialist and independent review required.
