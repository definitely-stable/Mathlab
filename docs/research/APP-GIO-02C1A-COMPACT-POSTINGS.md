# APP-GIO-02C.1a — compact postings and dispatch-cost ablations

Status: RESEARCH_COMPARATOR / EXACT_COUNT / NO_DEFAULT_PROMOTION /
NO_RUST_GO. Strict child of #927 at 2e147916cb76877b0d12fe828964d78c191174fb.
All three exact-head parent workflows SUCCESS (adaptive 48962509126,
INDEX 48962509039, Research 48962509014, 5/5 jobs). Parent chain stays
draft. Main and parent branch remain unchanged.

## Why this slice

02C.1's dispatch regressed on seven frozen occupancy cases and its
general index consumed 2.36x the traced peak bytes of 02B.1 on the
disjoint-background trace. These are one-runner observations, not
universal performance results. Separate storage from dispatch instead
of tuning the sparse threshold against its own test workload.
Study singletons explicitly before adopting a general bitmap, heavy/light
partition, bidegeneracy data structure or native external implementation.
Those alternatives need additional degree distributions and proof gates.

## Compact postings

Maintain exactly the same owner->type, type->multiplicity and counts.
Represent the coordinate posting set P_c of distinct active supports as:

- absent coordinate key iff P_c is empty;
- immutable canonical nonempty support tuple g iff P_c={g};
- mutable set of support tuples iff |P_c|>=2.

Types are canonical tuples by inherited normalization; sets and tuples
are disjoint representations. The singleton value is the support itself
(not an additional singleton container). Iteration decodes both formats
to the same logical posting members. A newly active type inserts into
each of its coordinate postings; absent->singleton, singleton->set
(two distinct members), set->set. An extinct type removes from each
posting; singleton->absent, set->set or set->singleton. These exhaust
all cases because each support's coordinates are distinct and each
active type is inserted once. Induction on committed type insertions/
removals proves the representation invariant. Dying types are removed
before new types are installed, permitting same-batch coordinate reuse.
No promotion or demotion occurs in the read-only final-view overlay;
all budget/refusal gates finish before index mutation. No second index,
whole-state scan, degree bound, identity or topology restriction.

The storage-only variant retains the exact 02C.1 kernel, including
the frozen sparse heuristic. Complete logical work must match the
parent exactly. Order of raw set iteration can differ, so a refused
transaction need not have the same partial ledger/reason under
competing caps, but must preserve state and honor every cap.

For C singleton coordinates and M multi-member coordinates, remove C
persistent one-member set containers. The dictionary and all logical
incidence memberships remain. A multi-member set can still have spare
capacity after deletions; a promotion allocates a set and demotion may
release it. This is a structural memory argument, not an RSS bound.
Transient singleton iteration tuples, hash lookups, Python allocator
behavior and all arithmetic bit complexity still matter.

## Direct-only dispatch ablation

One positive anchor cell (or none) per inherited canonical block.
Find it by a charged scan. If absent return zero. For a one-cell block
return C(n,k)-C(u,k) directly. Otherwise inspect the nonzero cells for
adjacency to the root in each required projection, and stop scanning
as soon as both required adjacency facts hold (one fact for one view).
At that point select exact 02B.5 occupancy on the original cell list.
If the scan completes with isolation in any required view, the direct
formula is exact by 02C.1. No need to compute unit-clique estimates or
copy/filter the entire block. A root-only selection always covers its
nonempty support at least twice for k>=2; omit comb(n,k) when k>n.
The zero and isolation certificates affect only the anchored block,
not unrelated motifs. Removing the sparse branch is an ablation,
not an assertion that occupancy is universally faster. Without sparse
dispatch there may be more occupancy work or earlier refusal on its
cap, especially on fixed-size dense unit-capacity cases.

