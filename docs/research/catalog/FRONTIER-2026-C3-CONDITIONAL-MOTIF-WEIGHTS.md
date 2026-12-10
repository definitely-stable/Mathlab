# Frontier 2026 C3 — exact conditional motif weights and finite conditional expectation

**Status:** RESEARCH_INPUT / CONDITIONAL_EXACT_FINITE_WEIGHTS /
BOUNDED_SMALL_ALL_ANCHOR_CONSTRUCTION. Strict child of #906 exact HEAD
`9c34e3328c7a6c2bfed7347cb236b73659b927fd`. Exact-head Research
48397934917, INDEX 48397934896, anchored specialist 48397934958
SUCCESS. #906's complete weighted censuses are the input contract;
no independent scientific review. This branch is additive on the
structural-theory stack; no merge with #905 or changes to its stack.

## 1. Decision from the parallel verifier stack

#905 exact HEAD 214e781d2a8fbc6ab4b31325b6c9e72dd6050cd2,
Research 48397523222, INDEX 48397523217, specialist 48397523439
SUCCESS, controls 148637893370 and benchmark 148638196386 SUCCESS.
Downloaded original #905 ZIP 16331287867 (27198 bytes), SHA256
e941c446d75cfdbee83b4d68312dd95a6f57699d71c11e5b3e9dae19b7ec3c15,
CRC valid, and #904 ZIP 16320839636 (23480 bytes), SHA256
1d6126868548b683b7ffcf0c44ee16c88760e788dabd6c93203d12ab45e59806,
CRC valid. Locally checked literal 1344 indices, canonical assignment
digest 7749d150501a1c156e6636b6109223dc44181f41f58207ce8305c53ab746547e,
identical anchor and raw full anchor receipts, original parent/star
64-step ledgers, all telescoping target/pair counts, and cutoff
equality of nonselection step counters. Same-runner samples in ns:

- parent: 32087027016, 32131759070, 32323843909;
- star: 38675419272, 38656980382, 38825751032;
- cutoff: 37570162172, 37465865489, 37836927921.

Cutoff saves 182106623 posting accesses and 592659128 additions
relative to star, but keeps identical 77308467 visits. Median
37.570 s versus 38.675 s star and 32.132 s parent. All cutoff
samples slower than all parent samples. NO-GO for default promotion.
Retain finite W38-1344 qualification and existing algorithms. No
hardware-independent speed claim. Focus instead on exact conditional
mass, required to connect #906 iid universe to dependent assignments.

## 2. Conditional event theorem

Let E be a complete family of disjoint balanced signed events on
distinct typed weight-four supports. Each owner independently takes a
uniform value among the 51 nonzero GF5 checksum-four patterns until
fixed. For a signed event e with m=4 or 6 participating owners,
let f be the number of unfixed owners and C_e(F) the number of
completions of these f patterns realizing the signed vector equality.
For an arbitrary partial assignment F with no restrictions on
unfixed owners other than their palette,
P(e | F) = C_e(F)/51^f. Fixed patterns outside e do not affect it.
C_e(F) <= min(C_e(empty), 51^f). This is a count of completions,
not the iid count divided by an unchanged denominator.

For a free owner v, define H_e(p) as the number of completions with
v's pattern fixed to p (if v participates). Exactly
sum_p H_e(p)=C_e(F). Then score(p)=E[X | F,v=p] is a sum of
H_e(p)/51^(f-1) for incident events and unchanged C_e(F)/51^f
for nonincident events. X is the number of realized events, not
an indicator of their union. Consequently
(1/51) sum_p score(p)=E[X | F] and min score <= E[X | F].
This holds without independence BETWEEN events. Choosing an arbitrary
fixed coefficient need not decrease the expectation.

If an entire finite all-anchor event universe is complete and its
initial E[X]<1, successively choose a minimum-score palette value
for each owner (deterministic lowest index on ties). Final X is a
nonnegative integer below 1, hence zero. Distinct original supports
exclude order1 equality; checksum 4 separates orders 0,1,2,3;
cancel common owners in any same-order collision. Remaining disjoint
2v2/3v3 event is in the complete #906 universe for its largest owner.
Thus final zero implies unique sums through order3. For an anchored
universe alone, the theorem only excludes events containing that
anchor; old-only validity is not proved. With an already independently
certified fixed old prefix, a zero anchor score is sufficient for
extension. An expectation >=1 is NO_BOUND, not impossibility.
No uniform ASET lower bound follows from the currently finite results.

