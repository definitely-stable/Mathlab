# Frontier 2026 C3 — marginal codegrees and adaptive complete covers

RESEARCH_INPUT. Strict child of #891 exact HEAD 3d35c12d3612f6cf49280bd4ad6154f3b5d47344; Research 48208418162,
INDEX 48208418069 and specialist 48208418145 SUCCESS. Parallel #892 untouched.
No change to main, previous proofs, or global ASET exponent.

## Joint low-target bound

For n old distinct named typed supports, each with two point and two line
slots, let d_c be coordinate load, D its maximum, K maximum same-type
pair load, m_{p,l} mixed load, M its maximum. For new S, let A be old
owners touching its point slots, B owners touching its line slots.
A pair whose projected point and line weights are both below four must
be bad on BOTH sides: point anchor touch or point intersection, and
line anchor touch or line intersection. Any low nonzero distinct target
has at least one such representative pair. Counting the union of four
types (overcount allowed) gives

L <= (n-1)|A intersection B| + |A||B|
     + sum_{i in A} sum_{l in S_L(i)}(d_l-1)
     + sum_{i in B} sum_{p in S_P(i)}(d_p-1)
     + sum_{p,l} binom(m_{p,l},2).

Use max(0,n-1) for empty prefix. First two terms cover same/different
owners touching both anchors. The next two count anchor owner and
opposite shared-coordinate partner. Last counts two owners sharing
at least one slot of each type. Multiplicity overcount is safe.
Intersect with binom(n,2) and inherited 3nD. Sum m=4n; thus last term
<=2n max(0,M-1). |A|,|B|<=2D, |A intersection B|<=4M, opposite sums
<=4D^2 each, hence L=O(nM+D^2) for n>0. This is a coefficient-independent
upper, not an equality or a bound on actual collision mass.

## Girth-eight mixed load

For a simple bipartite graph with parts a,b and no C4 or C6, e edges,
if e<=8 max(a,b) we are done. Otherwise repeatedly delete vertices
whose current degrees are below e/(4a) on the first side or e/(4b)
on the second. Fewer than e/2 edges removed, since each deletion
charged once and at most a,b vertices removed. Remaining degrees minus
one >=e/(8a), e/(8b). Every retained middle edge supports the product
of endpoint degrees minus one simple length-three paths between opposite
parts. Distinct simple length-three paths with same endpoints would
give a C4 or C6; there are at most ab such paths. Therefore e^3<=128 a^2 b^2.
This elementary envelope needs genuine incidence girth, not an arbitrary
support family or SRG proxy. No claim of novelty/sharp constant.

For genuine GQ(s,t) with separately injective typed pair labels,
a mixed slot cell is the induced incidence subgraph on points/lines
carrying these slots; at most aP-1 and aL-1 original vertices respectively.
Any old prefix restricts its edges. For balanced order r and minimal
alphabets these part sizes are O_B(r^(3/2)), so M=O_B(r^2).
Using n=O_B(r^4), D=O_B(r^(5/2)), K=O_B(r) gives
L=O_B(r^6) instead of O_B(r^(13/2)).
Low target posting visits <=D L=O_B(r^(17/2)) instead of O_B(r^9).
High term 6K binom(n,2) remains O_B(r^9), so total exponent unchanged.
No asymptotic ASET improvement, no wall-time guarantee.

## Adaptive complete cover

For nonzero target v choose a cheapest cover in posting lengths:
- inherited #891 cover (first weight-four side, or shortest singleton);
- any required singleton;
- either same-type weight-four side (six double postings);
- on low targets, every four-element subset of required slots
  (at most 15 choices), union of all six typed or mixed pair postings.
Any representing triple covers all required slots, so for any four slots
one of its three owners contains two. Every candidate cover is complete,
including an empty posting (then no triple exists). Minimize raw list
lengths, ties retain parent choice. Mark all eligible owners then use
unchanged least-eligible pivot, exact residual groups, no repeated owners.
Thus visits never exceed parent visits for the same target, and are
bounded by 6K high + D low + n zero. Residual visits <=125 posting visits,
but not necessarily monotone relative to parent. Costing at most fixed
15 six-list alternatives per low key is not included in visit counts.
No claim of wall-clock speedup. Additional mixed posting lists contain
4n owner occurrences; dense bounded dimension table unchanged.
Pair/visit/matched budgets, exact marginal output, UNKNOWN semantics preserved.

Tests compare all marginal rows to parent on genuine W32/W33/W38, parent
posting counter exactly, small random certified prefixes vs full stream,
joint bound vs literal pair classification, zero and budget controls,
mixed source cells on actual W32/W33/W38, dense K64,64 falsifier of
girth-free envelope. Old correctness remains separately certified premise.
No W38 extension. Independent review and exact-head CI required.
