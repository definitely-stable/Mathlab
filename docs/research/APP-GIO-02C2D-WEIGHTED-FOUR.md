# APP-GIO-02C.2d — rank-two K4 structural completion

Status: RESEARCH_COMPARATOR / EXACT_RANK2_K4 / NO_DEFAULT_PROMOTION /
NO_SOTA / NO_RUST_GO. Strict child of #938 at
7daa278b4419ec35f0aab2db77b34f079e57c8c0. All three parent exact-head
workflows SUCCESS: weighted 49081014632, INDEX 49081014568, Research
49081014565 (5/5 jobs). Parent original ZIP 16662247106 independently
rechecked: 109539 bytes, SHA256
85eb6c6b562e16c742d035a787a3f146666e4544ce81b2aa6b311aa3ef65d1f4,
CRC PASS, member SHA256
05b7566abf59604cb50ef08499174eb1f095e51a0e9cd8f3903d6316ecd916bf.
No predecessor changes, no merge.

## Domain and exact classification

Exactly two distinct nonnegative coordinates per support; K={4}.
Arbitrary original IDs, repeated supports, movable IDs, bounded
final assignment batches. No rank-one supports, other sizes or signed
GF(5) claims. An owner subset is a motif iff the support intersection
graph is connected and every coordinate occurs at least twice.
Equivalently a connected loopless multigraph of four edges, minimum
degree >=2. Its number of vertices is 2, 3 or 4 since degree sum is 8.
At 2 vertices all four edges are identical. At 3 vertices either
two adjacent support types, each at least twice (hence 2+2), or all
three triangle sides with one doubled. At 4 vertices every degree
is two; connectedness forces a simple four-cycle. These four classes
are mutually exclusive. In particular two disjoint doubled supports
are NOT a motif. Chords in the full ambient graph do not disqualify a
selected four-cycle.

Write B_j(e)=C(n_e,j), n_e active owner multiplicity. Then

    M4 = sum_e B_4(e)
       + sum_{e<f, e intersect f nonempty} B_2(e) B_2(f)
       + sum_{triangles {e,f,g}} (B_2(e)n_f n_g
                              + n_e B_2(f)n_g + n_e n_f B_2(g))
       + sum_{four-cycle edge sets {e,f,g,h}} n_e n_f n_g n_h.

No enumeration of original owners required. No claim for K>4.

## Fourth-support completion lemma

For a fixed triple of support occurrences a,b,c (including repeats),
let F4(a,b,c) denote every fourth support making a valid motif.
A new vertex outside their union would be singleton, hence forbidden.
Complete case analysis:

- all equal: the common edge alone;
- exactly two equal a,a,b with a!=b: if a and b incident, answers b
  and the third side of their triangle; if disjoint, no completion
  (the two endpoints of b need coverage and repeating b disconnects);
- three distinct edges: a triangle permits any of its three sides;
  a simple length-three path permits only the edge between its two
  leaves; a three-star or a disconnected triple permits none. A star
  has three leaves; a disconnected triple has at least three leaves
  (path of two edges plus independent edge has four). One edge cannot
  cover them. Equivalently a distinct triple on 4 vertices with two
  leaves must be a path. No fourth-support enumeration outside this list.

Thus |F4|<=3, tight on a triangle. This is not the K3 unique
completion lemma. In particular exactly one moved owner can preserve
a K4 identity.

## Local phase derivative

As in #938, virtually remove all old instances of changed IDs, obtaining
the unchanged retained set U, then virtually add final instances.
O=|M0 minus MU| and N=|M1 minus MU|. Staged multiplicities on bounded
touched overlay; no persistent writes. Let d>0 be the multiplicity
change magnitude of e=(u,v) and D_j=C(hi,j)-C(lo,j). The positive lost
or gained motif count is

    D4 + D2 * sum_{f!=e, f incident e} C(n_f,2)
       + sum_{triangles containing e}
            (D2*n_f*n_g + d*(C(n_f,2)*n_g+n_f*C(n_g,2)))
       + d * sum_{simple u-w-x-v paths} n_uw*n_wx*n_xv.

Every path has three distinct edges, four distinct vertices; fixed
orientation from one endpoint of e yields each four-cycle once.
Scan smaller union-degree endpoint u for w, then the smaller
union-degree posting of w and v for x. All terms use current
multiplicity, so absent/extinct/not-yet-born edges have zero weight.
Do not enumerate ambient chords or induced subgraphs. Incident doubled
types visited once because distinct simple supports share at most
one endpoint. Old adjacency and born overlay have disjoint entries;
all scanned entries charged, even inactive. No copying global graph.

## Common affected identities: exactly j moves

Let m_(g,h) be retained changed-ID multiplicity (g!=h), and u_e
unchanged retained multiplicity. Any common affected identity contains
at least one such move and no deleted or newly created ID. Partition
by j=1,2,3,4 moved members.

