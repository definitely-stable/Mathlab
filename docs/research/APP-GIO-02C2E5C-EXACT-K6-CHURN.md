# APP-GIO-02C.2e.5c — exact identity-aware K6 churn

Status: RESEARCH_EXACT_RANK2_K6 / NO_DEFAULT_PROMOTION / NO_RUST_GO.
Strict child of #962 6fef7a8c39fc6c10d486d3df8eead14f3359483b.
Parent exact-head workflows 49571791487, 49571790711, 49571790541
all SUCCESS. Original ZIP 16894813831 reverified: 265419 bytes,
CRC PASS, SHA256 c268e6fa113ee46058d7f72a5411c05bc1978a89042170f3e3cde126fb5bf93a,
member SHA256 9738182767273f24c269dfdc907f647b991d37240377c4effd607251660cff57.
No predecessor changes, no merge.

## Contract and scope

Exactly rank-two connected loopless six-occurrence motifs with no
degree-one vertices. Supports may repeat; owner IDs are distinct
nonnegative integers. Bounded final assignments, default max_edits=64,
same normalization as FactorizedCountDelta. Return exact CountRow(6)
before/after/created/removed/preserved of unordered original ID sets.
No per-pattern identity churn, signed GF5 predicate, Rust, concurrency
or crash safety. All arithmetic exact Python integers.
Four experimental rooted controls: gated first/smallest and shared
mask first/smallest. All use identical common kernel and owner index.
Generic K6 remains independent unchanged control; no fallback.

## Staged phase proof

Let A0,A1 be the old/new sets of valid six-ID motifs and U the
unchanged owners. Let B be the motifs on U (same in both views).
Then O=|A0|-|B|, N=|A1|-|B|, J=|(A0 intersection A1) minus B|.
Thus J<=min(O,N), removed=O-J, created=N-J,
preserved=|A0|-removed, after=preserved+created.

Group all effective departures and arrivals by support. Virtual
phase one decrements capacities by departures; phase two increments
by arrivals. Each single-support derivative is exact by #957/#962;
telescoping sums yield O and N. No persistent phase commits.
Same support may be touched in both phases even when net capacity
unchanged. Rooted phases use #962 grouped_delta with own 26-vector
scratch, summed to the total; gated controls evaluate same #957
plans independently. Raw base/born posting union disjoint, includes
every live support, stale and unborn entries have zero capacity.
Nonroot raw degrees upper-bound live degrees. Old phase sees base
only; new sees base+born. Compute unchanged capacities as original
persistent count minus departures, NOT final stage.

## Common count and locality

An affected motif in both states consists only of retained IDs,
with at least one effective move. Off-diagonal capacities M[g,h]
are counts of moved IDs; diagonal capacities U[g] count unchanged
IDs. For class j=1..6 with j moved and 6-j unchanged owners, require
j<=total moves and 6-j<=total unchanged. If O=0 or N=0, J=0:
skip all common work. Otherwise count each eligible stratum exactly.

Canonical order all moves first then diagonals, nondecreasing
within each category. Enumerate first five cells with replacement
and enforce capacities. Exact #947 completion_cells on both
projections yields possible last cell; require correct category,
canonical order and remaining positive capacity. Product of
C(cell capacity, usage) counts original unordered ID sets.
Each valid selection has unique canonical prefix and last cell;
no duplicates, no division by factorial, all six strata separate.

For a connected motif with six occurrences, support-intersection
graph has at most six distinct nodes. Every support lies at
distance <=5 from any moved support. Choose the first moved cell's
old support as root. BFS on old vertex adjacency from both ends
through layers 0..4 covers every candidate at support distance
<=5. Use entire old adjacency for reachability (even departed
owners); retain only positive unchanged support types for diagonal
prefix candidates. Overinclusive balls are safe because exact
two-view completion checks validity. j=5,6 require no diagonal
prefix, hence no ball. Cache only the most recent root ball per
stratum. Large connected components can still create expensive
balls. No global 16-cell bound; explicit refusal instead.

## Budgets and diagnostics

13 named caps as K5. Plans=7808 (128*61), orientations=15616
(128*122), only these two defaults change for K6; all other
defaults identical to K5Budget. For larger configurable max_edits,
callers may hit caps sooner. Same tick across both phases and
common search. Every priced event checked before increment.
Two degree bounds priced as lookups; grouped events follow #962.
Ball raw incidence probes and admitted unique support types
charged cumulatively; prefix attempts, paired completion calls,
returned candidates, positive products and actual binomial calls
charged. No explicit clock, byte or bit-cost bound, no hidden
fallback or automatic retry. No-op succeeds with all caps zero.

