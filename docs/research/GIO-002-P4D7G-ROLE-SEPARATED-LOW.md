# GIO-002 P4D.7g — role-separated suppression and uniform LOW tradeoff

Proof candidate, strict child of #961 exact f32d0a5b9f6d2f317f89cf7412c3dac5575b6b35 (3/3 exact-head CI SUCCESS). Original ZIP16865784304 SHA256 7b37c6dacd3662f19fe77e7235e67aa3457da865517c56aa951ed8ab11347011, member 2d570d7b0460ebf97333ce4a759b7386f993e68dd58244d200269c00738c1028, CRC verified; all 116 saturation receipts independently checked on original #959/#956 literal data. No all-regime theorem, independent scientific acceptance or merge.

## 1. Separate true deletion from residual suppression

Original FULL LOW of #799 only. Freeze b and all original #799 constants, FULL heavy and FULL high-conflict masks. Write A=I minus actual deletion Z, C for its standard paired core. The BBo construction uses residual three-paths in C but anchor projections in A (not necessarily C). We may further suppress a set W of core owners from residuals ONLY: R=C minus W, leaving A unchanged. With |W|<=beta r^4, beta=1/16, |Z|<=rho_cap r^4, the original mass calculation gives |R|>[7/8-rho_cap-2J0/(K+1)-beta]r^4>r^4/2. Hence the same W3(R)>w r^6 holds, with degree <=Tr and conflict degree <=K. All selector, coordinate-return and mixed FULL-A/CORE-R book estimates use only these properties and upper bounds monotone under restriction of residuals. The original FULL endpoint masks are unchanged. Only true Z damages the available anchor projections, and W contributes NOTHING to that deletion term. This is the decoupling missing in #961. It does NOT mean BBo avoids W altogether.

## 2. Saturation and explicit uniform parameters

Let u>=1 be integer, gamma=w/16, target t0=ceil(gamma r^6), ell=ceil(6(gamma+1)/beta), L1=ell r^2 and L2=ceil(r^2/u). Run #961 joint extraction on actual D6_C. If success, use this family, ranks1<=ell r^2, ranks2/3<=L2, rank4<=max(18,Tr) and ranks5/6<=1. If shortfall, let W be the saturated owners. |W|<=6(t0-1)/L1<=beta r^4. The #961 spectral cover on R implies

|D6_R| <= Lambda_1 u^2 r^6,
Lambda_1 = c_K^(-1)[2(gamma+1)+n T^2(36*5ell+48*(5ell)^2)], c_K=1/[65536(K+1)^6].

Apply #960 moment and filter calculations with Lambda=Lambda_1 u^2 to residual R, anchors A, NOT to A minus W. In particular E tr A_G^6 <=(3/128)|D6_R|+36(Tr)^2 n r^4. This uses paired core R and the original #799 selector; no substitution of arbitrary induced incidence geometry. The projection damage term is q3 sqrt(12b^2 rho L6) r^6 for true deletion only. For any further true Z1, freeze W and the FULL masks; R changes to R minus Z1, A changes to A minus Z1. The #960 bound on D6_R remains monotone. All three GOOD filters (common-neighbor, all-anchor degree, FULL pencil) are fixed using the initial A,R, so the resulting BBo GOOD family is resilient up to the remaining true deletion budget rho(u) r^4 minus |Z|. P4C balances rank one at target t0 using this resilience when |Z|<=rho(u)r^4/2. The final extracted family is NOT claimed itself resilient.

No circular choice of beta versus rho(u): beta is suppression only, rho(u) concerns true deletion only. We allow u to grow with r by tracking every constant in #960 explicitly rather than invoking a fixed-Lambda asymptotic result with a varying parameter.

## 3. Uniform coefficient envelope

Let the reference ledger be #960 evaluated at Lambda_1 (u=1), with suffix *. Direct exact ceiling inequalities give L6(u)<=L6_* u^2, L4(u)<=L4_* u, E(u)<=E_* u, D_book(u)<=D_book_* ceil(sqrt(u))<=2D_book_* sqrt(u), rho(u)>=rho_*/u^2. Consequently r0(u)<=256 r0_* u^4. The filter thresholds satisfy h(u)<=h_* u, a(u)<=a_* u^2, H(u)<=H_* u^2. These bounds are uniform in u; the starred constants depend on b and fixed external theorem constants only. All errors, including the mixed-book term, satisfy their original inequalities once r>=r0(u).

