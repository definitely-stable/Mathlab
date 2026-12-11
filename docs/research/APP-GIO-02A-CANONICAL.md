# APP-GIO-02A — canonical exclusive-frontier enumeration

Status: DERIVED_CLASSICAL / EXACT_SAME_OUTPUT_COMPARATOR / NO_NOVELTY /
NO_DEFAULT_PROMOTION / NO_RUST_GO. Strict child of draft #911 at
0ef8959a329ba4731d7676459a8b7732c84be51e; parent all 3 workflows SUCCESS
(48695432504, 48695432420, 48695432506), full Research 5 jobs SUCCESS.
Independent scientific acceptance not yet recorded. No parent/main edits.

## Model and theorem

Preserve exactly the APP-GIO-01 contract: connected leafless original-ID
sets of selected sizes in 2..6, nonempty support rank <=8, old/new
atomic final-assignment identity delta, three shared operation budgets,
no mutation on UNKNOWN. Same minimum changed anchor a; in each view
ignore smaller changed owners, not all smaller IDs. This is important:
a valid connected set may require first choosing an owner with a larger
ID and then a smaller unchanged owner. No signed collision equivalence.

For a partial owner set S, let U(S) be its coordinate union. The implicit
intersection graph has neighbors whenever two supports intersect.
A node holds an ordered frontier of available adjacent owners not yet
assigned to an earlier sibling, and the coordinate union prior to adding
the last owner v. Add only fresh neighbors w outside S with support(w)
disjoint from U(S minus {v}); find them by scanning support(v) minus
U(S minus {v}). Union with the inherited remaining frontier. Pop a
deterministically chosen candidate, recurse with the remaining frontier,
then exclude it for all subsequent siblings. The empty prior union at
the anchor admits its entire permitted neighborhood. Terminal depth
requires no expansion. At selected sizes use literal multiplicity >=2.

**Completeness and uniqueness:** For any fixed connected target T
containing a and no smaller changed owner, maintain S subset T and
a branch that never excluded a member of T. If S != T, connectivity
gives at least one adjacent member of T outside S. The frontier contains
it: a vertex with first adjacency at the latest addition was admitted
as fresh; any earlier adjacent vertex was either inherited, chosen or
excluded, and the last case is forbidden by the invariant. The first
popped member of T determines the unique child that can contain T.
All prior siblings lack their chosen vertex in T; all subsequent siblings
exclude that first member. Recurse until T is reached. A previously
excluded neighbor cannot reappear because it intersects the previous
coordinate union at every later depth. Conversely every child is
adjacent, permitted, and distinct from its current owners, so every node
is a valid connected partial set. No singleton pruning before terminal
check. This constructs a tree containing exactly the same unique
connected states as the parent seen-based search. No new graph
enumeration theorem claimed: this is ESU-style canonical exclusion.

**Ledger theorem:** For any COMPLETED comparison from the same
state and edit batch, both algorithms admit the same number of states
and qualifying hits, and canonical raw posting visits <= parent visits.
Proof: same partial sets per anchor and per view; at each nonterminal
set the parent scans all coordinates in U(S), the child scans a subset
(the newly exposed coordinates); each scanned coordinate uses identical
old/new raw posting lists and filter accounting. Traversal order can
differ on refusal; no claim that partial work or reason is identical.
For a common-coordinate clique with n old owners and insertion of a
single new owner, k=max size, n>=k-1, canonical scans n+1 postings once;
parent scans (n+1)*sum_{j=0}^{k-2} C(n,j) postings. Both must still
materialize all requested witnesses. Dense n=10,k=6 gives 11 versus
4246 postings and 638 states, with 372 created motifs for sizes 4,6.

**Auxiliary search storage:** For intersection max degree D in a view,
frontier size <= kD. Depth <=k; DFS frames retain O(k^2(D+r+1))
ID/counter entries excluding the old/new hit sets, base index, overlay,
output, object overhead and integer bits. Parent seen contains one
entry per visited connected set within an anchor. This removes its
global per-anchor visited-state retention; it is not a universal bound
on total memory, nor necessarily less on tiny inputs. Frontier copies,
set/sort operations, disjointness checks, and hit/output materialization
are paid; lower posting count does not imply lower wall time.
Parent's caps are unchanged (raw postings/states/hits); no byte cap.

## Source transfer and limits

- Wernicke (2006), Efficient detection of network motifs,
  https://pubmed.ncbi.nlm.nih.gov/17085844/ : ESU/exclusive neighborhoods.
- Komusiewicz and Sommer, Enumerating connected induced subgraphs:
  Improved delay and experimental comparison,
  https://doi.org/10.1016/j.dam.2020.04.036 : explicit graph exact-size
  enumeration; not our filtered leafless batch delta.
- 2026, An algorithm with a delay of O(k Delta) for enumerating
  connected induced subgraphs of size k,
  https://www.sciencedirect.com/science/article/abs/pii/S0890540126000490 :
  explicit graph fixed-size delay; cannot inherit its bound after
  filtering arbitrary numbers of nonqualifying connected sets.
- Berkholz et al. (2017), https://arxiv.org/abs/1702.06370 :
  q-hierarchical dynamic conjunctive-query dichotomy; model restrictions
  (especially self-joins) matter; no direct conditional lower bound.
- F-IVM, https://doi.org/10.1007/s00778-023-00817-w :
  factorized views; requires same-output competitor, not claimed implemented.
  Count-only and factorized representations need separate output contract.

## Evidence contract

Independent literal combinations/reachability/coverage oracle, 64 K4
states and both directions of every toggle, all 256 four-owner support
states including absence and duplicate supports with joint updates,
384 fixed-seed mixed batches, nonmonotone labels, overlays, dense exact
ledger and all cap refusals/retry. Each completed comparison requires
exact output, final state, state/hit ledger equality and nonincreasing
postings. Existing parent tests unchanged.

Same-output benchmark: sparse cycle, dense shared coordinate,
overlapping rank-3 synthetic topology and unweighted Zachary Karate Club
34-vertex 78-edge dataset (NetworkX 3.6.1 data convention; see
https://networkx.org/documentation/stable/reference/generated/networkx.generators.social.karate_club_graph.html).
Owners are original edge IDs; update trace is synthetic remove/reinsert
and two-owner swap/restore, NOT a recorded workload. Karate sizes 3,4
vs sizes 4,6 for other cases; compare within each case only. Setup
includes initialization by batches, exact result construction and digest;
update timings include apply only. One warmup and three alternating-order
rounds, 14 updates per round (including no-op swaps in dense case),
42 samples, p50 and nearest-rank p95, separate tracemalloc run per
implementation including setup, update, and diagnostic bookkeeping
but excluding final snapshot. Traced Python allocations not RSS.
Fixed explicit caps; assert completion and same digest and ledger
on every run; no time threshold or speedup claim. Store raw JSON in
hosted artifact and print summaries. Parent not modified.

Next: independent review and exact-head specialist/Research/INDEX
gates. Analyze each case, including regressions, before default selection.
APP-GIO-02B: exact factorized COUNT-only mode for a precisely restricted
family (e.g. isolated identical-support classes), separate net created
and removed counts vs mere signed net count, explicit output-contract
comparison. General factorized IVM and larger real trace still open.
