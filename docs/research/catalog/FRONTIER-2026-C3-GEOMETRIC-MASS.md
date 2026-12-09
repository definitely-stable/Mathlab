# Frontier 2026 C3 — geometric saturation mass and exact support partition census

RESEARCH_INPUT / CONDITIONAL_EXACT_FINITE_MASS. Strict child of #899
exact HEAD eeb08e33b58e1170b4d5e5b6ef9e73820b4f4bbc; Research 48302784734, INDEX 48302784737,
specialist 48302784880 SUCCESS. Parallel #900 untouched.

## 1. Typed saturation decomposition

Old prefix is independently certified unique through order 3. New
distinct typed weight-four support S with palette 51 (nonzero GF5
coefficients, checksum 4). For k=2,3 let A be k-1 old left owners and
B k old right owners with A intersection B empty. A collision is
x+sum_A v=sum_B v. A type is saturated if union of left supports
including S has 2k distinct coordinates of that type. Four disjoint
classes E (neither), P, L, HH. This is classification of actual left
supports, not just projected key weights for the exceptional cases.
M_k=sum of class masses, per palette or over palette.

If one type is saturated, each right owner must use two coordinates
from that type's union and the right supports partition it, since
there are exactly 2k nonzero slots and 2k occurrences on the right.
Number of pair partitions P_k=(2k)!/(2^k k!) =3,15. With old same-type
pair load K, at most P_k K^k representing right sets for fixed A,
regardless of coefficients or opposite-side cancellations.

For HH, both types partition exactly. For each of P_k^2 pairs of
partitions, right owners are a perfect matching of k distinct
point-pair labels and k distinct line-pair labels in the original
incidence graph. Two distinct matchings would have an alternating
cycle of length 4 or 6. With separately injective labels and actual
no-C4/no-C6, at most one matching per pair of partitions. The original
left partition combination has one matching including the new flag,
which is not old. Hence at most P_k^2-1=8,224 old right sets, even
allowing overlap with A. For arbitrary typed supports the weaker
generic k! P_k^2-1=17,1349 follows by counting permutations, removing
the original matching. No sharpness or novelty claim.

For a fixed A, any structural HH partition determines at most one
palette value, and it realizes it iff all outside coefficients agree.
The new value is read from the right columns on S, nonzero by
saturation, checksum 4 by additivity. Independently certified old
sum uniqueness implies at most one right set per A and palette value.
Let G(A) be the number of disjoint old structural HH partitions.
Then M_k^HH <= sum_{HH A} min(51,G(A)), a coefficient-free bound.
For exception classes E/P/L the upper per A is 51/min(51,P_k K^k)
for the corresponding cases (E:51; P,L:min(51,P_k K^k)).
Exact exception masses plus HH structural bound give a hybrid upper.
If total upper<=50, at least one palette value is admissible. It
does not guarantee that upper<=50, an asymptotic ASET improvement,
or that a global family of dependent choices exists.

## 2. New localized overlap correction

Raw HH counts allow common old owners on left/right. At order 2
there can be no overlap, otherwise x equals an old column (distinct
support). At order 3 an overlap has exactly one common owner e:
two common owners would similarly imply x equals old column.
Cancel e, leaving an HH order-2 witness A={a}, B={c,d}.
Because left is fully saturated, e is support-disjoint from
U=S union supp(a). Conversely every old e with support disjoint U
is distinct from a,c,d (right c,d partition U) and extends the
order-2 witness to a unique raw HH order-3 witness. Thus per palette

H3^HH - M3^HH = sum_{HH order2 witnesses} #{old e: supp(e) disjoint U}.

This is exact geometric refinement of global (n-3)M2 correction,
not valid for unsaturated classes by the same count. Independently
check raw partition counts, literal disjoint counts and local identity.

## 3. Independent engines and limits

Direct native matching enumerator: loop all old left sets once,
classify supports via two bit masks, on HH select least uncovered
point coordinate, choose its partner and scan exact old same-type
pair posting; require line pair contained in remaining line mask.
Recursive deletion of both pairs enumerates each right partition
exactly once, no projected sum dictionary, no triple sum table.
Track raw and disjoint structural counts, capped mass upper,
per-palette exact counts and overlap extensions; left and scanned
posting/extension budget caps, UNKNOWN no mass. Generic per-left
bound checked, conditional girth bound validated by Python on
literal support graph when independently checked.
Separately adapt #884 disjoint spectrum to label actual left
saturation and preserve literal witness validation and old bounds.
This second engine inherits #884 equality/join engine and is not
independent of #884; first engine is independent of it and #899.
Python literal path3 certificate detects C4 (path3 endpoints adjacent)
or C6/C4 (duplicate endpoints), optional cap returns UNKNOWN.
Reconcile all 51 HH entries and global full mass with #899.
No W38 extension. Existing prefix envelope n<=1024 retained.

Tests: actual GF5 E/P/L/HH order2 controls, positive HH order3,
localized overlap identity, literal dense all-class oracle on small
certified random inputs, girth falsifier and budgets, five genuine
W32/W33/W38 fixtures against original #884 spectrum and #899 total.
No claim that HYP-105 D6/BBo types equal HH: original signed-event
projection and exact support saturation must be separately matched.
No new lower bound on full collision mass or global ASET result.
Independent review and exact-head CI required.
