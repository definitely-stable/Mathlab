# Frontier 2026 C3-multi-pivot — exact typed cover and GQ posting bound

**Status:** RESEARCH_INPUT / EXACT_TYPED_COVER_THEOREM / FINITE_WORK_LEDGER. Parent #880 exact HEAD de37b16df1129454088887e77055f50dad84122f; prior 43/43 current-head workflows SUCCESS (parent Research 47860813640 and INDEX 47860813733). Related #793, #794, #795, #169/#176. Main last verified f42aa108a2f9e15dadebf5c45fa4923cc435742b. No full W38 witness, asymptotic ASET exponent, external theorem or Lean claim. Independent scientific review and new exact-head hosted CI pending.

## 1. Exact typed triple pivot

Use the #877 exact pair index and prefix invariant: every distinct subset of sizes 0..3 has a distinct sum. New support is distinct, all columns have two nonzero point-type coordinates and two nonzero line-type coordinates, and checksum 4. The singleton pair gate must precede the triple gate. For a triple target t=x+p (new column x plus an old pair p), a collision is equivalent to an old distinct-owner triple with sum t. A common old owner on both sides would cancel to a smaller equality excluded by the pair gate or distinct support. Continue to verify every candidate residual by exact full GF5 key and distinct original IDs; no fingerprint or support equality is a collision certificate.

Write w_P,w_L for the weights of t in its two coordinate types. Both are <=6. In any representation of t as an old triple, every nonzero target coordinate must be covered by at least one of its three columns. If one type has weight 6, its six nonzero incidences across the three columns must be distinct. Therefore at EACH such coordinate a covering column has its literal target coefficient, even if the other type is not saturated. This extends the #877 global weight-12 value posting gate.

If w_A>=4 for either type A, choose ANY four distinct nonzero coordinates R of that type. A representing triple has three supports covering R, so by pigeonhole at least one of the three supports contains two coordinates of R. The union of the six same-type coordinate-pair postings for R is thus an exact pivot cover. Each owner has exactly two coordinates of a type, hence these six lists are disjoint. At weight 6, both coefficients of each such pair are required to match the target, so use pair-and-value postings. The theorem does not require the other two owners to hit a given pair, and does not intersect all four postings (which would incorrectly discard valid triples).

Native policy: find the shortest singleton posting, with value filtering in each saturated type; in each type with >=4 nonzero coordinates choose the four with the shortest such singleton lists (tie by coordinate), sum lengths of their six pair lists, and use the shortest complete cover among singleton and both eligible typed covers. No global optimum over four-subsets is claimed. Empty complete cover proves no old triple. During scanning, skip p's two original owners by the earlier gate, and retain exact distinctness of the remaining pair IDs.

## 2. Typed residual weight

For a candidate old pivot e and type A, define u_A as its support overlap with t in that type and z_A as the number of matching nonzero coefficients. Exactly two nonzero coordinates of e lie in A, so
    wt_A(t-e) = w_A + 2 - u_A - z_A.
An old pair has at most four nonzero coordinates in each type. Reject whenever either typed residual exceeds four. This implies the ordinary total residual bound <=8 but not conversely (e.g. typed weights 6 and 2). The native implementation first retains the old total filter, then applies the typed filter, to count extra typed rejections explicitly. All arithmetic is mod5, and cancellations are included in z_A.

Together these filters only remove impossible representations. The direct baseline and multi-pivot mode choose the same exact answer to every completed query, and induction gives identical greedy decisions with the same priority order. Query mode requires a separately certified old prefix; checks support/pair uniqueness but does not independently establish old triple uniqueness. Construction mode establishes the invariant inductively. UNKNOWN on work exhaustion does not claim a blocked support.

## 3. Geometry-specific counted-work upper bound

For a genuine balanced GQ(s,t) let r=min(s,t), max(s,t)<=b*r for fixed b. There are N=Theta_b(r^4) named flags; point and line label pairs are separately injective. The number of old columns through a fixed same-type coordinate pair is at most K=max(s+1,t+1)=O_b(r): that pair determines at most one original point or line and therefore at most K original flags. Let D bound the maximum old single-coordinate posting length in either type. Pair injectivity and minimal pair-label alphabets imply D<=max((aP-1)(t+1),(aL-1)(s+1))=O_b(r^(5/2)) as in #877. These are bounds even after arbitrary owner deletions, with fixed maps.

