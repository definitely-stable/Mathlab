# C3-block-local-constraint-census — localized exact signed constraints

RESEARCH_INPUT. Strict child #915 c3ff5aa4a9ed68ccd518bb34adcfd7d60126a88c; exact-head Research 48777959843,
INDEX 48777960103, specialist 48777959845 SUCCESS. No sibling/main edits.

## Localization and canonical ownership

For a certified baseline I and mutable block R, any new old-only
relation touches R; all old-only equations disjoint from R have
unchanged coefficients and remain impossible. For each r in R run
the anchored no-singleton closure census #906 on old owners only,
exclude earlier block owners. Any relevant connected motif has a
unique smallest member of R, and is enumerated exactly once by that
root. Completeness follows from #906 first-included branch exclusion:
for a singleton coordinate some available covering owner is required;
for a closed partial set any connected completion must cross its
frontier. Earlier block exclusions cannot remove a motif assigned
to this root. Each added owner intersects current union, so all leaves
connected. Typed union/singleton bounds unchanged. Separate actual
anchor census includes every anchor motif, even if disjoint from R;
a targeted equality disjoint from R becomes a constant obstruction.
No global old-only subset enumeration. With D=max original coordinate
load, fixed m=4/6, counted nodes+postings O((|R|+1)(1+D)^5).
No bound on total compile walltime or output growth beyond explicit caps.

## Exact streamed coefficient compilation

At each leaf enumerate all canonical balanced signs by sorted original
IDs, directly accumulate residual of unchanged old owners. Group by
active mask and sign, exact GF5 RHS; anchor projection only for requested
target palette values. Join signed half sums using #915 2+2 MITM,
deduplicate forbidden subtuples and exact DFS. Old constraints always
complete; proper target subset allows other bins to change, so report
full final spectrum. No global optimum claim, NO_FEASIBLE only for
specified block/domains/target. Stream motif events into target sets,
no global signed-event vector. Multiword nibble keys 8 uint64 words
support up to128 coordinates, no carry between 4-bit lanes since max
sum8 and +3<=11; exact hash equality compares all eight words.
Masks for support closure use unsigned128. Public wrapper explicitly restricts dimension to84 (inherited #880)
and n<=768; the native key layout is checked
at 128 via isomorphic small literal oracle. Explicit census nodes+scans,
event, compile and search caps UNKNOWN without assignment. Work counters
do not include all setup costs. Positive outputs independently verified.

## Structural transversal bound W33-159

For each baseline literal witness W, change set must hit W minus anchor.
Exact finite search on residual witness bitmask and remaining size:
pick an uncovered edge and recurse for each member, remove all hit
edges. Memoized subproblem independent of earlier owners (their
residual degree zero). Max residual degree times remaining size below
uncovered edge count proves impossible. Exhaust smaller radii; first
cover proves exact structural tau, not existence of coefficient repair.
W33-159 independent radix5 literal census gives37 events,27 bins,
94 old participants, exact tau12. Stronger compact certificate: ten
pairwise vertex-disjoint singleton edge families, plus a disjoint
three-edge family {25,26,65,67,138}, {26,50,77,98,158},
{28,64,75,138,158}. Its pairwise intersections are 26,138,158,
triple intersection empty, so at least two vertices needed. The
family unions are disjoint, giving 10+2=12, independently of
transversal search. Check literal equalities, family disjointness,
empty common intersection and explicit 12-cover, with mutation tests.
Greedy four-block (24,44,45,119) hits21 events and all original events
in11 bins. The retained target combines those11 and24 initially
allowed bins. First specialist 48790305966 SUCCESS found exact values
(3,29,3,10), preserves all initial allowed and frees11, mass37->18,
35/51 allowed. Independent original artifact audit reconstructs PG(3,3),
all old sums and both full spectra. Remaining18 literal events have
structural tau8; requalify final witness census and exact cover in CI.
Not a full all-palette repair or proof that 12 coefficients suffice.
Compare W32 local vs global #915 exact target/join/forbidden/search
ledgers and solution, #906 per-root counts. Small Cartesian differential,
cross-word layout and caps, 50 random exact transversal comparisons.
W33-159 bounded full-domain four-block experiment, freeze verified
positive assignment and full final spectrum as regression.
No global ASET bound, no W38 growth, no independent scientific review.
