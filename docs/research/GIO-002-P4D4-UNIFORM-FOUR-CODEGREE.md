# GIO-002 P4D.4 — uniform rank-four balancing by a deletion/density dichotomy

Proof candidate; strict child of #945 at 5b9b9ebfdcd60987e7e9a41a65eaedac4a73accb (all three exact-head CI SUCCESS). External inputs: accepted #799 GQ resilience and Morris–Saxton, The number of C_{2l}-free graphs, Adv. Math. 298 (2016), Theorem 1.5, DOI 10.1016/j.aim.2016.05.001, arXiv:1309.2927. The conclusion below is uniform over actual sufficiently large fixed-balance GQ and admissible fixed maps, not over arbitrary hypergraphs or unrealized orders. No world-priority claim, scientific acceptance, or merge.

## 1. Main statement

Fix integer b>=1. Let r=min(s,t), max(s,t)<=br. Use the actual named six-owner family H_A=D6_A union produced aligned BBo_A, with complete globally injective minimal typed pair maps. Freeze the accepted positive constants rho,delta of #799 before the geometry. For every original pre-deletion Z with |Z|<=rho r^4/16, there exists a subfamily H' of H_A such that

|H'|=Theta_b(r^6), Delta1=O_b(r^2), Delta4=O_b(r^(7/5)), Delta5<=1, Delta6<=1.

Constants may depend on the fixed external graph theorems. No extra assumption of SUPERHEAVY mass. Delta2 and Delta3 are only O_b(r^2) uniformly. The subfamily may depend on Z; no simultaneous robustness of a single extracted family under future deletions.

## 2. Threshold and low-mass branch

Let N<=n_b r^4, physical corners <=A0 r^3 and source conflict edges <=J0 r^4 be the accepted #799 envelopes. Fix eta in (0,1], eventually 2/5. In FULL (before Z), set Q={u:d_full(u)>r^(1+eta)} and let E_Q be the distinct physical edges touching Q. Freeze lambda=rho/4. The threshold is chosen before observing coefficients.

If |E_Q|<lambda r^4, delete every original owner of an edge in E_Q, both diagonals, in addition to Z. The owner deletion set W has |W|<=|E_Q|, so |Z union W|<=5rho r^4/16. Every remaining physical corner has degree <=r^(1+eta); high corners have zero degree. FULL projection geometry is unchanged; BBo requires all six original owners to survive. The motif family is exactly the original family filtered by these owner IDs (not by physical edges alone).

Use remaining deletion budget B=floor(rho r^4)-|Z union W| and target T=ceil(delta r^6). By #799 every further deletion of <=B vertices leaves >=T motifs. P4C's deterministic degree-cap lemma selects exactly T with Delta1<=ceil(6T/(B+1))=O_b(r^2), since B+1>=11rho r^4/16. For any occurring four-set of syndrome (2,2), #943 bounds its completions by a common-neighbor count <=r^(1+eta); all other strata have bounds <=max(18,3(s+1),3(t+1)). Therefore Delta4<=O_b(r^(1+eta)). Delta5<=1 by #939. This branch does not invoke the LOW moment estimate or require the original LOW/D6-rich distinction; it also covers moderate HEAVY whenever this higher-threshold mass is small.

## 3. High-mass branch with reduced fixed mass

If |E_Q|>=lambda r^4, at least |E_Q|/2 distinct owners touch Q. After Z there are >=a r^4 such surviving owners, where a=lambda/2-rho/16=rho/16>0. The source conflict graph induced on them has at most J0 r^4 edges. Caro–Wei plus Cauchy gives an independent owner set of size >=a^2 r^4/(n_b+2J0). Two coherent typed cuts preserve both physical diagonals of at least one quarter of these owners; pick one actual edge touching Q per owner, designate a Q endpoint, and retain the larger first-symbol bit class of designated endpoints. This leaves a simple bipartite graph F0 with m0>=c r^4, c=a^2/[8(n_b+2J0)], and m0<=n_b r^4. All edges have distinct original owners. Every simple C6 in F0 is a genuine D6 by the accepted conflict-independent coherent-cut argument; no symmetry, random label distribution or duplicate cycle lift is assumed.