For any fixed candidate x and prefix of n old columns:
- High targets: if either typed weight is >=4, at most 6K posting visits for that target (or a shorter singleton cover). There are at most C(n,2) triple targets.
- Low targets: both typed weights <=3. In particular the six point-type incidences of x and the two old columns cannot be mutually distinct (which would yield weight 6). Hence at least one old column shares a point coordinate with x, or the two old columns share a point coordinate. The former accounts for at most 2Dn pairs, the latter at most sum_c C(load_c,2)<=n(D-1) because total point incidences are 2n. Thus there are at most min(C(n,2),3Dn) low targets. Use the singleton fallback with <=D visits each. Early termination only reduces work.

Posting visits per pattern are therefore <=6K*C(n,2)+3nD^2 (a possibly loose upper bound). Including singleton pair gate targets and triple targets gives O(K*n^2+nD^2+n) counted work per tested pattern. With <=51 patterns per original owner, sum over all N attempted owners gives O(K*N^3+D^2*N^2+N^2)=O_b(r^13). By contrast the #877 direct single-coordinate posting upper bound is O(D*N^3+N^2)=O_b(r^(29/2)). This improves a worst-case *counted-work upper estimate*, not a matching lower bound or guaranteed speedup over actual baseline runs. The budget counts one unit per pair gate target, triple target and pivot visit; exact hash lookups, list selection, allocations and bit arithmetic are not identical-cost operations. Native bounded width is fixed; unbounded dimension needs separate bit complexity. Additional same-type postings have O(n) entries, pair dictionary O(n^2) records. Typed alphabet size may grow; sparse map indexing avoids dense d^2*25 tables. No time, RSS, accepted-count or asymptotic ASET bound follows. This is a geometry-specific bound, not a transfer to arbitrary incidence systems.

## 4. Independent finite observations

Independent JS reconstruction of the genuine W32/W33 prime-field geometries with the existing correlated maps, literal exact radix-five integer keys (dimensions <=20), frozen assignments from #874/#875. Use old pairs appended in increasing second-owner order, singleton and selected pair-list tie orders as native. Compared 51 individual queries per prefix, all 153 match #878 masks. Counts below are exact for this finite model, not local execution of committed C++.

| Prefix | Base visits | Multi visits | Base residual lookups | Multi residual lookups | Extra typed rejects | Pair cover targets |
|---|---:|---:|---:|---:|---:|---:|
| W32 n=44 |474526|450587|227843|152683|71514|770|
| W33 n=79 |1236617|780255|211262|135943|74587|81749|
| W33 n=159 |9948489|5951087|1383424|1029527|591906|325444|

All three have identical total triple targets and singleton pair-gate counts in the two modes (see machine card). A shorter complete pivot cover need not have fewer surviving residual lookups on every possible query. Even posting visits on an early-rejected query can increase when the traversal order differs; the pointwise visit bound is for exhaustive scanning of a cover, not early termination comparisons. No measured native wall-time comparison. No W38 coverage extension was performed in this slice.

## 5. Implementation and acceptance

New bounded C++17 native search, independent typed weight and cover helpers and Python adapter; unchanged previous hybrid and independent verifier. Native bounds N<=5265, m<=128, explicit split 2..m-2, two original slots in each type. Original support and distinct ID gates, exact full-key lookup, no palette or checksum weakening. Tests enumerate finite cover patterns and residual identities, compare all 153 decisions and all frozen operation ledgers with baseline and #878, test strict budget stop, reproduce full W33 with both modes and independently verify using #880. Bounded W34/W38 final-prefix queries compare known certified candidates; visits cannot increase for exhaustive successful queries. Committed C++ not locally executed in this turn; exact-head hosted CI is the next execution gate. Independent review remains pending. No main/GIO or canonical literature mutation.

## 6. Next gate

After exact-head CI, stop adding speculative search variants: use the new exact search and #880 independent verifier to attempt a larger genuine W38 prefix under explicit budgets (e.g. 512, then 768/1024, if feasible). Freeze original owner IDs, exact coefficient assignment, geometry/assignment digests and complete verification coverage; record measured wall time and RSS as measurements only. If blocked or budget exhausted, preserve the known verified subset and distinguish it from a full prefix. Consider integrating multi-pivot with the #879 hybrid only after same-priority runtime data justify it. Full W38 and asymptotic extendibility remain OPEN.
