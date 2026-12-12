# APP-GIO-02B.4 — bounded local type neighborhoods, two-view canonical anchors

Status: DERIVED_CLASSICAL / EXACT_COUNT_ONLY / NO_GLOBAL_COMPONENT_BOUND /
RESEARCH_COMPARATOR / NO_NOVELTY / NO_DEFAULT_PROMOTION / NO_RUST_GO.
Strict child of #923 at 2701c4442ed7fa5691519ee51ce2bba052de6444.
All four exact-head workflows SUCCESS: Research 48956742360 (5/5),
INDEX 48956742348, component 48956742369, sparse 48956742420.
Entire parent chain remains draft. No main/parent/GIO/C3 changes.

## 1. Domain and contract

Same original-owner-ID connected leafless motifs and five count fields
as 02B.1--3, rank 1..8, selected sizes K subset 2..6, bounded final
assignment batch. Types are exact distinct support tuples, not arbitrary
graph twins. Remove the global bound on size of a connected component
of the intersection graph of active types. No bound on global degree
or multiplicity. Instead, bound the *work of a particular update*.
COMPLETE gives exact rows and commits. UNKNOWN gives no rows and changes
no state; reason names the first exhausted cap, including ball_types.
No OUT_OF_MODEL for a legal support state; a failed radius budget is
not evidence that the final topology is invalid. No automatic fallback.
Invalid input ValueError before mutation. Single writer, in-memory;
not crash-safe, concurrent, byte-bounded, cryptographic or a signed
finite-field collision certificate.

## 2. Radius lemma and index

Set R=max(K)-1. Every connected motif with k owners has <=k occupied
types, connected in the induced type intersection graph. If it contains
type g, every occupied type is at distance <=k-1 from g in the full
active type graph, hence belongs to B_R(g). This is only a necessary
condition; a selection inside the ball still needs the exact induced
connectivity and coordinate-coverage predicate Q from 02B.2. Using
the ball itself as a connectivity certificate would be wrong.

Maintain owner->type, type->positive multiplicity, coordinate->set of
active types and global counts. Final counts overlay changes <=2b
types for b changed original IDs; new postings filter extinct base
types and add newly active types only. Discover old and final balls
by FIFO BFS on implicit type graph; cache only by (view,seed), NOT
by membership of a discovered vertex in another seed's ball.
Do not expand vertices at depth R. A coordinate can be scanned once
per ball: first scan occurs at minimum reached depth and discovers
every active type incident on it by the next depth. Any later scan
cannot improve those distances. Postings charged before filtering.
No global component labels or traversal. No topology bound to validate
after a split/merge. Commit indices only after both views succeed.

## 3. Canonical least changed type: one view

For old view let n_t be total old multiplicity and u_t=n_t-d_t
unchanged capacity (departures); for new view use n_t-a_t (arrivals).
Order support tuples lexicographically. Each motif meeting changed-ID
set A has a unique minimum type g among its genuinely changed members
in that view, not necessarily its minimum occupied type. All its
types are in B_R(g). For anchor g build one-view cells with:

    t<g: total capacity u_t, subtraction capacity u_t;
    t=g: total capacity n_g, subtraction capacity u_g;
    t>g: total capacity n_t, subtraction capacity n_t.

The binomial-product difference counts exactly those identity sets
with no changed member at any earlier type and at least one changed
member at g. Later types can include changed and unchanged members.
No distinguished individual owner is chosen, so a motif with several
changed owners at g is counted once. Test Q on selected types.
All and only anchored motifs are counted, partitioned by g.
Using least occupied type or discarding earlier unchanged types
would miss valid motifs. The same vector may be evaluated in more than
one anchor block but the represented ID sets are disjoint.

## 4. Canonical least move cell: common motifs

Every common motif meeting A contains a retained changed ID, hence
a genuine move (g,h), g!=h. Order the nonzero move cells lexicographically.
Assign the set of original IDs to its least occupied move cell e=(g,h).
In the old view all selected types lie in B_R^0(g); in the new view
all lie in B_R^1(h). These balls may be far apart, disconnected as a
union, or embedded in huge components.

Build exactly the following eligible cells for e:
- diagonal (t,t) if t lies in the intersection of the balls and
  n_t^0-d_t>0: both capacities equal that unchanged multiplicity;
- nonzero move cells (p,q)>=e with p in old ball and q in new ball:
  total capacity m_pq, subtraction capacity 0 for e and m_pq for later
  cells. Earlier moves are omitted. No inserted/deleted IDs.

Every retained owner in a common motif of anchor e is in one such cell.
The product difference selects at least one member of e and forbids
earlier moved members; both projected Q predicates are evaluated.
Conversely any counted set is a common anchored motif with minimum
move cell e. Unique original-ID partition by e proves exact sum,
including whole-motif relocation and arbitrary alternating cross-time
chains. No need for joint component closure or scanning all owners.
The diagonal test is intersection, NOT union. Off-diagonal cells
test old and new endpoints separately; a move can preserve a motif
even if its old/new supports are disjoint.

