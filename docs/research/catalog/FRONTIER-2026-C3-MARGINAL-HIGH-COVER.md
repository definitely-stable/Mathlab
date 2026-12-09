# Frontier 2026 C3 — double-high triple cover and geometric second moments

RESEARCH_INPUT / EXACT_CONDITIONAL_COUNTED_WORK_BOUND. Strict child of #893
exact HEAD 699287d77347c3e6f97882c00972905fb4150efb; Research 48234316182, INDEX 48234316191,
specialist 48234316232 SUCCESS. Parallel #894 untouched.

## 1. Complete double-high cover

Keep #893 certified prefix and literal typed support assumptions. If a
distinct old-pair projection has four nonzero point and four nonzero line
slots, each representing triple must cover all eight. One of its three
owners covers >=3 required slots (otherwise <=6). It contains a mixed
triple of type 2P+1L or 1P+2L, so the union of 48 triple postings is
complete. This argument allows cancellation, repeated coverage and
owners touching the deleted support; it does not require a four-slot
pivot. Mark the complete chosen cover and use the inherited least
eligible pivot to count each representing triple exactly once.
Choose the cheaper of #893 cover and triple cover; tie retains #893.
Forced triple policy exists for independent qualification only.
All other keys use #893 unchanged.

## 2. Weighted bound on double-high work

For an old triple of slots U={p,q,l}, let t_U be its old posting load.
A double-high target containing U has a literal representative pair
whose support union covers U. If p,q belong to the same representative
owner, either l belongs to it too (<=n*t_U pairs), or the other owner
contains l (<=k_{pq} d_l pairs). If p,q are split, l belongs to at least
one of them (<=m_{pl}d_q+m_{ql}d_p). These are upper counts; overlap,
non-distinct owners and anchor-touch pairs may be overcounted. No
projection injectivity assumed. Analogous expression for 1P+2L.
Distinct targets can choose distinct representative pairs because each
pair has one exact projection. Summing raw triple list lengths yields

V_HH <= sum_U t_U [n*t_U+k_{pq}d_l+m_{pl}d_q+m_{ql}d_p]
     <= n*T2 + 4n D(K+2M),

where T2=sum_U t_U^2, sum_U t_U=4n; for 1P+2L exchange types.
This holds even in forced policy, and adaptive visits <= parent visits.

## 3. No-C4 second moment (new geometric transfer)

Under separately injective point-pair/line-pair labels, a 2P+1L key
identifies an original point x and a line slot l. Its t_U counts old
flags from x to lines carrying l. Two distinct such flags correspond to
two distinct lines through x. Since original incidence has no C4, those
two lines share at most one original point. Consequently for each line
slot l, sum_x binom(t_{x,l},2) <= binom(b_l,2), where b_l is the number
of original lines carrying l. Dually for 1P+2L. Each b_l<=aL-1 and
each point-slot fibre <=aP-1 by injectivity. Thus

T2 <= 4n + 2[aP*binom(aP-1,2)+aL*binom(aL-1,2)].

This bound applies to every old edge subset, not just a prefix. It
requires actual no-C4, not merely distinct supports. No external
theorem or novelty claim.

In balanced GQ with minimal alphabets, aP,aL=O_B(r^(3/2)), so
T2=O_B(r^(9/2)); #893 gives M=O_B(r^2), K=O_B(r), D=O_B(r^(5/2)),
n=O_B(r^4). Hence V_HH=O_B(r^(17/2)).
Exactly one weight-four side implies badness on the other side;
the #891 one-side count gives at most 6nD such keys, each <=6K
visits, O_B(r^(15/2)). Low keys retain #893 O_B(r^(17/2)) visits.
Zero key <=n. Therefore the TOTAL posting visits V=O_B(r^(17/2)),
and residual pair rows J<=125V. Previously O_B(r^9), full triple
enumeration Theta_B(r^12) at full source size.
This is counted posting/row work per new support, not runtime,
bit complexity, full construction or ASET exponent.

## 4. Implementation and acceptance

Separate GCC17 native from #893 with sparse triple postings (4n owner
occurrences), compare exact parent posting counter; record double-high
counts and costs, triple second moment and weighted cap, strict budgets.
No triple sum store; pair/matched-code records quadratic. Cover costing
constant 48 list lookups per double-high target, not charged visits;
map lookup cost and key arithmetic not counted. Forced policy may cost
more than parent, adaptive never more raw posting visits; residual rows
not monotone. Input prefix uniqueness remains separately certified.
Python independently computes triple moment and weighted bound, validates
all work ledgers. Tests literal structural pair/owner coverage, genuine
full source moment envelope, positive double-high collision with (3,3,2)
coverage in forced mode, random certified prefixes vs full stream and
all five genuine marginal multisets vs #893. Fail-closed budgets.
No W38 extension, main, GIO, parent, sibling, or literature mutation.
Independent scientific review and exact-head CI required.
