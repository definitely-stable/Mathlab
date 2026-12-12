# APP-GIO-02C.1b — equivalent fused dispatch and lazy root discovery

Status: RESEARCH_COMPARATOR / EXACT_COUNT / NO_DEFAULT_PROMOTION /
NO_RUST_GO. Strict child of #930 at b7d8e72dc6a8118710e5c83d3645a964c87c3a1e.
All five parent exact-head workflows SUCCESS: compact 48971871263,
INDEX 48971871190, Occupancy 48971871160, Neighborhood 48971871144,
Research 48971871157 (5/5 jobs). Parent chain stays draft.

## Motivation and scope

02C.1a established compact postings without changing exact results,
but its DirectOnly ablation removed both the insufficient-total-capacity
certificate and the sparse selector. The mixed K=6 regression therefore
cannot be attributed uniquely to either. Keep compact storage fixed.
Qualify an equivalent full selector and a factorial zero/sparse ablation
using the same new implementation, then a separate lazy-BFS variant.
No threshold fitting, external library dependency, global scan or
speculative alternate execution.

## Exact policy and monotonic early exit

Input is an inherited canonical block of cells (g,h,n,u), with 0<=u<=n,
at most one positive anchor n>u, all others n=u. Zero-capacity cells
are irrelevant. The full policy is exactly 02C.1 in this order:

1. ZERO: no active anchor, or total positive capacity < min(K).
2. ISOLATED: anchor has no intersecting other live cell in at least
   one required projection. Count C(n,k)-C(u,k).
3. SPARSE: all positive capacities one, nonempty intersection of
   all old supports, V<=32 and S>=4V, where V=sum_{k in K} C(p-1,k-1)
   and S=sum_{j=1..min(p,max(K))} C(p-1,j-1).
4. OCCUPANCY otherwise.

Find the root by a charged scan. Start from its known capacity and
support. Traverse other cells, maintaining cumulative capacity,
positive cell count, existence of a root neighbor independently
in each required projection, and intersection of the old supports
if unit capacities still possible. The intersection can only shrink;
a nonunit cell permanently invalidates sparse eligibility. The
neighbor flags and capacity can only increase. Once both required
neighbor flags hold, sparse eligibility is irrevocably false, and
capacity >= min(K), all previous gates are permanently false. Thus
OCCUPANCY may be returned before inspecting the rest. The selected
kernel still examines the original input, filtering zero capacities
with its own meter. No filtered copy, no use of unexamined cells to
make a positive claim. If no early return, exact full summaries
give the same policy. In the no-zero ablation the capacity condition
is deliberately absent; in no-sparse the eligibility is false from
the start. Root-only formula skips zero binomial calls at k>n.
No-zero retains V=0 sparse decisions when S>=4V; do not silently
change the threshold. In every case the selected exact kernel or
direct certificate gives the same count rows.

The root is not necessarily the first input cell. In particular
common blocks can start with diagonal cells. Root search and the
second traversal are both charged, so this is not a guaranteed
one-pass algorithm. For q input cells and kmax=max(K), at most
2q+kmax dispatch ticks (includes up to kmax estimator coefficients).
Extra scratch O(r+kmax) apart from original input and selected
kernel (rank-bounded root sets and intersection). The fused selector
does not allocate a live-cell copy. General kernels may count more
cells because they receive zero-capacity entries, and direct paths
may count fewer coefficient calls. All actual calls are charged.
For completed full-policy transactions the strategy counters and
vectors/branches/occupancies/incidences/convolutions must match
the original; cells, coefficients, dispatch need not match.
Different caps can refuse in different orders. No claim of identical
partial work or equal COMPLETE/UNKNOWN for every budget.

## Factorial experiment

With compact storage and the fused implementation held fixed:

- fused: both gates enabled;
- no_sparse: zero enabled, sparse disabled;
- no_zero: zero disabled (no-anchor zero remains), sparse enabled;
- neither: both gates disabled (isolation and no-anchor zero remain).

This identifies the separate gate effects and their interaction;
do not infer causal effect solely from the old DirectOnly variant.
Sparse and occupancy always retain their full predicates, even
when a gate is disabled. Compare complete outputs only. A change
in strategy can consume different budgets; no fallback or reset.

## Lazy root-layer discovery

02B.4/02C.1a discovers the radius ball before one-view dispatch.
The default BFS allocates seen, deque and scanned sets even for a
singleton. Extract a private discovery hook, keeping the shared
admit callback and posting/probe counters. New variant first admits
the seed, then scans each distinct coordinate of the seed exactly
once using the same view-aware neighbor iterator, including filtered
extinct base postings and born final overlay. If no distinct live
neighbor exists, the radius ball is exactly the seed for every R.
Return tuple (seed,) (one support), allocate no BFS set or deque.
Otherwise initialize seen={seed}, queue, admit new neighbors as
they are first encountered, then expand the remaining FIFO layers
with scanned=set(seed). This is the ordinary BFS prefix followed by
its suffix, so no rescan, missed vertices, additional posting work
or change to depth cutoff. Induction on discovery order proves same
ball and admission/probe/posting ledger. Seed admission precedes
every scan; each new type admitted before storage/expansion.
At R=0 return seed; current sizes imply R>=1. Both cache keys
unchanged. A singleton type ball never certifies singleton joint
transition cell: retain common block construction and two-view
selector unchanged. Same full result including work ledger as fused
for completed transactions. On refusal all persistent state unchanged.
No changes to compact posting representation or commit code.

## Evidence protocol

Original #930 ZIP 16616300236, 230172 bytes, SHA256
4ae0e29c3d9c3b80f040f8fd0533ef016691bc4f3229e6107265826c88ec7541,
CRC PASS, member SHA256
4c1722d543f25a26d180df87121a9286cb2b1cc56d711b57cc8b8ca358ed993d.
Recompute all eleven complete original compact_adaptive ledger
hashes (canonical JSON setup/update) and freeze all eleven count
digests. Add held-out K={6} capacity boundary trace, with independent
global census and unit/nonunit overlapping blocks. Same compact
storage for all six new/old variants. Eight-way replay: old
CompactAdaptive, fused, no_sparse, no_zero, neither, lazy, fixed
Occupancy and relevant specialized alternative. Three rotated/
reversed timing rounds, warmup, separate whole-trace tracemalloc
run. Exact rows, setup, p50/p95, raw timing/memory and work.
Record regressions and interaction, no timing threshold.
Use explicit reference on compatible domains. Verify equal full
fused/lazy ledger and equal shared discovery fields on all cases,
including 32/160 chain update ledgers.

Independent full-scan policy oracle (both projections), exhaustive
864 blocks and all 31 requested-size subsets for unit cliques
p=1..8, 600 seeded blocks with permutations, independent Cartesian
count oracle, 4096 small state transitions, 500 seeded updates,
extinct/born overlay and radius boundary, all applicable cap
refusals and exact retry. Old tests retained; old complete ledger
hashes are regression gates. No weakening budget/atomic refusal,
no new persistent index. In-memory single-writer semantics;
no RSS, wall-time, bit-complexity, crash or concurrency claim.
Synthetic single-runner data do not establish SOTA. Independent
scientific review and full exact-head CI required.

Next: keep only qualified candidates and STOP micro-optimization
unless a new measured blocker justifies it. 02C.2 external
qualification on a precisely equivalent projected submodel
(e.g. simple graph triangles and dynamic identity churn), real
traces, independent executable baselines, and exact provenance.
No default promotion or Rust gate on a single synthetic matrix.