Every inspected cell is charged as dispatch (at most 2q for q input
cells), every actual binomial call as coefficients and every selection
before execution as direct_blocks/occupancy_blocks. Occupancy's own
meter unchanged. Inherited vectors/sparse_blocks remain zero for this
strategy; all other 13 caps including per-ball cap remain applicable.
No fallback, hidden speculative calculation or shared budget reset.

## Early singleton one-view path

After the inherited radius discovery has certified an exactly singleton
ball, the old/new canonical block contains just its active root type.
Direct anchored formula with n=old/final multiplicity and u=n-departures
or n-arrivals is therefore exact. Skip sorting and allocating the cell
list and dispatch scan, charge one cell inspection and one dispatch
certificate, and use the same direct counter and coefficient meter.
This does NOT bypass discovery, scan a separate unmetered index or
assume the graph is disjoint. A pre-ball fast path is deferred to avoid
duplicating discovery work. A singleton ball in one time view does NOT
certify a singleton common cell: a type can split into multiple
transition cells. The common path always keeps its two-view cell test.
An explicit split/merge regression fixture preserves a 4-ID motif
even though the old ball is singleton.

## Reuse and safety

Four new classes:
- CompactAdaptiveCountDelta: storage only.
- DirectOnlyCountDelta: dispatch only, ordinary set postings.
- CompactDirectCountDelta: both, normal one-view assembly.
- CompactEarlyCountDelta: both plus early singleton one-view assembly.

Three private posting hooks and one one-view hook in the shared
02B.4 file on this child only. Defaults are the original operations;
parent output and all work counters must match frozen evidence.
No code removed from old algorithms; no predecessor tests changed.
Same exact COUNT rows, arbitrary topology, single writer, in-memory;
UNKNOWN no rows/no mutation. As before, no MemoryError/crash,
concurrency, wall-clock or RSS guarantee. No runtime enforcement of
all implementation costs; budgets explicitly price the named work.
Direct-only retains AdaptiveBudget for API compatibility.

## Qualification

Independent literal original-ID oracle; exhaustive 4096 small state
transitions, 500 seeded updates across all variants, 864 Cartesian
one-/two-view block patterns, promotion/demotion/removal/reuse,
old singleton split/merge, exact large disjoint counts beyond uint64,
and all applicable cap refusals at zero and complete-1 with exact
retry, including raw representation unchanged. Inherited caps and
tests remain enabled.

Original #927 artifact 16611353153: 188592 bytes, ZIP SHA256
95680d15865f9d6f0765beab83943bad75097492db0ced18afa04f8ba0616d6c,
CRC PASS, JSON SHA256
585623db98a1ed3575ceea15de555e59e75c15548e543f9284c3bde2b5a6385c.
Freeze ten count-row digests and ten full setup/update adaptive
ledger digests (canonical JSON). Replay all ten traces, plus new
posting-churn trace with independent full global census. Seven
methods per trace: adaptive, compact_adaptive, direct, compact_direct,
compact_early, fixed occupancy and relevant existing alternative.
Compare same output, same runner, warmup, three rotated/reversed
timing rounds and separate whole-trace tracemalloc run, setup,
p50/p95, exact raw ledger, final logical posting shape. Store raw
evidence. Compare storage-only vs adaptive and compact_direct vs
direct; dispatch-only vs adaptive and compact_direct vs
compact_adaptive; early vs compact_direct. Shared discovery counters
must remain equal; storage-only complete results exactly equal.
Both chain update ledgers must match across lengths. Report all
regressions; no universal speedup or timing gate. Synthetic,
single runner; not RSS or external same-output SOTA. No production
default or Rust approval.

Next: if useful, qualify one-view pre-ball certificate without
redundant probes and stable interned TypeId storage; compare
adversarial promotion/demotion (hysteresis may be useful for other
representations but is not assumed to be here). Then external
qualification 02C.2 on exact contract with appropriate projected
submodels of external motif engines and realistic traces. A sparse
kernel may remain useful on its specialized domain. Do not select
a default based on a single frozen matrix. Independent scientific
review and full exact-head CI remain gates.