The exact #952 pair-role estimate MUST be expanded before substituting u:

Delta2 <= 2Ra +96 max(1,D)+8DH^2+8H^2 a+32(K+1)^2+16RHa,

where here R=max(s,t), D<=Tr (this R is not the residual owner set). Thus Delta2=O_b(r u^4+u^6), not O_b(r u^6). Rank3<=max(1,a,2Rh,1152 max(1,D)+192R)=O_b(r u+u^2), and rank4<=max(18,3(s+1),3(t+1),h)=O_b(r+u). Rank1<=O_b(u^2 r^2) from the true deletion budget. In the D6 success branch rank1 O_b(r^2), ranks2/3 O(1+r^2/u), rank4 O_b(r).

Choose u=floor(r^(1/5)) (exact integer fifth root). Then r>= (256 r0_*)^5 is sufficient for r>=r0(u), and |Z|<= (rho_*/2) r^(18/5) suffices for |Z|<=rho(u) r^4/2. Since u^2<=r, the BBo pair bound is O_b(r u^4). Balancing r^2/u with r u^4 gives u=r^(1/5). In either branch there exists a genuine family of exactly t0=Theta_b(r^6) distinct sixsets with the JOINT uniform bounds

Delta1=O_b(r^(12/5)), Delta2,3=O_b(r^(9/5)), Delta4=O_b(r), Delta5,6<=1.

In the BBo branch separately Delta3=O_b(r^(6/5)). This is an all-original-LOW result with the weaker first-rank cap and a selectable-family true predeletion allowance of order r^(18/5). It is not the #956 wider low-mass sparse regime, nor a uniform quadratic first-rank theorem. If instead u is any fixed integer, the first-rank cap is O_b,u(r^2), the D6 second-rank cap is ceil(r^2/u), and the fallback has ranks2..4 O_b,u(r). This is a fixed tolerance tradeoff, not little-o with a uniform first-rank constant.

## 4. Uniform original-LOW sparse palette cover (weaker box restriction)

For each selected genuine D6 or produced aligned BBo choose one positive forbidden GF5 51-pattern tuple as in #934/#961, lift one edge per original support to the palette vertices. The average degree is Theta_b(r^2); Delta_j(lift)<=Delta_j(original) for j>=2. Valid assignments are independent transversals, not conversely. With tau=r^(-1/12), epsilon=r^(-1/60), the normalized co-degree ratios Delta_j/(d tau^(j-1)) for j=2..6 are O_b(r^(-7/60)), O_b(r^(-1/30)), O_b(r^(-3/4)), O_b(r^(-5/3)), O_b(r^(-19/12)), respectively. Thus the Saxton--Thomason condition used in #953/#961 holds for sufficiently large r: delta=o(epsilon). The theorem yields a cover of valid assignments by list boxes with log count O_b(r^(47/12) log^2 r)=o(N) and at most epsilon times the selected edges contained in each box. Each nonempty box restricts at least Omega_b(r^(18/5)) distinct columns: each excluded selected edge must meet a restricted column and Delta1=O_b(r^(12/5)). In the D6 success branch the restriction is Omega_b(N). DO NOT infer a uniform linear restriction in the BBo branch, or that the log count is smaller than the weaker box deficit; #934 independent entropy bound remains valid separately. This establishes existence only; no explicit asymptotic container generation, improved ASET exponent, global all-regime theorem or scientific acceptance.

## 5. Executable gates

29 frozen CORE/sparse profiles and all 116 #961 saturation receipts. Producer filters parent BBo by unique repeated source point/line roles, independent verifier reconstructs proper 3paths and FULL projection separately for initial, role-suppressed, strict true deletion and one further real deletion scopes. 7199 relaxed BBo versus 4512 strict, gain 2687 across 40 profiles; 49 shortfalls give 5700 vs 3061, gain in 39. Totals across separate profiles, not one globally disjoint family. No claim these finite W satisfy the asymptotic beta cap; they test role distinction only. Nine exact rational ledgers for b=1,2,3 and u=1,8,64, alternate external parameters, integer fifth-root checks and mutations. All 86 parent tests preserved. Numeric external theorem thresholds are not qualified.

Next: recover the quadratic first-rank cap without losing the subquadratic second-rank bound, by weighted anchor load control or direct BBo rank-one truncation in the role-separated residual; independently handle the moderate original HEAVY gap. Preserve #961 and #960 conditional stronger profiles.
