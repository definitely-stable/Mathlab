# Frontier 2026 C2-D6-book-energy — compatible arc joins and expanded LOW range

**Status:** RESEARCH_INPUT / EXACT_COMPATIBILITY_LEDGER / CONDITIONAL_EXTENDED_LOW. Parent #864 at c2fae069b22b3c932209224c7e426f15c565cee4; at branch creation #864 INDEX SUCCESS, Research pending. All earlier 19 workflows successful. Related #791, #793, #794, #795. No main/GIO proof change, external proof reproduction, Lean or ASET exponent.

## 1. Exact typed compatibility in the actual D6 model

Use the original named flags, fixed separately pair-injective typed labels, actual physical graph, and historical D6 inverse. For a finite family F of genuine D6 sixsets, use the distinct directed arcs of its cycles, as in C2-D6-general. Let A_l(u,v) be the actual set of arc tuples, P_l its cardinality. All arcs have separately distinct first and second symbols; the endpoints are fixed and have different symbols on each axis. For an arc a, let I(a) be the set of typed interior symbols (axis,coordinate), of size 2(l-1).

Two arcs a in A_l(u,v), b in A_(6-l)(u,v) form a proper physical C6 exactly when I(a) and I(b) are disjoint. Indeed each arc separately excludes the endpoint symbols from its interior, and the concatenation of a with reversed b then has six distinct symbols separately on both axes. All six owners are distinct: repeated owner would require a repeated unordered pair of first symbols, impossible in the rainbow cycle. The actual source inverse identifies a genuine historical D6. Conversely any such cycle split has disjoint interiors. No independence or approximation.

Define K_l(u,v) as number of compatible ordered arc pairs. Build the inclusion index
    J_b(S)=#{b in A_(6-l)(u,v): S subset I(b)}.
Then the exact number of complements for a is
    k(a)=sum_(S subset I(a)) (-1)^|S| J_b(S).
This is ordinary inclusion-exclusion: each b contributes (1-1)^|I(a) intersect I(b)|. A sparse index only needs subsets of I(b); absent entries are zero. Query the shorter arc first if desired, without changing K_l. The maximum number of index subsets per arc is 2^8 (length 5); lengths 2/4 require at most 2^6, length 3 at most 2^4. This is a finite reference algorithm, not a measured runtime improvement. K_l<=P_l P_(6-l).

Important distinction: if F is an arbitrary selected subfamily, compatible joins can reconstruct genuine D6 outside F. Let U_l(u,v) count only split pairs of cycles actually in F. U_l<=K_l; summing U_l over ordered endpoints gives exactly 12|F| for each l (six starting vertices, two directions). If F is the entire genuine D6 census on the available IDs, every compatible join belongs to F and U_l=K_l for all books. For an arbitrary subfamily we do NOT assert equality or 12|F| for the compatible join sum.

For any frozen bad-book set from C2-D6-general, dropping cycles with those books gives
    loss <= sum_(l=2..5) floor( sum_bad K_l/2 )
         <= sum_(l=2..5) floor( sum_bad P_l P_(6-l)/2 ).
A cycle using a bad book contributes both directions, because sizes and caps are reversal invariant. Replacing K by U gives a still tighter bound; exact union loss is measured separately. No bound claims the loss is uniformly small. This improves the loss certificate and distinguishes false arc pairings from real but unselected cycles.

## 2. Expanded LOW: parameterize the inherited moment proof by D6 mass

Read [balanced GQ proof](../GIO-003-GENERALIZED-INCIDENCE.md), sections 3,5–8, and its exact `balanced_ledger`. Use fixed balance b, inherited threshold T, conflict cap K and all their original constants, not any assumed numerical graph theorem constant. The following is conditional on the correctness of that inherited proof and the C2-anchor/mixed arguments. Do not extrapolate it to ordinary HEAVY. Freeze maps and the full physical HEAVY/LOW decision as before.

Replace the small-D6 premise by
    D6_A <= X r^6, X>=1,
where X is an arbitrary real bound; the implementation uses exact rational X. Keep all other LOW hypotheses and impose |Z|<=rho_b r^4/X. Here rho_b is the original positive rational deletion radius. In particular |Z|<=rho_cap r^4, so the same dense paired CORE exists; all owner and conflict caps and W3>w r^6 are unchanged. In section 5 the only change in the selected closed-six-walk estimate is (3/128)D6_A:
    E tr A_G^6 <= ((3/128)X+36 n T²) r^6 <= L6 X r^6.
Using the same selector and trace inequalities gives
    ||P3||_F² <= q3² L6 X r^6,
    ||P2||_F² <= q2² sqrt(n L6 X) r^5,
    tr A_C^4 <= L4 sqrt(X) r^5.
Here P_i are the inherited proper-walk endpoint matrices, NOT the selected D6 arc books in section 1. L4 remains the original integer constant because X>=1. The coordinate-return bound is unchanged.

