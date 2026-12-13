# APP-GIO-02C.2e.1 — canonical rank-two K5/K6 catalog

Status: RESEARCH_CATALOG / EXACT_STATIC_REFERENCE / NO_DYNAMIC_PROMOTION /
NO_SOTA / NO_RUST_GO. Strict child of #942 at
ae9d23399adb64a4fe0294406c5cad0203cc499d. All four parent exact-head
workflows SUCCESS: pruning 49087756889, K4 49087756887, INDEX
49087756898, Research 49087756878 (5/5 jobs).
Original parent ZIP 16665425692 actually downloaded and verified:
159080 bytes, SHA256
333dffab85601a6ba54044198327a1280907c4d0f538a875ddf6b66fd53d19cb,
CRC PASS, member SHA256
3cb8a2c474cd0f7330eda4491a93346df09f9404cad77add41301bd5e1c5573c.
No predecessor changes, no merge.

## Mathematical domain and completeness

Exactly two distinct coordinates per selected original owner, no loops,
parallel support occurrences allowed, non-induced connected leafless
motif, unordered original IDs. For k selected owners form a loopless
multigraph with one edge occurrence per owner. The support intersection
graph is connected iff the used-vertex multigraph is connected:
a path of intersecting edges induces a walk, and conversely every
edge in a connected graph is linked by such a chain. No singleton
coordinate iff every used vertex has degree at least two (multiplicity
included). Degree sum 2k implies 2 <= v <= k. Thus for each v enumerate
all multisets of k elements of the C(v,2) possible simple edges on
labels 0..v-1. Retain exactly connected multigraphs with all v degrees
>=2. Every isomorphism class occurs among these candidates; permutations
of vertex labels preserve the predicate. Select lexicographically
minimum sorted sequence of edge occurrences; remove its full vertex
orbit. This is exhaustive, finite, and nonredundant. No unlabeled
edge permutations required. Candidate count per v is
C(C(v,2)+k-1,k). Enumeration limited deliberately to k=2..6.

Catalog counts (independent support-composition enumeration):

| k | v=2 | v=3 | v=4 | v=5 | v=6 | total |
|---|---:|---:|---:|---:|---:|---:|
| 2 | 1 | - | - | - | - | 1 |
| 3 | 1 | 1 | - | - | - | 2 |
| 4 | 1 | 2 | 1 | - | - | 4 |
| 5 | 1 | 3 | 4 | 1 | - | 9 |
| 6 | 1 | 5 | 12 | 7 | 1 | 26 |

Labeled counts on fixed used vertex set:
k=2: 1; k=3: 1,1; k=4: 1,6,3;
k=5: 1,12,42,12 (67 total);
k=6: 1,19,149,325,60 (554 total).
42 patterns over k=2..6. These are counts of abstract support multigraph
types, NOT HYP-105 GF(5) collision classes or counts of original owner
identities. Agreement with prior K3/K4 classifications is a regression
gate, not evidence for signed collision equivalence.

Each record stores multiplicities, vertex degrees, beta=k-v+1,
multiplicity-preserving vertex automorphism order, labeled orbit size,
and a partition of support edges into vertex-automorphism orbits.
Do not multiply automorphism order by parallel-edge factorials.
The vertex automorphism group acts on injective vertex maps freely,
and orbit-stabilizer gives labeled_count=v!/|Aut(H)|.
For edge orbit R, setwise stabilizer order is |Aut(H)|/|R|.

## Weighted static identity census

Given nonnegative edge capacities n_e (count of distinct owners),
for a pattern H with multiplicities a_f and injective vertex map phi,
the weight is product_f C(n_phi(f),a_f).
Every original k-ID motif determines one used multigraph, hence a unique
catalog type, and is represented by exactly |Aut(H)| injective maps
from that representative. For any one map the binomial product counts
unordered choices of owner subsets from disjoint support types.
Consequently
    M_H = (sum_injective_phi product_f C(n_phi(f),a_f)) / |Aut(H)|.
Ambient extra edges are irrelevant. Quotient exact; no symmetry
factorials for selecting unordered parallel owner instances.

## Rooted derivative reference

For a single edge e whose capacity changes from n to n', only maps
using e contribute. Injectivity means exactly one support edge of H
maps to e. Partition by its support-edge orbit R. Choose representative
f in R and enumerate maps with phi(f)=e as an unordered pair, both
orientations. Every unrooted embedding using e in this orbit is
represented |Stab_setwise(f)| times. All other support edge weights
are unchanged. Thus
    Delta M_H(e) =
      sum_R [C(n',a_f)-C(n,a_f)] *
      (sum_phi:phi(f)=e product_{g!=f} C(n_phi(g),a_g))
      / |Stab_setwise(f)|.
This also applies to insertion of new vertex labels or disappearance
of vertices, by using the union vertex domain with missing capacities
zero. Both endpoint orientations are required; do not divide by 2
again or substitute pointwise stabilizer. Signed arithmetic exact.
This is a bounded reference for future local derivatives, not a
production algorithm: full injection enumeration on <=8 active union
vertices, no dynamic state, no performance claim or resource cap beyond
domain bounds. The single-edge delta is net count only; full
identity-aware churn and movable-ID common census remain separate.

## Independent qualification

Production enumerates edge occurrence multisets and canonical
minimum occurrence codes. Independent tests enumerate simple support
sets and positive integer compositions of k, check degrees and DFS
connectivity, use maximum upper-triangle adjacency-vector code,
and compare entire per-type labeled multiplicities. Independently
check automorphisms, edge orbits, stabilizers and labeled orbit sizes.
Self embedding at own k must yield exactly one motif of that type;
deleting one occurrence must remove it. Literal original owner-index
subsets provide separate static weight oracle on seeded small inputs.
Compare every rooted derivative against full before/after per-type
counts. Include chorded cycles, repeated supports, mixed multiplicities,
large synthetic capacities (>u64), births/deaths and invalid domains.
No runtime dependencies in catalog or its tests. Predecessor native
tests use same pinned wheels as #942 in specialist CI. JSON receipt
contains complete catalog, 15 census rows and six weighted fixtures
with exact per-type before/after/delta vectors; canonical SHA256
of catalog records. Independent artifact audit required.
No timing benchmark: this slice proves catalog and reference formulas,
does not replace K3/K4 engines or claim speedup.

## Next gate: K5/K6 completion families

For a partial k-1 support multiset, every new endpoint outside the
used vertices would have degree one. A completion must cover all
singleton vertices and connect all components. Hence at most two
components and at most two singleton vertices are possible; for two
components the new edge must cross them. If connected and leafless,
any existing vertex pair qualifies. For k>=3 the number of possible
completions is at most C(k-1,2) (leafless uses <=k-1 vertices;
one leaf uses <=k-1 vertices and requires incidence to that leaf;
two leaves force the pair; a disconnected leafless partial graph
has <=k-1 vertices and only cross pairs). Tight for a (k-1)-cycle
when k>=4, or doubled edge for k=3. Thus candidate bounds 6 and 10
for K5/K6 rather than blindly inheriting K4's bound 3.
Full executable completion catalog and independently verified
two-time extension strata belong to 02C.2e.2; local K5 then K6
derivatives and atomic churn follow. Real streams, external weighted
comparators, signed GF(5), scientific acceptance, Rust and merge
remain separate gates.
