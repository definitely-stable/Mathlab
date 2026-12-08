# Frontier 2026 C3 — quotient lattice and independent spectrum census

**RESEARCH_INPUT / EXACT_CONDITIONAL_QUOTIENT_IDENTITIES / NO_ASET_EXPONENT.**
Strict child of #884 at `ef012f368919745dd0e0cc5c86bb0fec7484200e`.
Parent specialist 48129728690, INDEX 48129728693 and Research 48129728715 SUCCESS.
Related #794/#793/#795/#169/#176. Sibling #885 independently handles durable
W38 continuation; its hosted log at run 48129662006 reports verified 832 owners.
No sibling merge or dependency here; W38 inputs are the frozen #882 768 prefix.

## 1. Literal fixed-coefficient quotient theorem

Let A be n named old distinct support-four columns in GF(5), each checksum 4,
with all subset sums through size 3 distinct. Let S be four distinct coordinates,
not the support of any old column. For J subset S, let pi_J delete J (i.e.
retain every coordinate outside J). Let mu_{l,J}(v) count l-element old subsets
whose sum projects to v. These are labelled-subset multiplicities, not a set
of projected sums. Define for k=2,3

Q_k(J) = sum_v mu_{k-1,J}(v) mu_{k,J}(v).

Q_k(J) counts all old (k-1)-set P, k-set Q for which
z=sum(Q)-sum(P) has support contained in J. Every z has checksum 4.
There are 5^3=125 possible residues supported in S, including the 51
full-support palette values. No equality of different checksum sizes.

Let H_k(z) be the raw multiplicity of such old pairs with exact difference z,
and M_k(z) the multiplicity with P and Q disjoint. Since no old column is
supported on S, z cannot equal an old column, even if some slots are zero.
Thus a raw 2v2 hit cannot have an old common owner, and a raw 3v3 hit cannot
have two old common owners. With one common owner, reducing gives exactly
one disjoint 2v2 hit; every one of the n-3 owners outside its three old IDs
extends it exactly once. Hence for n>=3:

M_2(z)=H_2(z), M_3(z)=H_3(z)-(n-3)H_2(z).

For n<3 both counts vanish (use max(0,n-3)). The #884 bound M2<=4
extends verbatim to every such residue z, since its proof needs only
z different from all old columns, not full support. This is elementary
double counting, no novelty/optimality claim.

Define D_2(J)=Q_2(J), D_3(J)=Q_3(J)-(n-3)Q_2(J) for n>=3.
These are nonnegative monotone functions on the subset lattice, because
they count literal disjoint old signed differences with support in J.
Their exact support mass is the Boolean Mobius inverse:
E_k(S)=sum_{J subset S} (-1)^(4-|J|) D_k(J).
Proof: a difference with support K subset S contributes
sum_{K subset J subset S}(-1)^(4-|J|), equal to 1 if K=S and 0 otherwise.

Consequently F_e(A) <= min(51,E_2(S)+E_3(S)).
If E_2+E_3<=50 there is an allowed extension, even without enumerating
distinct forbidden values. If E_2+E_3=0 all 51 values are safe.
Sufficient stronger zero criterion for each k: there exists c in S
(possibly different for k=2 and k=3) with D_k(S)=D_k(S minus {c}).
This says every disjoint projected difference vanishes on c.
Zero full-support mass can hold even if both quotient masses are positive.
The bound is sufficient only: many trades can forbid one value.

Connection to C1: Q_k(J) is a mixed inner product of projected subset-sum
multiplicities, not ordinary energy of the distinct projected image.
In particular projected collisions must not be deduplicated.
Writing D_a for multiplication-by-a pushforward and * for group convolution,
2 mu_2=mu_1*mu_1-D_2 mu_1 and
6 mu_3=mu_1*mu_1*mu_1-3 mu_1*D_2 mu_1+2 D_3 mu_1
(where pushforward notation here is separate from the lattice D_k(J)).
These are integer multiplicity identities, obtained by excluding repeated
old IDs; no division within GF(5). This provides an exact target for future
weighted quotient energy analysis. Neither PFR nor a bound on ordinary
doubling is invoked, no new asymptotic estimate proved.