Let O,N be old/new anchored counts and I anchored common counts.
Unchanged-only motifs cancel exactly (02B.1/2), so for each k:
removed=O-I, created=N-I, preserved=stored_before-removed,
after=preserved+created. All arithmetic exact integers. Since all
search and validation precedes persistent writes, UNKNOWN preserves
owners, multiplicities, postings and counts. Use the existing sparse
bounded-composition generator unchanged; its active-cell property
applies with capacities relative to the anchor, not globally unchanged
membership in later cells.

## 5. Priced locality and limits

Let b be changed IDs, L the maximum admitted ball size in a COMPLETE
transaction, r rank, K requested sizes. At most b old balls, b new
balls (cached by seeds), and b move anchors. Types admissions <=2bL.
Distinct coordinate probes <=2bLr; a scanned coordinate's active
postings are <=L in its view because all neighbors are in the ball.
At most b extinct old types can still occur in filtered new postings.
Raw posting visits <=2bLr(L+b) (loose bound).
Cell construction: <=2bL one-view inspections, <=bL diagonal
inspections, <=b(b+1)/2 move inspections; charge these even if
rejected. At most L nonzero one-view cells and <=min(L^2,L+b)
nonzero joint cells. For each k a conservative candidate bound is

  b * (2*C(L+k-1,k) + C(min(L^2,L+b)+k-1,k)).

Actual anchored capacity leaves usually much fewer. Unlike 02B.3
vs 02B.2, no guarantee of vector count dominance over the component
strategy: different anchor restrictions can split a vector's weight
into several disjoint subfamilies; repeated coefficients/ball scans
can be slower on small components. Need matched benchmarks.
Generator branch/cell/coefficient bounds remain per-block as in
02B.3. Scratch O(bLr+b+L*kmax) entries/refs up to constant factors
and joint cells O(L+b); cached balls O(bL), persistent index charged
separately. This excludes integer bits, Python allocator overhead,
sort/lookup cost and output rows. No wall-time/RSS bound. If the
type degree is bounded by D, radius ball size <=1+D*sum_{j=0}^{R-1}
(D-1)^j for D>=1 (D=0 gives 1; D=1 use 0^0=1). In a chain
R=5 gives <=11 regardless of length. This does not require the
algorithm to compute or enforce a global degree bound.

Budget extends the five 02B.3 counters with total type admissions,
coordinate probes, and per-ball size cap. Cell inspections include
block preparation. Cap checked before charge/admission, so all
actual counters <= their caps, peak_ball <= ball_types. UNKNOWN on
any exhausted cap, even if the global component is small. A large
degree may require larger ball/work limits; no assertion of scalability
on arbitrary dense type graphs. Zero budget accepts an empty/no-op
batch. All counters are explicit but not every CPU/allocator cost
is individually metered.

## 6. Evidence and next gates

Original #923 artifact 16608974413 re-downloaded and verified:
67890 bytes; ZIP SHA256 de704300f4be5eefc183227e43a84ae31348295a8d1383a0e8ecf7cfc320081f,
CRC PASS, member SHA256 2e64ad687d8f84600d0e737bdaa5897cc7f0c8e81e0ba9130f1c0c868e3dd6c6.
Freeze all five output sequence hashes. Independent original-ID
literal combinations oracle, exhaustive 64x64 small transitions,
500 seeded mixed batches and component differential, multi-move
minimum anchors, far relabel, cyclic cross-time movements, all eight
caps/refusal/exact retry, final new bridge exceeding predecessor
component bound, high-degree refusal/retry (not model rejection),
chain 32 vs 160 and explicit Lifetime oracle. Compare all counts,
indices and ledger bounds. No predecessor tests removed.

Replay the five frozen #923 workloads against the unchanged sparse
component engine; compare new 32/160-type chains against the
Lifetime explicit identity-to-count adapter (component engine not
applicable). Both chain traces use same anchor IDs and local topology;
require identical full update work ledgers. All output sequence
digests match comparator, original frozen hashes for old workloads.
One warmup, three rotated timing rounds, separate traced allocation
run. Setup charged, p50/p95 update, raw ledger and timing artifact.
Synthetic legal traces, single hosted runner, traced Python allocations
not RSS; no external F-IVM/production comparison or timing gate.
No claim of beating graphlet/dynamic-subgraph or factorized IVM
literature; canonical partition + radius locality are classical
derivations in the frozen predicate model.

Next 02B.5: measure and reduce repeated anchored work, especially
small components with large moved-cell counts. Evaluate hybrid
connected-occupied-type generation versus radius-bounded composition,
with a strong same-output explicit comparator on long components.
Then 02C adaptive engine only with charged dispatch/initialization and
one exact transaction/refusal contract. GF5 weights need independent
sign/identity mapping. No merge, default promotion or independent
scientific acceptance authorized here.
