# Frontier 2026 C3 — range-sharded exact verification

**Status:** RESEARCH_INPUT / CONDITIONAL_SHARD_COMPOSITION_THEOREM /
AUDITED_W38_1062_RECEIPT. Strict child of #894 exact HEAD
`506127381041c63f81f13224472cd207e23c97fe`. Research 48234423741,
INDEX 48234423701, specialist 48234423695 SUCCESS, both specialist
jobs SUCCESS. No independent review yet. Parallel #893 exact HEAD
699287d77347c3e6f97882c00972905fb4150efb has three successful
exact-head workflows; no sibling merge or dependency.

## 1. Audited parent evidence

Downloaded original #894 artifacts. ZIP 16251842247 (794 bytes),
SHA256 e1dc47734d9441c94c7914bbfcd1f6eb927a088fcb45bcbed4332c21f9664c11,
CRC clean, contains directed.json: Double-D6 radius 2, 6 nodes,
8 calls; nonminimal restricted radius 2, 6 nodes, 10 calls;
Triple-D6 radius 3, 10 nodes, 13 calls, coverage (16,120,560).
All VERIFIED_REPAIR. These are restricted-domain demo counts,
not a measured speedup versus unrestricted #892.

ZIP 16251991106 (1851 bytes),
SHA256 1c15d56aa80efea4661b18cccee69f263f26e92e12eb1ecc6ac0204bd1a5b9db,
CRC clean, sole advance1062.json. COMPLETE, original 1056 indices
preserved (literal comparison to #892 original advance1056.json),
six appended indices 24,30,33,48,1,31. Recomputed canonical
assignment SHA256 for both prefixes and exact binomial counts.
Work 9818303; final counts (1062,563391,199064820), sum
199629273. Freeze suffix, original artifact identity and source
digest in frontier-2026-c3-w38-1062-receipt.json. Full source
reconstruction and old #880 verification repeated in hosted prepare.

## 2. Composition theorem

Fix n distinct original column supports, all coefficients in the
checksum-four GF5 palette, and a single full assignment. For
k in {1,2,3}, map each k-subset of original IDs to its exact
GF5 sum v and then to a deterministic additive linear signature
sigma(v) in GF5^h, encoded as an integer in [0,5^h).
The signature is a routing key only, not a test of equality.

If two distinct k-subsets have equal full sums, they have identical
signatures. Partition the complete signature integer range into
pairwise disjoint nonempty half-open intervals. For each k and
each bucket, enumerate ALL subsets routed to that bucket, sort
the full radix-five keys, and reject any duplicate. If all buckets
are checked in full, any equal sums would have been detected
within exactly one worker. Conversely a literal collision is a
real counterexample. Since checksum of a k-subset is 4k mod 5,
orders 0,1,2,3 have distinct checksums. Thus separate per-order
uniqueness proves full uniqueness through order three.

The pair index contains each i<j exactly once, routed by pair
signature. For triple i<j<l in bucket b, lookup pair signature
b-sigma(l), restricting packed pair IDs to j<l; this enumerates
each triple exactly once. Use existing #880 exact two-word
radix-five keys, not probabilistic fingerprints. Each shard
checks all three orders for its entire range. Never split one
bucket across workers without an additional cross-worker exact
comparison. SHARD_VERIFIED alone confers no full certificate.

## 3. Resource policy and identity

New C++ file is a range adaptation of #880, not an independently
developed equality engine. Existing monolithic code and 200M
global cap are untouched. For the new distributed protocol,
h=4, B=625; fixed intervals [0,312),[312,625). Per worker:
200000000 subset sums, 500000 full keys in one bucket, pair cap
C(1088,2)=591328, plan cap 625*1088=680000. Pair routing and
full count planning are replicated, not split. Actual work
could increase; no runtime, memory-total or parallel-speedup
claim. Explicit global target ceiling 1088 and expected total
214653152; this is a NEW distributed aggregate envelope,
not an assertion that the old 200M global cap covers it.

All receipts bind canonical geometry/assignment SHA256,
dimensions, routing parameters, schema and native-source hash;
hosted checkout explicitly uses the pull request head. Each
receipt includes half-open interval, exact per-bucket counts,
status and resource limits. Aggregate rejects missing, duplicate,
overlapping, out-of-range or foreign receipts and any incomplete,
collision or UNKNOWN status. It independently recomputes every
bucket count using the #880 Python dynamic programming census
and requires exact agreement, not only total counts. It checks
all caps, each coverage tuple and global binomial totals. Only
aggregate emits VERIFIED. This is a trusted-worker hosted
protocol, not Byzantine proof: hashes and the independent census
cannot prove workers actually compared every full key if workers
are malicious. Artifact identity does not replace execution.

## 4. Falsification and hosted experiment

Five tests: exact differential against unchanged monolithic
verifier and dense literal oracle on small known good assignments;
rectangle and Double-D6 collision controls; all four resource
refusals; missing/duplicate/foreign/overlapping ranges, altered
counts including a permutation preserving total, incorrect
status and identity; local-vs-global cap control on a small
example; frozen W38-1062 source/assignment and candidate scope,
including search timeout. No local native execution claimed.
Hosted workflow controls and candidate preparation run separately,
then two independent matrix jobs, then aggregate only if all
succeeded. Prepare independently fully verifies frozen 1062
under original 200M cap, uses unchanged strict #882 extend
with bounded work and timeout to 1088, emits
UNVERIFIED_CANDIDATE. A partial candidate fails the qualification
gate (diagnostic artifact retained). Workers reconstruct and
bind same candidate from frozen original IDs, require
SHARD_VERIFIED. Aggregate requires exact complete coverage
(1088,591328,214060736), total 214653152, max shard sums <=200M.
Exports candidate, both raw receipts and full qualification
as one audit artifact. No W38>1062 certificate claimed at creation.

Next: audit actual per-shard distribution, identity and full
qualification artifact before extending further; consider
weighted bucket scheduling and bounded multi-wave execution.
The remaining bottleneck is cubic total key enumeration, not
removed by parallel execution. #893 structural marginal oracle
may improve search but is not yet a substitute for full
independent verification. No main/parent/GIO/canonical literature
mutation, no ASET exponent, global UNSAT, novelty or speedup
claim. Exact-head Research, INDEX, specialist and independent
scientific review required.
