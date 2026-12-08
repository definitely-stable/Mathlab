# Frontier 2026 C3 — exact bounded transversals by lazy spectrum separation

**Status:** RESEARCH_INPUT / CONDITIONAL_TRANSVERSAL_THEOREM /
BOUNDED_W38_CONTINUATION. Strict child of #888 at
`67dccb30a132e4445b0464d7793cf2d2ebc7cc44`.
Parent exact-head Research 48134743633, INDEX 48134743546 and
specialist 48134743864 SUCCESS. Independent scientific review absent.
#884, #886 (updated exact HEAD 67ef53b15982b295e3b940f660804199ae830d9b)
and #887 also have three successful exact-head workflows. No merges.

## 1. Audited parent result

Downloaded original #888 artifact 16200048351, ZIP 634 bytes;
SHA256 20462a64386c74f74095b5958a590a31823255c4ce3b959b4a1d42acb02f80f2
matches metadata; CRC test passes, sole member repair.json.
W32 fixed forced p=1, original ID 9 changed, three spectrum calls;
full coverage 45 singles, 990 pairs, 14190 triples. W38-1024 input
full coverage 1024, 523776, 178433024; next owner ID 1024 has COMPLETE
spectrum with zero forbidden values. No W38 repair was run.
Thus there is no evidence of palette saturation at this boundary.

## 2. Exact separation theorem

Fix a certified assignment A on n distinct original supports, one new
support and its fixed palette value p, and mutable old-owner set M.
Let H_p contain old-owner sets of all disjoint signed 2v2/3v3
collisions involving the new owner with value p. Each edge has size 3
or 5; a projected edge E intersect M may be empty. Because the old
prefix is certified, any collision in the extension involves the new
column on one side. Cancelling common owners reduces an overlapping
3v3 collision to a disjoint 2v2; an equal singleton cannot occur by
distinct supports, all coefficients nonzero. Checksum separates
different subset sizes.

For D subset M, the assignment obtained by deleting D and adding
the fixed new column is collision-free iff D hits every edge of H_p.
Necessity: a witness disjoint from D persists literally. Sufficiency:
a surviving collision would reduce to a witness edge disjoint from D.
Hereditary uniqueness certifies every surviving old prefix. Thus the
complete #884 spectrum is a separation oracle: ALLOWED iff D hits
all edges, otherwise it returns one surviving literal disjoint witness.
It is not necessary to materialize the complete hypergraph.

Starting at D empty, if a witness remains, branch on each mutable
owner in that witness. If no mutable owner exists, the fixed pattern
cannot be repaired by changes restricted to M even with unbounded
radius. At radius r stop a forbidden node. At an allowed node record D
and do not explore its supersets. Duplicate states and supersets of
already feasible states can be pruned. Any inclusion-minimal hitting
set F of size <=r survives at least one path: at each forbidden
D subset F, F must contain a new owner of the surviving witness;
no proper subset D of F is feasible. Postfilter feasible terminals
by inclusion. Conversely every recorded terminal is a hitting set.
Therefore COMPLETE returns precisely all inclusion-minimal hitting
sets of size <=r; if nonempty, their minimum size is the exact
transversal number, otherwise it exceeds r. UNKNOWN never asserts
minimality or absence; partial feasible deletions are labelled as such.

At most sum_{i=0}^r 5^i oracle calls before dedup/pruning. This is
a bounded-branching *call* count, not a native running-time bound.
Index building and complete 51-pattern spectrum costs remain.
One original witness per visited state is sufficient. Original
positions are reconstructed from the survivor map and GF5 equality
rechecked. A disjoint packing of nonempty mutable-projected edges
provides a certified lower bound even on incomplete search; a locked
edge is a stronger impossibility result. Witnesses are for one fixed
p, not unions over alternative palette values.

## 3. Repair is strictly a separate problem

Any successful coefficient repair must change a hitting set, since
a trade untouched by coefficient changes remains an equality. Hence
tau(H_p) is a lower bound on repair radius; hitting all old witnesses
does NOT imply that the removed columns can be reinserted with
different values. New collisions may arise during reinsertion.
Inclusion-minimal hitting sets alone are not complete for coefficient
repair: a nonminimal superset may be required if reinsertion into
a minimal deletion fails. A future complete radius-r repair must
search the relevant supersets up to r and the exact joint palette
assignments (or prove a stronger replacement lemma). No radius-two
coefficient repair theorem or global UNSAT claim here.

## 4. Falsification and finite obstruction

Synthetic weight-four double D6 control (not an actual GQ): two signed
six-owner relations share only the new column (0,1,2,3). Ten old
supports occupy two disjoint private coordinate blocks. Independent
local literal dense census on old all-ones columns found no collision
at orders 1,2,3; extended all-ones assignment has exactly two triple
collisions: (0,1,10)=(2,3,4) and (5,6,10)=(7,8,9), in subset-sum
notation. No pair collision. The two five-owner edges are disjoint,
so tau=2, with 25 possible minimal pairs. Hosted test independently
enumerates all deletion subsets at radii 0..3, compares every minimal
set, tests packing and protected/locked witnesses, UNKNOWN and timeout,
and genuine W32 p=1 original-ID control. Qualified wrapper fully
verifies the input and every returned feasible deletion; all 25
double-D6 final nine-owner assignments must have coverage (9,36,84).
Four test methods. No native local run claimed.

## 5. Separate W38 forward diagnostic

Reuse hosted1024 receipt from #888. Full independent #880 verification
of old assignment, then complete #884 spectra for up to eight
successive original owners 1024..1031; choose smallest allowed
palette index at each step. No mutation of any old coefficient or
skip. Stop honestly at a full forbidden palette, budget or timeout.
Full independent verification of final complete prefix, source and
assignment digests and complete per-owner count ledger in separate
artifact. First spectrum must reproduce 51/51 allowed from #888.
Maximum target 1032, independent pair cap C(1032,2), total sum cap
200 million, 500000 per bucket and explicit process timeouts.
This is a new bounded experiment, not evidence yet of 1032.
No durability protocol change or overwrite of frozen checkpoints.
Two independent specialist jobs so a slow W38 diagnostic does not
hide the finite transversal result.

Exact-head Research, INDEX, specialist and independent review
required. No main/parent/GIO/canonical literature mutation; no new
ASET exponent, asymptotic continuation, external theorem or novelty
claim. Next use actual witnesses and exact reinsertion for bounded
radius two; keep monotone W38 scaling separate until true obstruction.