j=1: unchanged triple must have >=2 distinct completions. By the
lemma the only possibilities are a triangle or two equal incident
supports plus a third. For move g->h, g!=h, both must be sides of the
same triangle; if disjoint contribution zero. Let t be the third
side (two unshared vertices). The unchanged triple is exactly one of
{g,h,t}, {t,t,g}, {t,t,h}. Hence

    J1 = sum_incident_(g,h) m_(g,h) *
         [u_g*u_h*u_t + C(u_t,2)*(u_g+u_h)].

All three alternatives disjoint. This is a closed local formula and
does not scan unchanged neighbors.

j=2: choose unordered multiset of two move cells a<=b; pair weight
m_a*m_b or C(m_a,2). Let V be the union of their OLD endpoints.
By connectedness at least one of the two unchanged supports is
incident to V (also when the moved supports are disconnected).
Enumerate each active unchanged edge e incident to V once using
adjacency (if both endpoints in V, choose smaller endpoint). Find
f in intersection F4(a.old,b.old,e) and F4(a.new,b.new,e).
Require u_f>0; when f is incident to V reject f<e. Thus e is the
smallest incident member of the unordered pair, not necessarily
the smallest of both supports. Use u_e*u_f or C(u_e,2) if e=f.
Multiply by move pair weight. This canonically counts every valid
pair exactly once, including opposite sides of a cycle swapped.

j=3: choose sorted multiset of three move cells with capacity checks.
Find g in intersection of both completion sets. The fourth cell is
diagonal (g,g); multiply the move triple binomial weight by u_g.

j=4: same sorted triple; choose completion pair (g,h) from the
Cartesian product (<=9) with g!=h, existing moved capacity, and
(g,h)>=third cell. Count binomial weight of all four cells, not
the triple weight times a possibly repeated capacity. This chooses
the first three cells of the sorted multiset uniquely.
No double-counting between j classes. J=sum_j J_j.

Finally removed=O-J, created=N-J, preserved=before-removed,
after=preserved+created. All arithmetic exact Python integers.
The J1 formula is genuinely new compared to K3; blindly reusing
K3's at-least-two-moves argument is invalid.

## Work and atomicity

p distinct moved cells <= b effective changed IDs. At most 2b phase
steps; exactly C(p+1,2) pair and C(p+2,3) triple visits on COMPLETE.
At b=64 these are 2080 and 45760. J2 additionally scans old postings
of at most four vertices per feasible move pair; J3/J4 use at most
two completion queries and nine completion-pair tests per feasible
triple. J1 uses at most b constant-size lookups. Phase path scan
cost depends on union degrees and codegrees; no universal local
constant bound. Meter raw neighbor probes, move pairs, triples,
completion calls/pair tests, actual comb calls, positive weighted
terms. Each priced event checked before work; fixed-rank auxiliary
operations and bounded normalization/overlay/sorting not separately
metered. Six nonnegative caps shared by all phases. No fallback.
UNKNOWN returns no rows and raw persistent state remains unchanged.
No commit before all refusal gates. Scratch O(b) entries plus bounded
rank/cell tuple scratch; no global materialization. Python allocation
and integer bit complexity, crash, concurrency, wall time and RSS
not covered. Different units from AdaptiveBudget, so completion
coverage not identical resource caps.

## Evidence and gate

Independent literal coverage/connectivity oracle tests all 680
triples of support occurrences from K6 against all 21 candidate
edges of K7 (including new-coordinate negative control). Exhaustive
65536 four-owner old/new transitions on K3, 600 random mixed edits
against generic and literal oracle, all 16 class transitions,
one/two/three/four-move cases, 10000 actual same-support owners,
synthetic >u64 cell arithmetic, all six live caps at zero and
complete-1 and exact retry, star beyond generic ball limit,
2048 unrelated support background. Existing tests unchanged.

Replay twelve inherited input traces (K4 outputs are NEW, not K3
digests), plus positive 16-cell contingency and single-move bridge.
Eight graph cases use independent static four-cycle edge identity
sets via opposite-vertex wedges, including chorded cycles. Weighted
cases use independent full cell-multiset census by literal degree
and connectivity; large distinct-support star stress has independent
zero certificate. Generic K4 and WeightedFour on same runner, every
row compared, full final snapshot, refusal+NOT_ATTEMPTED recorded.
No timing incomplete traces. Three rotated/reversed timing runs,
separate tracemalloc run, setup/p50/p95/p99/max and raw evidence.
No new external performance comparison: K3 dynG triangle_delta is
not K4 equivalent. Single synthetic runner; no RSS, real streams,
production default or scientific acceptance. Independent artifact
audit and full exact-head CI required.

Next: if verified, investigate rank-two K=5/6 via complete multigraph
type classification and completion bounds, not blindly extend the
K4 derivative or cubic move census. For K4 high-degree/cubic move
stress, only optimize if measured blocker. Real stream/external
four-cycle comparison and GF(5) signed predicate remain separate.
No merge/Rust approval.
