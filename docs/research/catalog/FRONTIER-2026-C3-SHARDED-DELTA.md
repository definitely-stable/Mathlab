# Frontier 2026 C3 — conditional sharded delta verification

**Status:** RESEARCH_INPUT / CONDITIONAL_EXACT_DELTA_COMPOSITION /
AUDITED_W38_1280_RECEIPT. Strict child of #900 exact HEAD
`8723626e674aa945a97094baef94a974e028c7e4`. All five exact-head
workflows SUCCESS: adaptive 48303114726, Research 48303112915,
INDEX 48303112949, original shard regression 48303113054,
weighted regression 48303112920. All five adaptive jobs SUCCESS.
No independent review. Parallel #899 exact HEAD
eeb08e33b58e1170b4d5e5b6ef9e73820b4f4bbc all three CI SUCCESS;
no merge or dependency. The #887 delta native engine is imported
as a separate additive range adaptation, not a sibling merge.

## 1. Audited parent evidence

Downloaded four original #900 archives and locally verified byte
length, SHA256 and ZIP CRC:
- candidate 16284422123, 19208 bytes,
  0d2a28180ef3aec745a852bdde4b070007b0c7731b8321551329e8a442cf8e81;
- shard 0 16284337331, 7165 bytes,
  0ace9a66cfb0a209af29f3f6d755db53b09e499efdfa8cadb309198d49359ea5;
- shard 1 16283443158, 7182 bytes,
  dd10a08a7bc088d335c695aa15df4d9b71ed71c0b10fde2c3d7acd462de2665c;
- qualification 16283767849, 52757 bytes,
  a926cad619e3d2b0c91d536d10ca64063ef51da73f61265d5b8cf3e00e67e62a.

Standalone members are byte-identical to aggregate copies.
Original #898 1152 assignment literally equals the first 1152
of the 1280 assignment. Canonical hashes recomputed. Both raw
range receipts match identity, row sums and full fine census;
all 625 x 3 coarse counts match the sum of five fine buckets.
Exhaustive enumeration of the 3124 possible fine cuts confirms
minimum peak work 174800364. Fine ranges [0,1562),[1562,3125);
coverage (664,410155,174315217), (616,408405,174391343);
full (1280,818560,348706560), total 349526400. Coarse peak
559856, fine peak 113045. Both search stages COMPLETE, work
139044070 and 134259966. Frozen 128 values and exact receipt
identities; new prepare fully reverifies the 1280 anchor.

## 2. Conditional composition theorem

Fix a certified assignment on the first m original owners.
New geometry and coefficients agree literally on the prefix.
For every order k, partition k-subsets of [0,n) into O (all
IDs <m) and D (at least one ID >=m). In every additive
signature bucket b, partition accordingly into O_b,D_b.
Old-old equalities are excluded by the anchor. Every remaining
collision either lies within D_b or between D_b and O_b;
equal full vectors necessarily have the same signature.
Sort all full exact keys of D_b, reject duplicates, and
stream every full old key in O_b against the sorted D_b
if D_b is nonempty. If D_b is empty, skip O_b for this order.
Each unordered subset has a unique largest ID, so the #887
pair routing enumeration partitions exactly by largest ID.
All three orders are checked separately; checksum-four
implies distinct checksums for orders zero through three.
Disjoint complete bucket range coverage composes this
conditional exact property. The anchor must be independently
certified, not merely an asserted hash or a delta-only receipt.

For each order and bucket, independent old/full dynamic
programming counts produce old o and delta d=full-old.
Fresh keys sorted = sum d. Old scanned = sum o over cells
with d>0. Old skipped = sum o over cells with d=0.
Fresh totals C(n,k)-C(m,k); scanned+skipped totals C(m,k).
Exact count objective for scheduling is w_b=sum over orders
with d>0 of (o+d). Reuse #898 minimax algorithm and validate
each receipt against the independently recomputed 6-count
bucket ledger, all identities, ranges and limits. New
receipt binds old source/assignment hashes as well as full
geometry/assignment, h and native source hash.

Conditional aggregate is sound for trusted pinned workers
and a real VERIFIED anchor. A forged anchor object or forged
worker counts is not a Byzantine proof; callers must preserve
execution provenance. Hosted prepare runs old full verifier,
transports its two raw receipts, and final aggregate rechecks
them against frozen source and full independent census.
The overlap job qualifies the first 1152 by heredity of
the reverified 1280 anchor, then executes real 1152->1280
delta and compares with the full coverage. This is a genuine
differential control, not a second independent routing engine.

## 3. Resource policy and experiment

New additive adapter, no changes to #900 default policy.
Fixed h5, 3125 buckets, three equal-cap workers. Existing
200000000 scanned-plus-fresh keys per worker and 500000
sorted delta keys per order/bucket limits unchanged.
Explicit new pair cap C(1344,2)=902496; plan cap
3125*1344=4200000, applied to each native B*n bound as
in #887 (old planning also performed). Independent
two-census bound 2*3125*(m+n), at 1280->1344 =16400000
updates across the two passes, not a hidden old budget raise.
Full 1344 (1344,902496,403716544), total 404620384.
Delta (64,83936,55009984), total 55093984 sorted keys,
86.38% fewer sorted keys than full verification.
Old keys in active buckets still scanned by binary search;
work can be close to full count and time can be worse
than full sorting. Count cap does not bound comparisons,
diagnostic witness replays, total memory or wall time.
Three workers selected conservatively: full count exceeds
two 200M caps; exact active census decides actual work.
Per-bucket key payload is 32*max delta bucket, not total
RSS. Replicated pair routing and old/full count planning
remain. No timing/speedup claim.

Prepare fully reverifies frozen 1280, strict #882 extension
to 1344, search cap 200M and timeout 180s. Partial diagnostic
candidate cannot qualify. Three native workers each recompute
same exact plan and verify assigned whole ranges. Aggregate
requires successful overlap and all three receipts; exports
candidate, old full raw receipts (inside candidate), overlap
and three delta receipts plus final qualification. Exact PR
head checkout. No >1280 certificate at creation.

Four new test methods: literal old/new census, genuine
small full-vs-delta across h0/h1/h5 and m=n; old/new and
new/new collision witnesses, deliberately invisible old-only
collision and invalid-anchor rejection; cap and altered receipt
tests; frozen anchor and exact arithmetic. Local work was
actual four-ZIP audit, exact cut and arithmetic, not execution
of new native code. Hosted specialist required.

Next if qualified: audit raw delta evidence including actual
peak buffer, old scan and skipped counts; design structural
exact new/old intersection via #899 marginal oracle versus
full-key stream, not assume a speedup. Avoid repeated growth
of finite prefixes as a substitute for asymptotic ASET work.
No main/parent/GIO/canonical literature changes, new ASET
exponent, global UNSAT or novelty claim. Exact-head Research,
INDEX, specialist and independent scientific review required.
