# APP-GIO-02B.1 — exact factorized count delta for disjoint support classes

**Status:** DERIVED_CLASSICAL / RESTRICTED_COUNT_ONLY / NO_NOVELTY_CLAIM /
NO_DEFAULT_PROMOTION / NO_RUST_GO.
Strict child of #917 at c4d584c0b34293473d38423a4cd34c95f070be75;
exact-head specialist 48790663771, INDEX 48790663453, Research
48790663522 all SUCCESS. Parent chain #911/#914/#917 remains draft.
No changes to main, predecessor implementations, GIO or Frontier C3.

## 1. Frozen domain and contract

A finite set of named original owners has nonempty coordinate supports,
rank <= r <= 8. Different active support values are pairwise disjoint;
identical supports of different owners are legal. Canonical support keys
are sorted tuples of coordinates. The intersection graph consists of
disjoint cliques of true support twins. Same predicate as APP-GIO-01:
a connected set of k distinct owners, with each present coordinate
covered >=2 times, for selected sizes K subset {2,3,4,5,6}.
Every k-subset within one class is a motif and no cross-class set is
connected. This is a restricted graph family, not a proof of
factorization for general intersecting support types, nor a signed
finite-field collision verifier.

Input is a bounded dict of final assignments, None deletes, absent
deletion is a no-op, support upsert preserves owner ID. Validate the
final state, not intermediate edits. Distinct active support values may
change, including group extinction, creation, whole-group relocation,
split, merge and simultaneous coordinate reuse. COMPLETE returns exact
rows (k, before, after, created, removed, preserved), with created and
removed defined as cardinalities of identity-set differences and
preserved as identity-set intersection cardinality. No identity lists
or witness extraction. OUT_OF_MODEL returns no rows and changes no
state; invalid input raises ValueError before mutation. Max edits and
rank bound work; no inherited states/postings/hits budget (different
output contract). Ordinary single-writer Python execution only, not
crash-safe, concurrent, byte-bounded, cryptographic or Byzantine.

## 2. Classical contingency identity, proof and localized algorithm

Let n_g^0 and n_g^1 be class sizes before and after the batch. For each
pair (g,h) let t_gh be the number of original owner IDs present both
before and after with old support g and new support h. Insertions and
deletions do not enter any t cell. For fixed k >=2:

    M0 = sum_g C(n_g^0,k), M1 = sum_h C(n_h^1,k)
    I = sum_(g,h) C(t_gh,k)
    C = M1 - I, D = M0 - I.

Proof: each motif before (after) is a k-subset of exactly one active
class. A common motif must be a subset of exactly one old class AND
exactly one new class, hence of a unique contingency cell. Conversely
every k-subset of a cell is a motif in both states. Disjointness by
original ID-set identity gives the sums. These are familiar partition
intersection/binomial counting identities, not a new general theorem.

The maintained state consists of owner -> support, support -> positive
multiplicity, coordinate -> unique active support, and exact totals.
Normalize the batch to b genuinely changed IDs. For touched support
g let d_g count departures, a_g arrivals (including deleted/inserted
IDs respectively), m_gh count nontrivial moves of retained IDs.
T = union of departure and arrival supports; |T| <= 2b.
Then n_g^1=n_g^0-d_g+a_g; the touched diagonal cell t_gg=n_g^0-d_g.
All off-diagonal cells are exactly the sparse moves m_gh; <= b cells.
Every untouched class has t_gg=n_g^0=n_g^1 and no off-diagonal cell,
so its contribution cancels from both differences.

    O = sum_(g in T) C(n_g^0,k)
    N = sum_(g in T) C(n_g^1,k)
    J = sum_(g in T) C(n_g^0-d_g,k) + sum_(g,h) C(m_gh,k)
    created = N-J, removed = O-J
    preserved = stored_total-removed
    after = preserved+created.

No global owner scan, no explicit motif set, no dense old/new matrix.
All arithmetic exact Python integers, not modulo 2^64.

## 3. Final-model invariant and atomicity proof

Before mutation compute final multiplicities for all touched classes.
Check every coordinate of each surviving touched class against the
old coordinate index, allowing a different incumbent only if its final
multiplicity is zero. Also check a temporary map of surviving touched
coordinates for conflicts between new classes. Untouched classes were
pairwise disjoint by induction, so the two checks cover every possible
conflicting pair: touched/untouched, touched/touched. If either check
fails, return OUT_OF_MODEL before modifying owners, groups, coordinates,
or counts. Once validation and arithmetic finish, remove dying classes
first, then insert newly active classes and update owners and counts.
An unchanged class keeps its coordinate ownership. This preserves the
invariant and exact totals from the initially empty state.

The final-state interpretation is necessary. For example, relocating an
entire class {0,1} -> {1,2} is legal when the old class disappears,
though moving just one of its owners first is not. A swap of one member
between two size-two classes leaves M0=M1=2 but C=D=2 and I=0; signed
net count alone would lose the churn. An overlapping pair of distinct
supports {0,1} and {1,2} is rejected, even if a particular update
happens to create no motif. For general overlapping classes a connected
mixed-class motif can exist, e.g. two owners with {0,1} and two with
{1,2}; neither the independent binomial sum nor its delta is complete.