Write its sides U subset Q and Y. Total FULL degree 4N implies |U|<=4n_b r^(3-eta). Partition Y into blocks of size |U| (last possibly smaller). With all of U in each block, v_i<=2|U| and sum v_i<=|U|+2|Y|<=3A0 r^3. All original edges belong to exactly one block. Put kappa=c/(6A0), discard blocks with m_i<kappa r v_i. Their combined edge count is <c r^4/2, so good blocks retain >=c r^4/2 edges. Their density parameters satisfy k_i=m_i/v_i^(4/3)>=kappa/(8n_b)^(1/3) r^(eta/3)>=K r^(eta/3), K=kappa/(8n_b).

For sufficiently large r, every good block meets the actual Morris–Saxton threshold k0. Theorem 1.5 at l=3 supplies M_i>=delta_MS k_i^6 v_i^2=delta_MS(m_i/v_i)^6 cycles and normalized physical EDGE codegrees <=(C_MS/delta_MS)/(m_i k_i^(3(j-1)/2)). We do not apply the theorem below k0, or assert numerical constants. Freeze alpha=min(1,delta_MS kappa^6/(2n_b)), and choose T_i=floor(alpha r^2 m_i)<=M_i/2. Skip zero targets. P4D.3 proportional thinning for j=1..4 gives caps

L_ij<=1+8 binom(6,j) alpha r^2 (C_MS/delta_MS) k_i^(-3(j-1)/2)
     =O_b(1+r^(2-eta(j-1)/2)).

Sum targets >=alpha c r^6/2-A0 r^3>=alpha c r^6/4 for sufficiently large r. The upper bound is alpha n_b r^6. Because physical edges have distinct source owners and blocks are edge-disjoint, every nonempty owner subset occurs in at most one block. Thus codegrees of the union are maxima, not sums. In HIGH, simultaneously Delta2=O_b(1+r^(2-eta/2)), Delta3=O_b(1+r^(2-eta)), Delta4=O_b(1+r^(2-3eta/2)), Delta1=O_b(r^2), Delta5<=1. This is #945 with the smaller explicit fixed mass lambda and tighter pre-deletion budget; it does not assume the former 1/8 mass premise.

## 4. Optimize the common exponent

LOW gives exponent 1+eta for rank four; HIGH gives 2-3eta/2. Minimize their maximum over eta in (0,1]. Their intersection is eta=2/5, giving exponent 7/5. Hence the stated theorem holds in both exhaustive branches. At this eta HIGH additionally has Delta2=O_b(r^(9/5)) and Delta3=O_b(r^(8/5)); these are NOT transferred to LOW. This removes the conditional SUPERHEAVY gap for rank four only. No better constant or exponent is claimed optimal. In particular Delta4=o(r^2) alone is insufficient for a joint hypergraph-container condition.

Exact integer threshold can be floor(r^(7/5)), using d^5>r^7 for membership in Q. The formal ledger records rational constants and sufficient integer threshold checks (K^15 r0^2>=k0^15 and alpha c r0^3>=4A0 at eta=2/5); the parent's existential constants are not effective numeric estimates. The upper coefficient for HIGH uses K^(-2(j-1))>=K^(-3(j-1)/2) for 0<K<=1. LOW uses ceil(6T/(B+1))<= (6(delta+1)/(11rho/16)+1) r^2. The count coefficient is min(delta,alpha c/4)>0. No floating approximations enter these identities.

## 5. Executable scope

Nine frozen literal parent graphs, including unequal orders and separate FULL/CORE. For each, construct FULL paired physical edges before masking, freeze integer thresholds, count heavy edges and their original owners exactly. Use a deliberately illustrative finite mass cut ceil(N/2), NOT the asymptotic rho/4. LOW witnesses delete entire named owners, recompute source-first and physical-first families, check literal filtering, physical degree and rank-four bound, and verify capped selection. HIGH witnesses construct conflict-independent owners by minimum-degree removal (Caro–Wei charging), deterministic conditional-expectation coherent cuts, one heavy edge per owner, majority endpoint side, edge-conserving partitions. Independent verifier reconstructs original graphs and uses a bipartite triple join to check actual cycle lifts. Finite high witnesses may contain no cycles: no numerical qualification of MS threshold or asymptotic lower count. Mixed FULL/CORE high witness intentionally restricts eligibility to CORE to preserve parent D6 census; theorem uses A. Exact rational exponent optimization and ledger tests, mutation rejection, no parent edits.

Next: control Delta2/3 in the low-mass branch; investigate smaller rooted pair/triple concentration, and whether a further branch-specific extraction can retain Theta(r^6). Container and coefficient-space consequences remain open.
