# GIO-002 P4D.7e — cross-block projection amplification and bounded-CORE LOW extension

Proof candidate, strict child of #959 exact HEAD 337ba1a698dc074cd13a0afda311dd83a046e851 (3/3 exact-head CI SUCCESS). Original #959 artifact 16810664227 ZIP SHA256 a3e4233779f059671d15de207593c0b26047529f60107287e37db811f1e56b42, JSON member SHA256 5b4e6e38f0e18a1d8766ed436197543d0323a29bbd0bea3905117856cc87f78e, CRC verified; #956 artifact 16793923592 likewise rehashed. Local independent opposite-3path reconstruction matched all 29 D6 censuses and adjacent marginals. No general rank-two theorem or new ASET exponent.

## 1. Turn multiplicity into distinct actual FULL projections

Use any owner-disjoint factor-matching block collection as in #959. Each selected source flag is in exactly one block; within a block each point/line occurs at most once. Let U be the union of selected flags, M=|U|, P(p), L(l) their factor degrees (also block reuse). Write I_cross for the weighted FULL cross-block incidence from #959. It counts exactly ordered pairs of selected flags L=(q,l), R=(p,r) from different blocks with (p,l) a FULL flag. The middle flag is determined, not an additional arbitrary choice. Indeed each block containing p specifies its unique selected flag at p, and dually for l. This equality is a bijection even when the middle flag itself belongs to U.

Degenerate pairs with q=p or l=r number EXACTLY E_P+E_L-2M: distinct flags sharing a factor must be in different blocks, every ordered such pair is a cross incidence (middle equals one outer flag), and the two types cannot overlap. This is O_b(rM). For nondegenerate pairs, q cannot be incident to r: otherwise q,p would lie on two distinct lines l,r, violating partial linearity. Thus q--l--p--r is the unique FULL GQ projection of nonincident (q,r). The two outer flags, their order, and the middle flag are forced by (q,r); different ordered cross pairs give different nonincident pairs and distinct anchor triples. In particular NO multiplicity remains in this map.

Exclude typed blockers f(q) intersect f(p) or g(l) intersect g(r). For every unordered collinear conflicting pair {p,q}, the line l is unique, there are two orders and at most t choices of r through p other than l. Hence point-side blocker mass <=2t e_col,P(f); line-side <=2s e_col,L(g). Their union costs <=2 max(s,t)e(J)=O_b(r^5), regardless of selection. The remaining count of proper cross projections is at least

C_proj >= I_cross - E_P - E_L + 2M - 2t e_col,P(f) - 2s e_col,L(g).

In the macroscopic block regime of #959 (D=O_b(r^(13/11)), Omega_b(r^6) block cycles), M=Omega_b(r^(40/11)), I_cross=Theta_b(M^2/r^2)>=Omega_b(r^(58/11)). Here rM=o(M^2/r^2) and r^5=o(M^2/r^2); therefore C_proj=Theta_b(M^2/r^2), not merely a weighted count. The middle flag multiplicity is <=st (choose another point on l and another line through p), giving Omega_b(M^2/r^4) distinct middle flags, at least Omega_b(r^(36/11)). If only middle flags can be deleted while U is retained, each deletion costs <=st projections. For arbitrary further original-owner deletion each flag belongs to exactly 3st FULL projections in the three roles combined, so |Z| deletions cost <=3st|Z|. Thus a sufficiently small constant times M^2/r^4 deletions preserves a constant fraction of the clean cross projections; this does NOT yield the full Theta_b(r^4) deletion budget at the minimal M scale. The statement concerns projections, not guaranteed BBo or fresh owners outside U.

## 2. Exact join to residual paths and the scale barrier

