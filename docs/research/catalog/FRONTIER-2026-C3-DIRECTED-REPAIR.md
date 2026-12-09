# Frontier 2026 C3 — conflict-directed domain propagation

**Status:** RESEARCH_INPUT / CONDITIONAL_EXACT_DIRECTED_REPAIR /
AUDITED_W38_1056_RECEIPT. Strict child of #892 exact HEAD
`b5152a28404d1a3f00751c2d1173351b9f92f0a4`. Research 48208838036,
INDEX 48208838047 and specialist 48208838114 SUCCESS; both specialist
jobs SUCCESS. No independent review yet. Parallel #891 exact HEAD
3d35c12d3612f6cf49280bd4ad6154f3b5d47344 has all three CI SUCCESS;
its marginal geometry join is relevant future work, not an imported
dependency. No merges.

## 1. Audited hosted evidence

Downloaded three original #892 ZIPs; verified byte SHA256 and CRC.
Artifact 16239961403 (1024 bytes), SHA256
0fb5429f7570778dd0b65b36d41ad3ac74755a9a1d9fb983351a12a38e7252d9:
Double-D6 VERIFIED_REPAIR, radius 2, changed IDs 0 and 5, 33 spectrum
calls, one change set, coverage (11,55,165); restricted nonminimal
VERIFIED_REPAIR, radius 2, changed IDs 0 and 3, five calls, two change
sets, coverage (7,21,35).
Artifact 16240550864 (1804 bytes), SHA256
f54a73d59235a2818aace39449b7bca93f32fed783e6ffb54965aa4fc135cebd:
1040 COMPLETE, work 11705720. Artifact 16238928473 (3606 bytes),
SHA256 b3bf64515bef3caf5edcf20676b414e5008576d205951ad3ac9126c793687147:
both 1040 and 1056 COMPLETE, second work 26211301. Checked all three
canonical assignment digests at 1032,1040,1056 and literal prefix
preservation. Freeze 24 suffix indices and both checkpoint source
and assignment digests. Source geometry reconstruction and full
reverification are new hosted gates, not inferred from digest alone.

## 2. Directed repair theorem

Fix certified old assignment I, distinct new support and fixed new
value p, mutable original owners M and allowed changed values V_i
(excluding I_i). A search node C is a partial map of original owner
IDs to their final changed values. Every owner in C and the new
column is immutable along that branch; backtracking explores
alternative values. Other old owners currently retain original values.

To separate a node, remove C from I (hereditary certified subset);
append the fixed new owner, then changed owners of C in increasing
original ID order. Compute the complete exact #884 spectrum for
each insertion. If all insertions are allowed, the whole assignment
is valid. At the first forbidden insertion, translate its exact
disjoint 2v2 or 3v3 witness to original IDs, and check literal GF5
equality using current changed values. This witness contains the
inserted owner, which is already fixed. All earlier insertions
are certified; no use of the spectrum on a noncertified prefix.

Let E be the untouched mutable old owners occurring in this witness
with nonempty changed-value domains. Any valid completion extending
C must change some owner in E: otherwise all terms in the equality
remain identical, so the equality persists. Thus |E|<=5, even for
a collision wholly between old owners induced by a previous change.
If E is empty, the branch has no valid completion. Otherwise recurse
over every v in E and every allowed changed value in V_v, adding one
fixed decision. The recursion never revises a fixed decision; this
is sound because a completion agreeing with that decision cannot
require revising it. Other branches represent other values.

For completeness, take any valid assignment of radius <=r agreeing
with C. At every forbidden node a not-yet-fixed actual changed
owner lies in E and its actual value lies in V_v. The corresponding
branch preserves agreement. Induction reaches an allowed node at
depth <=r. Duplicate partial maps within a depth limit may be
discarded, because the current assignment and remaining radius
are determined by the map. Conversely an allowed node is a valid
assignment by exact sequential extension and preserves all domains.

