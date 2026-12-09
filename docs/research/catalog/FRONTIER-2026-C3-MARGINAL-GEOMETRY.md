# Frontier 2026 C3 — marginal geometry / typed projected target join

**RESEARCH_INPUT / EXACT_CONDITIONAL_TARGET_COVER_AND_COUNTED_WORK_BOUND.**
Strict child of #890 exact HEAD `d128b7d1bbdebc868c99235f52a0a725e8e44119`.
Research 48140065961, INDEX 48140066316 and specialist 48140066654 SUCCESS.
Parallel #889 has all three exact-head CI SUCCESS; no merge/dependency.
Related #794/#793/#795 and GIO #790. No asymptotic ASET claim.

## 1. Exact typed projected cover

Keep certified distinct old subset sums through order three, checksum-four
GF5 columns with two point and two line coordinates, new distinct support S.
Project outside S. Index all old unordered pairs by their exact projected
sum and retain inside codes and literal old IDs. Each group has <=125
full pair keys by checksum and uniqueness.

For each DISTINCT pair projection v, let T_P,T_L be its nonzero coordinates
of each type. Both have size <=4. A representing old triple must cover
every coordinate of T_P and T_L. If either has size four, at least one of
its three columns covers two coordinates in that type (pigeonhole). The
union of the six same-type pair postings is a complete candidate set.
If both sizes are <4 but v!=0, use the shortest posting for a nonzero
coordinate; at least one representing column belongs to it. If v=0, all
old owners are eligible; there is at most one zero target.

For each eligible pivot e, find the old pair group at v-pi(c_e).
Reject pairs containing e, retain a triple iff e is its least eligible
original ID. This is canonical: every representing triple has a unique
least eligible owner; that owner's complementary pair is in the index.
The triple is represented exactly once for its unique target v. Mark the
complete eligible set before joining, not while discovering candidates.
No assumption of noncancellation of individual projected columns.
Retain only inside codes of matched triples, <=125 per target by certified
old triple uniqueness. Match the old singleton groups directly as #890.
All 14 marginal histogram products and the cancellation correction from
#890 are unchanged. No distinct forbidden mask or witnesses from mass.

## 2. Counted-work theorem (not a wall-time or ASET claim)

Let n be the number of old columns, D the largest original single-slot
posting length, K the largest original same-type double-slot posting
length. Original postings suffice because required coordinates lie outside S.

High targets: at most binom(n,2) distinct keys, each costs <=6K raw
posting visits, including repeats across the six lists.
Low nonzero targets: bound their count by pairs having <4 nonzero
projected POINT coordinates. If both columns avoid the two point slots
of S and their point pairs are disjoint, the projected point weight is
exactly four (all coefficients nonzero). Therefore a low target's
representative pair either contains a column touching S on the point
side or has intersecting point pairs. At most 2D owners touch S, giving
<=2Dn old pairs. Intersecting point pairs are at most
sum_c binom(d_c,2)<=n(D-1) since sum_c d_c=2n. Thus <=3nD low keys.
Each costs <=D visits. The unique zero key costs at most n.
Consequently

V <= 6K binom(n,2) + 3nD^2 + n.

Each distinct eligible pivot requires one exact group lookup; lookups
<=V. The residual group contains <=125 rows. Row visits J<=125V.
Charge V+J (not hash collisions, arithmetic, allocation or time).
Construct pair index in quadratic records, groups and matched inside
codes <=125 per group. Obtain required slots from one literal pair's
support union (<=8 coordinates), not an ambient alphabet scan.
For fixed 51 palette and fixed-coordinate-width implementation, marginal
histograms are bounded-size per matching group. The implementation uses
a dense d^2 vector header table for pair postings; a sparse table suffices
for general growing alphabets. Exact radix-five keys are not probabilistic
equality, but hash lookup has no deterministic constant wall-time guarantee.

For genuine balanced GQ(s,t) with r=min(s,t), max<=B*r and complete
separately injective point/line pair labels in minimal alphabets:
n<=N=O_B(r^4); K<=max(s+1,t+1)=O_B(r); D<=max((aP-1)(t+1),
(aL-1)(s+1))=O_B(r^(5/2)). Reason: each same-type pair identifies
one source point/line; a coordinate belongs to at most aP-1/aL-1
distinct labels and each such vertex has t+1/s+1 flags.
Thus V+J=O_B(r^9), versus binom(N,3)=Theta_B(r^12) at full source size.
This counts projected posting/row visits for ONE new support, not all
owners or all assignments. No claim of subcubic bit complexity, memory
in bytes for growing dimension, wall-time speedup or a better ASET exponent.
This adapts #881 typed-cover geometry to DISTINCT projected pair keys
and complete matched marginal fibres, not first acceptable pattern queries.

## 3. Implementation and acceptance

Separate GCC C++17 radix-five native engine derived from #890, replacing
only the triple enumeration by the typed target join. Explicit pair index,
charged posting/row work and matched-row caps; UNKNOWN has no spectrum
or mass, not BLOCKED. Bounded n<=1024, d<=128; prefix validity remains
a separate premise. Python checks actual original D,K independently and
all work ledgers. Test exact sorted marginal row multiset and all aggregates
against unchanged full triple stream #890 for small random certified typed
prefixes, explicit zero projection and invalid/budget controls, and genuine
W32 n44, W33 n79/n159, frozen W38 n425/n768. No full triple enumeration in
new engine; universe count is diagnostic not an enumerated count.
Hosted measurements are counted units only, not a controlled benchmark.
No parent/main/GIO/sibling changes. Independent scientific review and
exact-head Research/INDEX/specialist CI required. Next: use actual
high/low target counts and C2 geometric pencil moments for tighter low
target bounds; integrate verified sibling W38 checkpoint after scope review.