## 4. Priced resources

For e input entries and b changed owners, at most 2b touched classes,
b nonzero off-diagonal move cells, 2br final coordinate checks and
|K|*(3|T| + #moves) <= 7|K|b calls to comb. No binomial calls on
a no-op; preserved count is still returned. Each support normalization
sorts <=r coordinates; sorting touched keys costs O(b log(b+1))
comparisons of <=r integer IDs. Under expected dictionary-operation
costs, total operations O(er log(r+1) + br log(b+1) + |K|b)
apart from big-integer arithmetic (counts up to C(n,6), O(log n)
bits for fixed k, coordinate ID comparison/hashing also not free).
Extra scratch O(br + |K|) entries, retained O(nr + gr + |K|) entries,
where g is number of active classes and n owner count. This is a
count/entry model, not RSS, constant time in bit complexity, or
worst-case Python hash guarantee. Diagnostic snapshot scans owners.
Work ledger records input edits, changed IDs, touched groups, moved
cells, final coordinate checks and binomial calls; not all CPU costs.

Large exact countermodel: add one owner to a class of 20,000 owners.
C(20000,5) new six-motifs exceeds uint64. Exact count is obtainable
with a constant number of binomial calls for fixed K, while identity
enumeration must emit C(20000,5) distinct tuples. This compares
different internal strategies adapted to a COUNT output, not a claim
of speeding up the original ID-list contract. Retained owner map is
still charged. The global census comparator returns the SAME rows
without materializing motifs, so beating enumeration alone is not
sufficient evidence of product advantage.

## 5. Prior art and novelty limits

- Nikolic/Olteanu, SIGMOD 2018, Incremental View Maintenance with
  Triple Lock Factorization Benefits, https://arxiv.org/abs/1703.07484 .
  Multiplicities and factorized aggregate maintenance already known.
- Kara et al., F-IVM, VLDB Journal 2023,
  https://doi.org/10.1007/s00778-023-00817-w .
  Ring-valued factorized IVM, not reproduced in this slice.
- Olteanu, Recent Increments in Incremental View Maintenance,
  https://arxiv.org/abs/2404.17679 . Fine-grained update/output tradeoffs.
- Jerrum/Meeks, The parameterised complexity of counting connected
  subgraphs and graph motifs, https://www.sciencedirect.com/science/article/pii/S0022000014001627 .
  General variable-k hardness is not a lower bound for fixed k<=6 here.
- Mornie et al. 2026 hypergraph motif counting implementation,
  https://github.com/bmornie/Hypergraph-motif-counting .
  Dynamic motif frequencies are established; their motif definitions
  and update/output models need an explicit same-task mapping first.
- FDB Research adaptive heavy/light IVM,
  https://fdbresearch.github.io/ivme.html .
  Adaptive maintenance is not novel by itself; future comparison target.

Source-model scouting only, not full theorem/benchmark reproduction or
patent search. No new mathematical priority, no general GIO transfer,
no general ASET verifier, no Rust product claim.

## 6. Evidence and next gates

Independent full combinations/reachability/coverage oracle from #911;
independent global old/new contingency scan; exhaustive transitions
from all legal three-owner states across five supports/absence choices,
including illegal targets; 600 mixed seeded batches, rejection and
retry, zero-net churn, split/merge, coordinate reuse, exact internal
index reconstruction, invalid/no-op and 20,000-owner uint64 overflow
control plus isolated background. Work bounds asserted on every
successful small differential.

Same count-output benchmark on four legal synthetic traces: dense
12-owner class, two 8-owner classes, dense 20,000-owner class, and
8 hot owners plus 8,192 isolated owners. Global scan comparator
rebuilds final disjointness and old/new contingency; local factorized
engine maintains indices; Lifetime enumeration adapted to count rows
on small cases only (does not need disjointness check on legal trace).
Large explicit runs deliberately not attempted; no invented timings.
Same complete count-row sequence digest across setup and updates.
One warmup, three rotated timing rounds, separate whole-trace
tracemalloc run, p50/p95 update, setup including digest, raw rows and
local work ledger. Traced Python allocations not RSS. Synthetic legal
trace only; global comparator not state-of-art F-IVM implementation.
No timing gate. Full Research/INDEX/specialist exact head + independent
scientific review required. No merge.

Next APP-GIO-02B.2: bounded-size components of DISTINCT support types
with overlap. For type multiplicity vector x, a motif can be counted
with product of C(n_g,x_g) iff its occupied type graph is connected
and coordinate coverage sum >=2; sum over admissible x with sum=k.
For common old/new motifs use old/new support-pair cells and test both
projected predicates. Need bound on component size, affected-component
discovery in both views, and explicit refusal before any mutation.
Do not assume joint contingency components remain small just because
old and new components do: cross-time movements can connect many
components. Investigate sparse local transition accounting instead.
Then weighted GF5/sign constraints, factorized vs identity mode and
external same-output comparator. No production default before evidence.