Use FULL available A containing U and a paired residual graph C subset A containing the chosen blocks. For each clean projection retain it if its middle anchor is in A. The endpoints have labels f(q)={a,b}, g(r)={x,y}; its two closure diagonal pairs are ((a,x),(b,y)) and ((a,y),(b,x)). Join with proper 3paths in C on these endpoint pairs; discard paths with ANY point coordinate in f(p) or line coordinate in g(l), and require six distinct original flags. By the accepted FULL projection/source inverse (#799), every surviving path gives a genuine produced BBo with those anchors; the reverse orientation is counted only once. Conversely all produced BBo whose two outer anchors are selected in different blocks are recovered exactly. Each BBo has a unique anchor triple and exactly two reverse directed paths. No arbitrary path is called a BBo merely because its endpoint labels match.

Let P_uv be the proper 3path count on unordered endpoint pairs and S3=sum P_uv^2. For C_av available proper cross projections, the two diagonal pairs per projection are disjoint across projections by typed injectivity. Their total raw path count R_cross therefore satisfies

BBo_cross <= R_cross <= sqrt(2 C_av S3).

This is also a negative result: whenever S3=O_b(r^6) (e.g. the bounded-CORE LOW extension below), and M=o(r^4), #959 gives C_av<=I_cross<=O_b(M^2/r^2+r^(3/2)M)=o(r^6), so BBo_cross=o(r^6). In the macroscopic-block range M>=Omega_b(r^(40/11)), the mean dominates the spectral error and BBo_cross=O_b(r^2 M); at M=O_b(r^(40/11)) this is O_b(r^(62/11)). A direct Omega(r^6) BBo extraction using these cross projections in a bounded-moment CORE requires M=Omega(r^4). Large supply of projections alone is not enough; path demand and inner blockers matter. Conversely if R_cross>=theta r^6 for fixed theta>0 in that same LOW CORE, the inherited mixed-book inner-blocker estimate O_b,Lambda(r^(47/8))=o(r^6) (directed bound also bounds unordered paths) leaves Omega(r^6) true cross BBo. This last assertion is conditional on raw path mass; it is not obtained from #959 spectral incidence alone.

## 3. Broaden BBo-producing LOW to any fixed bounded D6_CORE count

Fix b, Lambda>0 and original FULL LOW test of #799, before geometry and coefficients. Keep its original constants T,K,w, and original fixed heavy/conflict masks. For some initial predeletion Z0, let A0=I minus Z0 and C0 the usual paired CORE. Assume only

|D6_{C0}| <= Lambda r^6,

where D6_C0 means actual source D6 with all six owners in C0. We do NOT assume D6_A0<delta_b r^6, nor even a bound on D6_A0. The selector G of #799 uses only C, hence each simple C6 it produces lifts into D6_C, not just D6_A. The coherent bit probability 1/1024 is unchanged; priority filtering only decreases it. Thus the closed-six-walk estimate used in #799 becomes

E tr A_G^6 <= (3/128)|D6_C|+36(Tr)^2 W_C
             <= [3 Lambda/128 +36nT^2]r^6.

All subsequent appearances of the small-D6 premise in the LOW proof are via L6. Replace L6 by L6_Lambda=max(L6_original,ceil(3 Lambda/128)+36nT^2), replace L4=q2^2 ceil(sqrt(n L6_Lambda))+Q0 T, E=q3 ceil(sqrt(E0 L6_Lambda)), D_book=4 ceil(sqrt(BK T L4)). In the original #799 notation keep the same epsilon=w/8 and choose

rho_Lambda=min(rho_original,epsilon^2/(12 b^2 q3^2 L6_Lambda)),
r0_Lambda=max(r0_original,ceil(3TQ0/epsilon),ceil((E/epsilon)^2),ceil((D_book/epsilon)^8)).

All parameters are positive and fixed independently of r. Core mass, coordinate-return, unique FULL projection, and mixed books are unchanged; the four error budgets (improper, original endpoint labels, deleted projection anchors, inner blockers) are each <=epsilon r^6. Therefore every permitted deletion with |Z|<=rho_Lambda r^4 and the CORE count bound gives >=w r^6/4 distinct actual produced BBo, with residuals in C and anchors in A. No extra assumption about D6_A is used. This is a new bounded-CORE extension of that specific LOW argument, not the larger #956 sparse branch (which has D=O(r^(13/11))), nor a claim about arbitrary high-degree cores.

If |Z0|<=rho_Lambda r^4/2, then all further deletions within the remaining budget preserve the CORE count bound by monotonicity and the SAME frozen FULL masks. Use the #951/#952 fixed GOOD filters with new constants: B=T q2^2 ceil(sqrt(n L6_Lambda)), A=q3^2 L6_Lambda, F=b^2(4n+2J0)A; freeze h=ceil(16 B/w), a=ceil(16 A/w), H=ceil(256 F/w^2). Each of the common-neighbor, all-anchor triple, and FULL pencil filters costs <=w r^6/16. Their fixed union leaves >=w r^6/16 BBo under every remaining permitted deletion. P4C rank-one cap extraction and #952 role caps now give a single family of size ceil(w r^6/16) with

Delta1=O_b,Lambda(r^2), Delta2,3,4=O_b,Lambda(r), Delta5,6<=1.

The final extracted family is NOT claimed resilient. The whole fixed GOOD family is. The signed-palette lift #953 and its original Saxton–Thomason qualification then apply with the updated fixed constants, giving the same log container count O_b,Lambda(r^(15/4) log^2 r), sparse boxes and linear number of restricted columns. This is conditional on original FULL LOW and the bounded CORE count. It neither claims uniform Delta2 nor requires the cross-block extraction above. It isolates the remaining obstruction inside original LOW to CORE D6 counts not bounded by a fixed Lambda*r^6 along a sequence. For each fixed Lambda the deletion radius and threshold may change: no uniformity as Lambda grows with r.

## 4. Executable gates and finite results

29 frozen profiles from #959 with #956 literal source graphs. Producer indexes selected outer anchors at each FULL middle flag; verifier independently enumerates ordered cross-owner pairs, checks the unique FULL projection, exact degeneracy energy identity, typed blockers, all three anchor role loads and deletion capacity, proper path joins, actual parent BBo membership, rank profiles and Cauchy bound. Two availability scopes: (i) original parent A with anchors allowed outside the active residual and (ii) A minus CORE owners removed in the #956 profile; not a new asymptotic deletion experiment. Independent local audit gives 6628 cross occurrences, 2758 degenerate, 2513 typed, 1357 distinct clean projections, 1271 available, 1252 strict available, 4339 raw paths, 86 available projections with zero paths, 695 available projections with at least one BBo, 1105 BBo, 1093 strict BBo, 817 distinct middle flags per-profile summed (740 available), max rank profile across cases (18,10,5,3,1,1). Totals across separate profiles, not one globally disjoint family. Nine exact rational ledgers b=1,2,3 and Lambda=1,8,64, alternate external parameters and large-Lambda exercise; conservative formal thresholds only. All previous gates preserved, no numeric external qualification or independent scientific acceptance.

Next: broaden dense/sparse dichotomy to the original LOW with unbounded CORE D6 counts; exploit actual proper-path mass rather than projection supply alone. In particular investigate a monotone deletion/selection tradeoff for high adjacent root loads and quantitative moment certificates on the residual. Global Delta2, uniform container theorem and ASET exponent remain open.
