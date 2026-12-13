# GIO-002 P4D.3 — D6 retained-path moments and balanced SUPERHEAVY transfer

Proof candidate; strict child of #943 at 5b808e5eff7f87b648291bbe6af8196920ed4b3e (all three exact-head CI SUCCESS). Actual D6 only in the new transfer, with the original BBo and LOW results frozen. No scientific acceptance, unconditional joint codegree theorem, or new ASET exponent.

## 1. D6 tail mass: exact and conditional bounds

Fix an actual physical graph carrying the D6 cycles. For unordered endpoints u,v differing in both typed coordinates, let c_uv be their common-neighbor count, K_uv the number of distinct occurring retained four-owner contexts with those endpoints, I_uv the total number of D6 completions of those contexts, and W4_uv=(A^4)_uv the number of unrestricted four-walks (choose the fixed orientation u<v). P4D.2 proves the unique retained rainbow path and filtered common-neighbor completion. Thus K_uv<=W4_uv, I_uv<=c_uv K_uv, and sum_uv I_uv=6|D6|. Each bad D6 has at least one context with c_uv>h. In particular

bad_D6(h) <= sum_{c_uv>h} I_uv <= R_h := sum_{c_uv>h} c_uv W4_uv.

Put E3=sum_{c_uv>0} c_uv^3 and E4=sum_{c_uv>0} W4_uv^2 on these unordered off-coordinate pairs. Cauchy-Schwarz, with integral c_uv>=h+1, gives

R_h^2 <= (sum_{c>h} c^2)(sum_{c>h} W4^2) <= E3 E4/(h+1).

E4<=tr(A^8)/2 (only a subset of unordered off-diagonal entries is included). The corresponding criterion is conditional: if |D6|>=a r^6 and E3 E4=O_b(r^12), a sufficiently large constant h removes at most half the motifs. No such eighth-moment product bound follows from the accepted general GQ theorem; a crude LOW estimate using D and trace6 is insufficient and the existing moment budget is only qualified in the BBo-producing LOW branch. The abstract graph K_{3,m} has m(m-1)(m-2) simple C6, each having three omissions with c=m. Thus raw tail filtering may remove every cycle even when the cycle count is large. This graph is not asserted realizable by admissible GQ labels. The D6-rich branch remains open.

## 2. Proportional thinning lemma (independent of GQ and external constants)

For a finite simple 6-uniform family H of M edges and integer 1<=T<=M/2, let J be a nonempty set of ranks among 1..4 and q=|J|. Let D_j be the original max rank-j codegree. There exists exactly T edges with simultaneous caps

L_j=max(1,ceil(2q binom(6,j) T D_j/M)).

Proof: scan distinct edges once, adding whenever every constrained subset is below its cap. If maximal shortfall has m<T, the number of saturated j-subsets is <=binom(6,j)m/L_j. Every unselected edge meets some saturated subset by containment. The number of unselected edges is at most sum_j binom(6,j)m D_j/L_j <= M m/(2T)<M/2. Since m<T<=M/2, this contradicts M-m>M/2. This is a deterministic explicit-family thinning, not a scalable implicit cycle finder. No randomness, concentration, or logarithmic loss. The argument does not assume vertex-deletion resilience and is distinct from P4D.1's deletion-cover lemma.

## 3. Published graph theorem and normalized bounds

External input: R. Morris and D. Saxton, The number of C_{2l}-free graphs, Advances in Mathematics 298 (2016), 534–580, Theorem 1.5; arXiv:1309.2927v3, p.4, https://arxiv.org/abs/1309.2927. The actual statement specializes at l=3 as follows: for constants C_MS,delta_MS>0,k0>=1, a simple graph with v vertices and m=k v^(4/3) edges, k>=k0, has a family of at least delta_MS k^6 v^2 distinct C6 with physical EDGE codegrees of rank j<=5 bounded by C_MS k^(6-j-(j-1)/2) v^(2/3). This is a theorem for ordinary simple graphs, not source owner hypergraphs and not all cycles. Constants existential. In particular the ratio of this bound to the family size is <=(C_MS/delta_MS)/(m k^((3/2)(j-1))). The exponents and normalization follow by m=k v^(4/3). Do not apply the theorem below its density threshold.

A physical graph with one edge per original owner and every cycle a genuine rainbow D6 has an injective physical-edge to owner map; all cycle families transfer without multiplicity in either edge count or codegree. Without one-edge-per-owner, a factor at most 2^j in rank-j upper bounds would be needed (and cycle source injectivity separately). Our construction enforces one edge per owner explicitly.

## 4. SUPERHEAVY partition transfer — conditional all-order GQ theorem