Iterative deepening in radius 0..r proves exact minimum on a positive
result only after smaller radii are exhaustively rejected. Completed
negative search is scoped NO_REPAIR; UNKNOWN never asserts absence
or a minimum, but retains lower bound from completed smaller radii.
The qualified wrapper separately full-verifies old and positive
final assignment with #880. No old certificate is overwritten.

## 3. Resource accounting

Let a=max_i |V_i|<=50. Each forbidden node branches at most 5a,
so a single depth limit d visits at most sum_{k=0}^d (5a)^k
nodes, each at depth k making <=k+1 spectrum calls. Iterative
deepening through radius r visits at most
sum_{d=0}^r sum_{k=0}^d (5a)^k nodes. This is a fixed-parameter
node/call bound in (r,a), independent of n, unlike enumerating
all supersets of minimal transversals. It is not a wall-time
bound or evidence of better practical performance; spectrum
index construction and per-call costs depend on n, and repeated
calls can be expensive. In the fixed alphabet model, composing
with a polynomial-time exact spectrum implementation yields a
conditional FPT search bound (no claim of practical tractability).
Implementation radius<=3, total call/node caps, per-call native
budget/timeout, explicit UNKNOWN. One witness at each insertion
suffices; no approximate forbidden-value inference.

## 4. Falsification and finite examples

Reuse #892 Double-D6 and restricted nonminimal instance. The
latter's forced change of ID0 to 1 induces an old-only collision
a0'+a3=a4+a5; the new owner is absent. Local dense enumeration
confirmed the only disjoint pair witness of that state is this
equality. With mutable (0,3) and singleton changed domains, the
directed branch must add ID3; no all-owner superset enumeration.

New synthetic Triple-D6: three disjoint private blocks of eight
coordinates, each reproduces one D6 on five old owners and the
same new support (0,1,2,3). Local independent dense GF5 enumeration
on 15 old all-ones columns had no collisions; adding the 16th
all-ones column yielded exactly three triple equalities:
(0,1,15)=(2,3,4), (5,6,15)=(7,8,9), (10,11,15)=(12,13,14).
The three old witness sets are disjoint, so radius>=3 even with
unrestricted old domains. Changing IDs 0,5,10 to palette index 1
gives a locally dense-verified assignment with no collision at
orders 1,2,3, hence exact radius 3. Synthetic weight-four example,
not actual GQ. Hosted test uses those three mutable IDs and
singleton domains and full independent verification.

Four directed tests: dense differential comparisons to #892 joint
repair, induced old-only witness, triple exact radius and domain/
cap/timeout/invalid-prefix controls. Local work was artifact audit,
exact binomial arithmetic and independent literal dense controls;
new native code was not run locally. Independent hosted CI required.

## 5. Separate W38 verification envelope

Freeze original #892 1056 receipt. Exact nonempty sum count
S(n)=n+C(n,2)+C(n,3)=(n^3+5n)/6. At n=1056 S=196264816;
S(1062)=199629273, S(1063)=200193727. Therefore 1062 is the largest
prefix within the existing 200000000 total sum gate, not a
mathematical obstruction. Verify 1056 input in full, use unchanged
#882 strict extend toward 1062, full verify any advanced prefix.
Pair and plan gates explicitly sized to 1062; bucket cap and total
sum cap unchanged. Timeout preserves 1056, UNKNOWN/BLOCKED may
retain verified progress; no skip or mutation. Two tests cover
frozen receipt, exact envelope, timeout and fail-closed checks.
Hosted artifact binds actual output, not a claim of 1062 at creation.

Next: if verified 1062, design range-sharded independent exact
verifier with disjoint complete signature bucket coverage, per-shard
caps, common geometry/assignment identity and aggregate verification.
No silent sum-cap raise. Compare #891 structural oracle improvements
and actual directed search cost; do not treat them as proven end-to-end
speedups. No new ASET exponent, global UNSAT, novelty claim, main/
GIO/parent or canonical literature mutation. Exact-head Research,
INDEX, specialist and independent scientific review required.
