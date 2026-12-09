# Frontier 2026 C3 — exceptional multiplicities, connected flows and historical crosswalk

RESEARCH_INPUT / EXACT_FINITE_SIGNED_MOTIF_WEIGHTS. Strict child of #902
exact HEAD 915ff71348e6462213eea852e65caa521a5f9538; Research 48331189490, INDEX 48331189462,
specialist 48331189669 SUCCESS. Parallel #901 untouched.

## 1. Typed occupancy and connectivity

Old distinct supports, independently certified sum uniqueness through
order three, new distinct typed weight-four support. A literal disjoint
balanced relation has m=2k owners (k=2,3), including new owner. Each
coordinate has total occupancy >=2 since a singleton cannot vanish.
Each type has 2m occurrences and at most m distinct coordinates.
Classify exact multiplicity partitions on left, right and combined
for each type, preserving literal signed owner IDs and palette value.
For k=3 the left/right partitions of six with parts <=3 are 1^6,
21111, 2211, 3111, 222, 321, 33; for k=2: 1111, 211, 22.

In the bipartite graph of owners and coordinates, each connected
component balances signed checksum: 4*(#plus-#minus)=0 mod5.
Since at most three of either sign, actual integer equality follows.
A component not containing new would be a nonempty disjoint old
equal-sum relation of order <=3, contradicting certified uniqueness.
Thus realized trades are connected. In fact for m=4/6 and distinct
supports with no singleton, any component needs >=3 owners (one
impossible, two would have identical supports). Disconnected m=6
would be 3+3, both unbalanced; m=4 cannot disconnect. This is a
coefficient-free exclusion for the entire stated support domain.

If left type saturated, right same type must partition its 2k slots,
and conversely; saturation class symmetric for every realized trade.
If every combined coordinate has occupancy exactly two, typed dual
graph on owners has degree two per type. Let e_A,e_B be same-sign
edge counts, c cross edges. 2e_A+c=2k=2e_B+c; hence e_A=e_B and
left/right profiles coincide: 2^{e_A}1^{2k-2e_A}. Saturation iff
e_A=0. This explains how degree-two motifs can be E: degree two is
combined occupancy, not same as left saturation.

## 2. General signed nonzero GF5 flow count

For fixed m literal supports and balanced signs sigma_i, use one
signed variable y_{ic}=sigma_i*x_{ic} per owner-coordinate incidence.
Each y nonzero; owner sum = b_i=4 sigma_i, coordinate sum = 0.
The oriented bipartite incidence matrix (negate coordinate rows) has
rank m+q-c, where q is coordinate count and c is number of components:
spanning forest rows/columns give rank lower, one row relation per
component upper. If component demands balance, unrestricted affine
dimension d=4m-(m+q-c)=3m-q+c. Nonzero solutions <=4^d because
non-tree edge variables determine forest currents uniquely. If
unbalanced no solution. Also <=product over coordinates N_h,
N_h=(4^h+4(-1)^h)/5, number of nonzero tuples of length h summing
to zero; take min. Exact count of full palette assignments because
sign map bijective and all owner checksums enforced. This bound
applies to arbitrary multiplicity, not only degree two. For connected
m=6,q=12 it reduces to 4^7.

Exact integer Fourier computation: for lambda in GF5^m define
F_c(lambda)=1/5 sum_{t in GF5} product_{i in I(c)}
(5*[lambda_i+t=0]-1). By root-of-unity orthogonality this is the
Fourier transform of the local coordinate factor with sum zero.
It is integral; simultaneous translation of all lambda_i has no
effect. Since sum b=0 fix lambda_{m-1}=0. For each balanced sign
split define A_h=sum_{lambda: -lambda dot b=h} product_c F_c(lambda).
Multiplication of lambda by any nonzero scalar permutes h=1..4
and leaves all F unchanged, hence A_1=A_2=A_3=A_4. Exact count

C_sigma=(A_0-A_1)/5^(m-1).

Check integer division, nonnegativity, forest/local upper, component
balance. Only 125 or 3125 characters for m=4/6, all 3/10 balanced
sign splits (global reversal identified). Independent coordinate DP
for m=4 high multiplicity and original #789 spanning-tree flow count
for m=6 D6 and BBo. No floating point. IID per-sign probability is
C_sigma/51^m; sum over signs counts expected events, not union
probability. Not a probability for dependent assignments.

## 3. Exact HYP-105 crosswalk (actual source predicates)

D6 typed dual cycles coincide. Only alternating split HH (1/10);
all other 9 E. Exact signed flow weights:
E 48519, HH 5643, total 54162. E splits into same-sign defect
(1,1):32724 and (2,2):15795.
Produced BBo template (accepted anchor order) has E/P/L/HH sign
counts 7/1/1/1, exact weights 37431/5436/5436/5535, total 53838.
These sums extend prior individual sign floors without replacing
HYP-105's lower bound, which was deliberately scoped differently.
Actual W32 D6 and produced BBo examples checked using source-first
census and historical predicates, not inferred from occupancy alone.
For arbitrary realized events tag historical BBo, not automatically
produced BBo; no equality claim for other E motifs.

## 4. Native literal ledger and qualification

Adapt #902 classified engine (not independent equality engine):
emit every literal disjoint signed event with sorted old left/right
IDs and palette value, exact separate event_cap and inherited work
cap, UNKNOWN no partial spectrum. Python recomputes every GF5
equality, unique event keys, profiles, connectivity, symmetry, all
51 per-order counts and old uniqueness consequences. Compare
literal dense subset oracle on small certified inputs; compare #902
counts/classes on five genuine W32/W33/W38 fixtures. For all realized
motifs compute exact per-sign flow count and historical tag. This
is a selected finite realized-event census, NOT a coefficient-free
enumeration of all potential motifs. Do not use sum of its weights
as global iid expectation. No new bound on exceptional mass for all
dependent coefficients, no new ASET exponent, no W38 extension.
Six/other previous gates unchanged, independent scientific review
and exact-head CI required.