Fix integer balance b>=1, fixed 0<eta<=1 and fixed H>0. Freeze FULL physical high-corner set Q={x:d_full(x)>H r^(1+eta)} before any deletion. Assume at least r^4/8 distinct physical edges touch Q (SUPERHEAVY mass). For every original deletion |Z|<=rho_b r^4 from accepted #799, repeat its HEAVY owner selection through the coherent cut step, not the subsequent top-neighbor restriction. At least r^4/32 surviving owners touch Q. The accepted J bound and Caro–Wei give >=r^4/[32(1+64 J0)] mutually conflict-independent surviving owners; coherent cuts preserve >=1/4 of them. Pick ONE real edge touching Q per owner, designate a Q endpoint, retain the majority of designated first-symbol bit classes. This gives a simple bipartite F0 with sides U,Y, U subset Q, both coherent typed cuts, m0>=c_b r^4 edges for c_b=1/[256(1+64J0)], and m0<=N<=n_b r^4. All edges have distinct original owners. Every simple C6 is rainbow (gap-two repetitions forbidden by J; odd gaps by coherent typed cuts), hence genuine D6 by accepted source-cycle inverse.

By total FULL degree 4N, |U|<=4n_b r^(3-eta)/H. Both sides use at most a_P a_L<=A0 r^3 physical corners. A SINGLE balanced truncation of Y to |U| could lose too many edges for the desired relative codegrees. Instead partition Y into blocks Y_i of size <=|U|, all but possibly the last of size |U|. Let F_i contain all F0 edges incident to Y_i, and use vertex count v_i=|U|+|Y_i| (isolates permitted). Then sum m_i=m0, v_i<=2|U|, and sum v_i<=|U|+2|Y|<=3A0 r^3. Freeze kappa=c_b/(6A0)>0. Discard blocks with m_i<kappa r v_i: their combined edges are < c_b r^4/2. The remaining blocks retain >=c_b r^4/2 edges and have

k_i=m_i/v_i^(4/3)>=kappa r/v_i^(1/3)=Omega_{b,H}(r^(eta/3)).

For sufficiently large r (threshold depending on b,H,eta and the external k0), each good block qualifies for Morris–Saxton. Its cycle family has M_i>=delta_MS (m_i/v_i)^6>=delta_MS kappa^6 r^6. Freeze alpha=min(1,delta_MS kappa^6/(2n_b)), and T_i=floor(alpha r^2 m_i). Then T_i<=M_i/2; skip zero targets. Apply proportional thinning separately to physical-edge cycle families in the blocks. For j=1..4,

L_ij <= 1+2*4*binom(6,j) alpha r^2 (C_MS/delta_MS) k_i^(-(3/2)(j-1))
     = O_{b,H,eta,MS}(1+r^(2-eta(j-1)/2)).

The union has sum T_i>=alpha c_b r^6/2-O_b(r^3)=Theta_b,H,eta,MS(r^6) edges (upper via alpha r^2 N). Distinct physical edges belong to exactly one block; original owners are injective across F0. Hence any fixed nonempty original-ID subset belongs to at most one block's cycles, so the global Delta_j is at most max_i L_ij. Delta5<=1 by P4C and Delta6<=1. Thus under SUPERHEAVY mass:

|D6'|=Theta(r^6), Delta1=O(r^2), Delta2=O(1+r^(2-eta/2)), Delta3=O(1+r^(2-eta)), Delta4=O(1+r^(2-3eta/2)), Delta5<=1.

All constants are uniform for fixed parameters before the geometry and original deletion. For eta>0 this yields simultaneous subquadratic ranks 2..4; eta>=2/3 gives Delta4=O(r). It is stronger than merely controlling parity class (2,2). This theorem covers the stated mass condition only, not the whole original HEAVY branch at a fixed linear threshold. Ordinary HEAVY may have no polynomial density surplus. It does not show existence of SUPERHEAVY mass, or a single selected family that is resilient under later coefficient-dependent deletions. The case eta=1 is not presumed nonvacuous. The LOW BBo theorem of #943 is complementary, and the D6-rich/moderate HEAVY gap remains. No container or ASET claim.

## 5. Executable gates

Nine exact frozen parent graphs, independent literal D6 cycle reconstruction and filtered-context counts, fourth-walk moments via A^2 split and independent four-step dynamic traversal, exact threshold receipts. Deterministic proportional thinning checked on all 256 subfamilies of eight synthetic sixsets and all legal targets there. Finite source-lift witnesses use coherent cuts seeded from an actual D6, conflict-independent owners, one physical edge per owner and right partitions; they are not numerical tests of SUPERHEAVY or Morris–Saxton constants. Independent bipartite triple-join enumerator checks every block cycle, original membership, conservation, and global codegree transfer. Abstract K_{3,m} negative control and receipt mutations. Standard-library verifier does not import producer/geometry. New all-order statements require independent scientific review; finite tests do not prove them. Next: moderate HEAVY/D6-rich path concentration, then joint LOW rank 2/3 control and only then a common container qualification.