## 2. Independent streaming implementation

Use base-five blocks of 26 coordinates in uint64 (five blocks cover 128).
Store old pair projections and inside four-digit codes, with actual pair IDs.
Pair uniqueness is checked and the inherited checksum cap 125 applies.
For each old singleton join against projected pairs to count raw H2. For
each old triple i<j<k stream its exact projected sum once, join against
the pair group, recover the four-digit difference and independently count
overlap. There is no stored triple table, no chosen pivot, no bit-plane
arithmetic and no disjoint-event deduplication. Check exact triple count
and the cancellation ledger at all 125 residues, then derive full palette
M2/M3 and the 16 exact-support and cumulative counts.
Complexity O(n^2) stored pair records and O(n^3+J) counted subset/join work
for bounded dimension, with J actual matching pair rows. This is an
independent slower census, not a claimed speedup. Old triple uniqueness
is a separate premise, not certified by the projected join.
Preflight old subset cap and exact matching-row cap; UNKNOWN returns no
counts, never implies BLOCKED. Bounded to n<=1024, dim<=128. No proof
of physical runtime/memory guarantee, no W38 extension in this branch.

## 3. Falsification and evidence boundaries

Independent dense literal old subset pair census on small genuine W32
and two positive controls (partial and full support, actual 3v3 overlap).
Compare all 125 residues, validate budgets, input and empty prefix.
Compare all 51 disjoint counts to #884's independent eligible-pivot
implementation at W32 n44, W33 n79/n159, W38 n425/n768. The streaming
oracle checks all old triples once, including 75,202,816 at n768, and
computes raw overlaps rather than assuming them. Geometry, assignments
and old prefix validity use frozen earlier independently verified fixtures.
The hosted outputs include the entire 16-mask projection/cancellation
ledger. New tests and hosted runs pending at PR creation.

Independent finite receipts from a separate JS PG(3,2)/PG(3,3) reconstruction:
full original radix-five integer pair and triple dictionaries, all 125
checksum-four differences queried, actual original owner overlap counted.
All 16 masks of both raw and exact support ledgers are frozen in the tests.
The aggregate disjoint masses are:

| Geometry | Old n | Partial M2 | Partial M3 | Full M2 | Full M3 | Raw Q3(S) | Forbidden full values |
|---|---:|---:|---:|---:|---:|---:|---:|
| W32 | 44 | 1 | 53 | 2 | 37 | 213 | 29 |
| W33 | 79 | 0 | 1 | 0 | 2 | 3 | 2 |
| W33 | 159 | 1 | 85 | 0 | 37 | 278 | 27 |

At W33 n159, the raw Q3(S)=278 includes 156 overlap hits and 85
partial-support disjoint hits; only 37 are full-support disjoint hits.
The quotient mass alone therefore overstates full-support pressure.
The exact full-support mass (37) gives at least 14 allowed palette values;
actual distinct forbidden count 27 gives 24. This is finite evidence for
the need to separate overlap, support and residue saturation, not an
asymptotic proof or a W38 independent receipt.

Independent local GF8 reconstruction of correlated supports finds no
globally unique coordinate at the W38 target positions n=425,768,832,
896,960,1024: respective old degree rows (137,11,26,19),
(66,21,44,42), (130,22,122,46), (77,32,48,47), (141,33,51,52),
(88,34,62,56). The augmented support hypergraph's singleton deletion
core contains all n+1 owners at these positions; the trivial peeling
criterion cannot certify them. These are structural observations only
(the prefixes beyond 832 are not claimed valid).

No external theorem import, Lean, main/GIO mutation, sibling checkpoint
changes, new W38 certificate, full GQ extension or ASET exponent.
Next: use actual lattice mass to identify lower-dimensional projected
concentrations and test conditional bounds for full-support mass; reconcile
with sibling #885 checkpoint branch only after independent scope review.