The four error terms of the inherited LOW proof now satisfy
    improper <= I0 r^5,
    original bad endpoints <= E sqrt(X) r^(11/2),
    deleted anchors <= q3 sqrt(12 b² L6 X |Z|) r^4,
    inner four blockers <= D X^(1/4) r^(47/8).
The deleted-anchor expression follows directly from the mask size 12 b² r² |Z| and the P3 norm; no reuse of rho without the X factor. The inner-book second moments themselves do not depend on D6; only the last Cauchy completion uses tr A_C^4, hence the factor X^(1/4). All symbols I0,E,D,L6,L4 are the original ledger constants. With err=w/8, sufficient exact conditions are
    I0 <= err r,
    E² X <= err² r,
    D^8 X² <= err^8 r,
    12 b² q3² L6 X |Z| <= err² r^4,
    r>=2^32, |Z|<=rho_cap r^4.
Then each error is at most err r^6, yielding >= (w/2)r^6 directed surviving aligned paths and >= (w/4)r^6 distinct produced BBo sixsets. This explicitly does NOT require D6_A<delta_b r^6. All quantifiers retain actual GQ and original source deletion, no new geometry or coefficients.

## 3. Endpoint pruning, mixed degrees and containers in the expanded range

By C2-anchor, E_BBo>=w r^6/4 and the inherited moment bound above imply at least
    a r^6/X distinct occupied endpoint pairs,
    a=w²/(16 q3² L6)>0.
Select one original motif per pair. By C2-mixed, S_P+S_L<=C_* r^4 with C_*=4n+2J0. Choose H>=1 integer with H+1>=2 b² C_* X/a (e.g. H=ceil of this positive quantity). At most st(S_P+S_L)/(H+1)<=a r^6/(2X) selected endpoints are bad, so at least a r^6/(2X) remain. If desired truncate to ceil(a r^6/(2X)) original sixsets. For X fixed all these constants can be fixed before geometry; for a variable upper bound X(r) the threshold H(r)=O(X(r)) is allowed and the stated loss holds pointwise.

All C2-mixed degree bounds remain exact with this H. In particular
    M11=O_b(r+X²), M22=O_b(1);
    Delta_j=O_b(r², r+X², r, 1, 1, 1)_j
using the inherited fixed T,K. For X<=C r^eta, 0<=eta<1/2 and fixed C, M11=O(r). The sufficient error conditions eventually hold uniformly with |Z|<=rho_b r^4/X (the inner bound requires 2eta<1). We have a genuine family of size Omega(r^(6-eta)); for eta=0 the full previous Theta(r^6) conclusion holds for **any fixed upper bound on normalized D6**, not only the original small constant. For eta>0 there is a weaker density conclusion, not the original full-density theorem.

Use the inherited conditional Campos–Samotij Theorem C gate (LIT-368, no fresh verification or proof reproduction in this slice). Choose u=floor(r^(2/5)). For a nonempty selected family of size >= a r^6/(2X), each ratio N Delta_j u^(j-1)/e is O_b(X), since the degree exponents (2,1,1,0,0,0) suffice at u scale. Thus B=O_b(X), tau=1152B/u=O_b(X r^(-2/5)). For X<=C r^eta with 0<=eta<2/5, tau<1 eventually. The resulting one-step structural BBo-free cover has
    omission >= Omega_b(r^4/X),
    log count <= O_b(X r^(18/5) log r).
For eta=0 the shrink is a fixed positive fraction and log count O(r^(18/5) log r). For 0<eta<2/5 the log count is o(r^4), but omission is NOT a fixed fraction. If eta<1/5 the count logarithm is even o(the guaranteed omission lower scale). The statements do not cover the critical boundary eta=2/5 or imply a universal container theorem. The exact numerical gate checks tau<1, independent of any asymptotic assertion.

## 4. Remaining work and evidence

This is a genuine relaxation of the LOW case premise, not a proof of the required uniform D6 good-book mass. Ordinary HEAVY, unbounded normalized D6 beyond this range, and actual coefficient-dependent collisions remain open. No external theorem is newly imported or claimed independently checked. Next steps: (i) use compatible arc ledger with existing Gram estimates for high normalized D6; (ii) in parallel lift the accepted structural/independent-coefficient packing to conflict-aware selection, with a precise conflict model and no assumed dependent coefficient success.

Reference module `research/frontier_c2_book_energy.py`: inclusion-exclusion exact compatible book join, source-ID membership and literal full-census check, improved loss; exact rational expanded LOW error/retention ledgers, integer codegree and inherited container input gate. Independent tests compare brute typed disjointness and explicit joined source cycles, verify arbitrary selected-subfamily versus full census, check algebraic inequalities and failure cases with hypothetical external constants only. Hosted exact-head CI and independent review remain mandatory.