On budget refusal return UNKNOWN with no rows, no persistent
mutation. Only completed O/N phases reported; incomplete common
vector is None, not zero. On COMPLETE expose exact O,N and six
J_j entries (including zero in ineligible strata). phase_edges
counts attempted phases. Commit only after all gates: extinct
supports first, then positive final capacities and owner index,
then total. Allocation failure during commit not covered. The
staged architecture deliberately keeps K5 untouched; only its
budget class and read-only overlay primitives reused.

## Qualification

4096 small transitions with three fixed owners; 400 seeded
mixed batches, four specialized controls and Generic literal
differential. All six positive strata, disjoint bridge, same
capacity replacement, one-sided and two-sided zero, arbitrary
large IDs, all 13 live caps at zero and complete-1, exact retry,
raw owner/group/adjacency/total unchanged, no-op, invalid rank,
2048 unrelated supports, 10000 actual same-support IDs exceeding
u64, radius-five boundary and positive 25-cell exact retry.
Eleven traces: same-capacity, bridge, cycle swap, mixed triangle,
16/25/36 positive cells, negative star, isolated background,
large multiplicity and mixed strata. Independent weighted
full cell census with literal degree/connectivity and safe
leaf peeling in both views; no production completion/rooted
or margin code. Verify all COUNT rows and O/N/J_j diagnostics.
Record COMPLETE/UNKNOWN/NOT_ATTEMPTED; stop after refusal, do
not time incomplete traces. 36-cell case may refuse default
caps; all other specialized traces must complete. Three rotated
timing repetitions, separate traced Python peaks, no RSS.
Same-contract Generic comparison, not equivalent resource units.
No real streams, external comparator or scientific novelty claim.
Exact-head CI and independent original ZIP audit required.

Next 02C.2e.5d: bounded J6 row-polynomial margin DP, preserve
J1..J5 and baseline; test sparse, repeated, mixed and positive
36-cell controls, no increased caps. Do not equate exact
structural motifs with signed GF5 collisions. Independent
scientific acceptance, external qualification, Rust and merge
remain gated.

## Qualification transport repair (2026-12-17)

Original candidate d83960f2ea52b9ec24f1f1321e090391460691a3:
Research 49711629657 SUCCESS, INDEX 49711629653 SUCCESS.
Specialist 49711629781/job 153133310083: pinned dependencies and all
155 APP-GIO tests PASS (184.368 s, no skips). Benchmark started
03:41:49Z and was canceled 04:08:46Z on 2026-12-16, consistent with
the 30-minute job limit. No original benchmark ZIP was published;
this is not evidence of mathematical failure or a runtime speedup.

Repair the qualification before opening the J6 optimization slice.
Keep the candidate churn kernel, test workload, reference census,
five methods, budgets, refusal rules, three timing repetitions and
separate traced-memory execution unchanged. Add optional case
selection and exact-head field to the existing benchmark; no
substitution of the expensive 36-cell case. Run 11 cases in
independent matrix jobs (up to four concurrently, each wall-clock
limit 90 minutes); all methods in a case remain on a single runner,
with original dependency pins. Do not compare absolute timing across
different case runners as if on identical hardware. Emit progress
on stderr outside measured intervals. Full regression is a separate
job; the final aggregate depends on all cases and full regression.
Keep the previous aggregate check name churn-k6-oracle-and-replay.
The wall-clock job limit is not a named transaction work-cap change.

The aggregation must fail closed on missing/duplicate cases, stale
HEAD, changed traces, missing methods or timing runs, mismatched
rows/diagnostics/event receipts, or invalid timing summary/final
counts. Each of the 11 canonical independent receipt hashes is
derived from the original independent preflight archive:
Mathlab-K6-02C2e5c-independent-preflight.zip, SHA256
5797399bc22a07660f89ad7f464b5ab4ba86f7adfa68fb51d8b06d5260565f8d,
CRC PASS. This freezes 171 reference transactions, O/N/J vectors
and 684 complete specialized 13-counter ledgers. All were predicted
COMPLETE under unchanged budgets; any actual specialized refusal
now blocks qualification instead of being silently dropped.
Generic UNKNOWN/NOT_ATTEMPTED remain explicit with no timings for
incomplete traces. Per-case ZIPs remain available for diagnosis.
Publish final app-gio02c2e5c-churn.json only after complete validation,
including per-case runner Python/platform and shard SHA256 metadata.
The aggregate is still subject to independent container audit of
its original hosted ZIP. New negative tests exercise corruption,
missing/duplicate/stale-head evidence. No claimed timing advantage,
RSS, scientific acceptance, or progression to 02C.2e.5d until all
exact-head workflows and original artifact audit pass.
