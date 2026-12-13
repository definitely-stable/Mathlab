# APP-GIO-02C.2e.4 — exact identity-aware K5 churn

Status: RESEARCH_EXACT_RANK2_K5 / NO_DEFAULT_PROMOTION / NO_RUST_GO.
Strict child of #948 at 1b5f9dcd1e08d9324342d1db6c82dc6a6efb1e3a.
Parent workflows 49148038332, 49148038269, 49148038288 all SUCCESS,
Research 5/5. Parent original ZIP 16690586180 verified in container:
38464 bytes, SHA256 a972378f317ca3b863eeefa67e1e4671319935078bb88036bf7edd2b0e00dab7,
CRC PASS. No predecessor edits or merge.

## Contract
Exact rank two K={5}, arbitrary nonnegative original owner IDs, repeated
supports, bounded dict of final assignments (default 64). Identity moves
retain owner ID. CountRow before/after/created/removed/preserved as #911.
No per-pattern identity churn, signed GF5, rank-one, K6 or generic fallback.
No guarantee of crash/concurrent atomicity, allocation failure during commit,
or wall-time/memory bound. Python exact integers.

## Phases
Use #948 compiled 18 root plans and evaluator. For each distinct departure
support decrement all changed old occurrences at once; then increase each
arrival support by its final changed occurrence count. Root delta evaluated
against staged capacities, no intermediate persistent writes. Sum negative
deltas with reversed sign to O and positive deltas to N. All motifs lost
from old to unchanged state U counted once, at first changed type removed;
all gained from U to new counted once, at last changed type inserted.
Same root support may appear in both phases even when net capacity unchanged.
An unchanged population lookup is old persistent count minus departures,
never the final staged capacity.

Use positive base adjacency and a disjoint born adjacency overlay. Old
phase sees base only; new sees union. Candidate support entries that have
become extinct or are not yet born contribute zero by staged capacity
checks. For a live embedding all necessary edges occur in the union.
Raw stale probes charged. Both anchor variants use same accepted partial
embeddings and root stabilizers; smallest chooses by union posting size,
not instantaneous live degree. No global copy or scan in apply.

## Exact common count
J <= min(O,N), skip entire common census when either is zero. Retained
off-diagonal cells are genuine moves; diagonal capacities are unchanged
IDs. For j moved owners require j<=m and 5-j<=u. Partition by j=1..5.
Order moves first, then diagonals; nondecreasing within category. For
each prefix of four occurrences use #947 exact completion_cells to
generate last cell, with capacity and within-category order checks.
A final multiset contributes product C(capacity,usage). Unique prefix
and final cell ensure no repeated identity counts. Repeated cells allowed.
No global 16-cell cap from static reference.

Local diagonal prefix domain: in a valid old-view five-edge connected
motif every support is at support-intersection distance at most four
from any moved support (connected graph on <=5 support types).
Choose first moved cell's old support as root. BFS on old vertex adjacency
from its two endpoints through four scans (layers 0..3) includes every
support in that ball; an edge at distance <=4 has an endpoint reached
by layer <=3. Old graph includes moves and departures for reachability.
Retain only unchanged positive supports for diagonal candidates. Extra
candidates are safe; exact old/new final completion rejects invalid ones.
For j=4 or 5 no diagonal prefix is needed and no ball is constructed.
Cache just the most recent root ball per stratum; no unbounded cache
of balls. No false rejection from local restriction, no claim of small
balls on dense or high-degree graphs. Ball construction can enumerate
a large connected component, subject to explicit work caps.

All retained affected motifs have at least one move and no deleted or
inserted ID. O and N count affected sets after subtracting unchanged
motifs. Their intersection is exactly J. Thus removed=O-J,
created=N-J, preserved=before-removed, after=preserved+created.

## Budget and state
13 caps shared across entire batch: plans/orientations/probes/lookups/
coefficients/bindings/embeddings from rooted evaluation, plus ball_probes,
ball_types (cumulative admitted diagonal candidates), prefixes,
completions (paired family calls), candidates (returned family cells),
terms (positive binomial products). Root coefficient cache per phase
support. Defaults plans=2304, orientations=4608 cover at most 128
phase edges, not the single-assignment caps of #948; other caps
explicitly defined in K5Budget. No implicit cap increase of generic.
All named events checked before increment; UNKNOWN no rows, no mutation.
Ball scratch bounded by charged probes/types; other scratch bounded by
batch size and fixed-depth prefix/embedding recursion. Input validation,
bounded sorting and arithmetic bit-cost are not separately priced.
Shared coefficient budget includes common weights. No-op succeeds with
all caps zero. Commit dying supports first, then born supports and
owner assignments, total. Diagnostic snapshots deliberately global.
First-anchor research candidate and smallest-anchor control; no
automatic strategy selection.

## Qualification
4096 small old/new transitions with two fixed owners, 500 seeded
transactions against literal and generic K5, each move stratum, disjoint
bridge, same-capacity identity replacement, all 13 live caps at zero and
complete-1 and exact retry, invalid rank, zero budget no-op, 2048 unrelated
supports, 10000 actual same-support owners, negative star zero common
budget, positive 25 move cells and remote diagonal cycle swap.
Nine matched traces: same-capacity churn, bridge, cycle swap, mixed
triangle, positive 16 and 25 cells, negative star, isolated background,
large multiplicity. Independent global binomial cell-multiset oracle
with safe degree-one peeling in each projection. Every row and final
snapshot checked. Compare both anchor strategies and generic unchanged
budgets. Record UNKNOWN and NOT_ATTEMPTED; no timing incomplete traces.
Three timing repetitions, separate traced Python allocation measurement;
no RSS or external equivalent K5 comparator. Preserve all prior tests.
Exact-head CI and independent receipt audit required.

Next: evaluate measured common-search bottleneck, especially positive
25 cells and high-degree balls, then compile K6 and extend full contract
only after K5 gates. Real streams, external qualification, signed GF5,
scientific review, default/Rust/merge remain separate.