## 3. Exact conditional meet-in-the-middle

Subtract all signed fixed columns from coordinate equations, producing
a literal residual vector t. Coordinates with no free occurrence
must already satisfy t=0. Split free owners into groups A and B of
sizes floor(f/2), ceil(f/2), pivot in B if requested. Each group has
at most 3 owners. Choose deterministic split maximizing the count of
exclusive free coordinates; choose permutation favoring early closure.
For a coordinate exclusive to one group, when its last owner is
assigned, require its partial sum to equal t. No later assignment
can change it. For shared coordinates store exact A contributions
in a multiplicity dictionary; enumerate B contributions and look up
t-B. Shared key is literal base-five encoding, at most 24 digits
(5^24 fits uint64); hash collisions never decide equality.
Every solution corresponds to exactly one A/B assignment pair,
and each dictionary hit counts all such A assignments. On the B
side also accumulate the count into the chosen pivot's pattern
histogram; this computes all 51 candidate weights in one pass.
All-free counts are checked per event against the independent #906
compressed Fourier result, not only total expected mass.

One group has at most 51^3=132651 leaves/keys, each depth tries at
most 51 patterns, exact closure pruning may substantially reduce work.
This is a finite fixed-m bound, not a practical runtime or total RSS
guarantee. Explicit batch caps: at most 200000 signed events, 400M
pattern trials, 180 s default subprocess timeout; counts fit uint64
(51^6). These are separate new counters, no changes to #906 closure
or Fourier caps. On any incomplete native run return UNKNOWN with no
partial rows or expectation; event cap/timeout similarly fail closed.
Native row identities, counts, histogram sum, denominator and tower
identity checked in Python with exact Fraction arithmetic. Native
counter tracks trials, accepted half leaves and peak distinct dictionary
keys; setup, split selection, hash operations, output and Python
arithmetic are not counted as pattern trials. Completeness of the
supplied universe is an external premise; hosted reconstructs it with
#906. No Byzantine proof.

## 4. Falsification and hosted qualification

Local literal two-free exhaustive calculation: 2601 pattern pairs
for six-owner fixture HH, canonical plus (0,1,5), first four patterns
0; exact count 3, pivot histogram entries 0,6,10 each 1.
Independent local full literal MITM with two different 3+3 owner
splits produced the same 51-entry histogram, total 6786, min/max
108/156, unconditional probability 754/1955143089; freeze all
51 integer entries as an additional native test oracle.
New hosted tests compare all unconditional per-sign counts against
#903 original Fourier, all partial two-free and fully fixed counts
against literal dense, all 51 conditional scores against explicit
fix-and-recompute, exact trial/event cap boundaries, unrelated pivot,
permuted owners and coordinate 127. Complete small all-anchor
census (max16 owners) with nonzero event family and initial E<1:
greedy minimum-score path and independent final dense all-order
uniqueness. All-zero colliding controls. Small construction test is
not an all-anchor W38 construction. New native code not locally run.

Genuine hosted experiment: full independent #880 verification of
frozen W38-768; hereditary W38-425. Recompute complete #906 anchored
census for 425 and 768, require exact frozen structural counts and
iid mass. For both, fix all old coefficients, compute anchor
histograms and compare EVERY realized (owner set, canonical sign,
palette value) to #903 literal event oracle, including all 51 masses
and allowed values. At 768 also independently compute every iid
signed count and 51 conditional anchor scores, then condition on
one old owner with maximal event incidence at its actual pattern and
repeat. Export raw signed universe, conditional rows and full
anchor identity/certificate. W38-425 iid 15495886/1035075753,
W38-768 iid 51961142/17596287801 are #906 results, not claimed fixed
prefix probabilities. No W38 extension. Exact-head tests and
scientific review required.

## 5. Next allowed step

Audit exact output, then investigate incremental caching of event
scores by owner incidence and bounded complete multi-anchor weighted
universe on a genuine geometry. All-anchor expected mass must actually
be <1 to claim global conditional-expectation construction; if not,
consider alteration or a rigorously analyzed dependent distribution.
Do not infer conditional probabilities from iid anchored union bounds.
No new uniform exponent, novelty, global UNSAT, or main/GIO changes.
