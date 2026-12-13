# APP-GIO-02C.2e.3 — compiled local rooted K5 derivatives

Status: RESEARCH_LOCAL_CAPACITY_DELTA / EXACT_RANK2_K5 /
NO_IDENTITY_CHURN / NO_DEFAULT_PROMOTION / NO_RUST_GO.
Strict child of #947 at 3a5f79b26da3b3ec038f5ab2b4b99374c8b6aaa0.
Parent exact-head workflows all SUCCESS: completion 49139536274,
INDEX 49139536099, Research 49139536097 (5/5 jobs).
Original ZIP 16686493989 verified in container: 4183 bytes, CRC PASS,
SHA256 f89e9fd98609e37dd96ec0727cbd54d5b5c94485c6619d96aec2b0cf1403fa05.
Frozen #944 canonical catalog SHA256
c64f3e1b67bbec4652b0867ce519a5d5a8454221f69bcc6dc86064f5eded86ed.
No predecessor changes, no merge.

## Contract

Exactly rank two, K=5, canonical unordered support (u,v), 0<=u<v.
A positive integer capacity represents the number of distinct owner IDs
with that support. assign(edge,capacity) sets a single capacity; zero
removes it. Return exact nine-entry before/after/signed delta vectors
in #944 catalog order. No actual IDs are stored. No created, removed,
preserved identity counts or multi-edit atomicity claimed; replacing
owners while retaining capacities cannot be detected. No rank-one,
K6, signed GF5, concurrency, crash safety or production guarantee.

## Compiler and local rooted derivative

The nine K5 patterns have 18 multiplicity-preserving vertex
automorphism support-edge orbits. Compile one plan per orbit, root
representative f=(r,s), multiplicity a, setwise stabilizer
t=|Aut(H)|/|orbit(f)|. Bind both root endpoints to changed support
e in both orientations. Every remaining vertex can be added adjacent
to an already bound vertex: otherwise connectivity of the original
pattern would be contradicted. Removing the entire root support may
disconnect the support graph (including when parallel occurrences
remain conceptually available); both endpoints are prebound, so both
components have anchors. Bridge flag refers to deletion of the whole
simple support type, not a single parallel occurrence.

At compilation choose an unbound vertex with most bound constraints,
then greatest sum of their required multiplicities, then smallest
abstract label. Record ALL edges to already bound vertices as weighted
constraints. Every nonroot support is recorded exactly once, at its
second endpoint's binding. No graph-specific compilation or search
over plan orders in this slice.

Execution: for each feasible root multiplicity difference
D_a=C(n',a)-C(n,a), enumerate rooted assignments via simple neighbor
sets. At a step scan the posting of one already bound required neighbor;
reject used labels and insufficient capacities for any constraint.
Multiply binomial weights of the newly closed edges. All valid
injective embeddings have a unique assignment path because the fixed
vertex order and one driving posting uniquely enumerate each candidate.
Only valid embeddings contribute; no ambient chord exclusion.
Each rooted embedding appears t times by the #944 stabilizer theorem,
so numerator is divisible by t. Add D_a*(numerator/t) to its type.
Do not divide by parallel-edge factorial or orientation a second time.
The root support weight is omitted from joins; this is correct even
when e is absent before insertion or disappears on deletion.

Two variants: first drives the first constraint in the compiled step;
smallest chooses the bound neighbor with smallest actual simple posting
size, ties by abstract label. They visit the same accepted prefix set
and same complete embeddings. At each accepted prefix the driving
posting size is no larger for smallest, hence total raw probes cannot
increase on COMPLETE. Failed constraint ordering changes, so no
analogous componentwise claim for lookups or binomial calls, and no
timing dominance theorem. Both use identical index, root plans,
capacity delta cache and commit. Compile once per process before
per-transaction measurement (first use can be included in setup).

## Budget and locality

Seven nonnegative caps: plans=18, orientations=36, probes=1e6,
lookups=2e6, coefficients=2e6, bindings=1e6, embeddings=1e6.
Every priced event checked before occurrence; root coefficient
differences cached by multiplicity during the assignment. Counters
count actual attempts, including rejected postings, and successful
bindings/embeddings. A zero-delta no-op performs no priced events.
All gates before any persistent change. UNKNOWN contains no vectors,
leaves raw index, capacities and totals unchanged. Exact retry with
sufficient budgets reproduces complete Result. Different strategies
can refuse on different events; no same partial ledger guarantee.
Named caps not time, byte, hash, integer bit-cost or crash bounds.
Commit is ordinary in-memory single-writer mutation; allocation failures
during commit not covered. Validation rejects malformed canonical edges
and capacities before reads/commit.

Persistent state O(active supports + incident vertices), no owners.
Scratch depth <=3 remaining vertices, constant-size 18 plans and
nine-vector; no materialized large neighbor intersections or global
vertex scans in assign. Work depends on root-connected neighborhoods,
not total unrelated graph size. For bridge-root patterns, a pair of
rooted component embeddings must remain injective across components;
do not simply multiply component totals ignoring shared labels.
No universal subquadratic/high-degree latency guarantee.

## Qualification

Compare all plans and constraints with catalog, every pattern and
each edge removal/reinsert, small triangle capacity cube, seeded
six-vertex edits against original bounded static and rooted reference,
literal original-ID subsets where small. Root bridge between doubled
edges, births/deaths, large integer labels, synthetic billion capacity
beyond u64, all seven caps at zero and complete-1 with exact retry,
zero-budget no-op and raw unchanged index. 2048 unrelated supports
must not change complete Result including work. Skewed anchor control
must reduce probes without altering exact output.

Eight deterministic capacity traces: weighted triangle, dense K5,
bridge, cycle/chords, skewed hub, 512 disconnected supports, billion
capacity, negative star. Static reference uses independent full
weighted_counts on the weighted degree>=2 core: iterative removal of
degree-one vertices is safe since every selected motif survives each
peeling step. Remaining core at most eight vertices on these traces.
Reference-only peeling not in timed local execution. Check every
before/after/delta vector and final full state; record complete work.
Two local methods, three alternated timing runs and separate traced
Python allocation run. Raw setup/update times and p50/p95/p99/max.
No timing comparison against bounded global oracle on larger graphs;
no external K5 comparator, real streams or RSS. Exact independent
artifact audit needed. No claim that these local joins outperform
generic identity-aware churn: the contracts differ.

Next 02C.2e.4: compose virtual deletion/insertion phases using the
local rooted derivative with a shared budget and read-only overlay;
implement exact common affected identity count using #947 completion
families, J<=min(O,N), population gates and a bounded local transition
search; independent literal ID oracle and atomic batch refusal. Keep
K6, GF5, external qualification, scientific review, merge and Rust
gated. Positive dense/high-degree join cost remains a measured question.
