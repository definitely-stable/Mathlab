# Frontier 2026 C3 — guarded conditional recoloring

**Status:** RESEARCH_INPUT / CONDITIONAL_GUARDED_DESCENT /
NO_GLOBAL_DERANDOMIZATION_CLAIM. Child of #907 exact HEAD
`bd499ffa9aa58b7d2e4eaefd9fe1592171d5606a`.
Research 48575104933, INDEX 48575104669, conditional-flow
48575104924 SUCCESS. #906 exact HEAD 9c34e3328c7a6c2bfed7347cb236b73659b927fd
3/3 SUCCESS; #908 exact HEAD f637ae78ac0d0dd43e638e2c13bb794b8d27bdec
3/3 SUCCESS. #908 is a separate conditional-weight engine, not merged.
No independent scientific review.

## 1. Audited prior results and branch choice

Parallel #905 exact HEAD 214e781d2a8fbc6ab4b31325b6c9e72dd6050cd2
3/3 CI and both specialist jobs SUCCESS. Original artifact
16331287867 (27198 bytes, SHA256
e941c446d75cfdbee83b4d68312dd95a6f57699d71c11e5b3e9dae19b7ec3c15),
ZIP CRC valid. Compared exact 1344 indices with #904 and #901,
raw anchor receipts and aggregate with #904, parent/star original
64-step ledgers and cutoff invariant counters. Original timing
samples in ns:
parent 32087027016,32131759070,32323843909;
star 38675419272,38656980382,38825751032;
cutoff 37570162172,37465865489,37836927921.
Recomputed medians: 32.131759070, 38.675419272, 37.570162172 s.
Cutoff saves 182106623 probes (33.30%) and 592659128 adds
(54.19%) vs exhaustive, but median is 16.92% slower than parent.
NO-GO default promotion; retain #905 as a scoped negative result.
Same-runner three samples do not imply hardware-independent timing.

Original #907 artifact 16417783617 (36201 bytes, SHA256
d5d3c210a2d072dab6e591c1e89dd5b37aa0049c00d658548a7d39ba68743b0b),
ZIP CRC valid, member w38-768-anchor.json SHA256
03cf6813635bcc58a618616d7de207e64d26bb22d3f01508960360b157b549c3.
Local audit: all 3143 supplied signed events have zero literal
terminal anchored mass. Exactly 36 of 768 old values changed.
Original old hash
7e1d0d42da1195891c1c58fb86f25db0b9e91bb9c2d1167d94a60cfc62561ac4;
proposed old hash
8b4ecd24c08e8354c3a337fb93ec966ccfcf4a33066f6c5aecbc6c83bba86154.
Literal old pair equality (43,335)=(42,336), all four palette31.
The other three already have palette31 in the original old prefix,
so changing owner335 alone 22->31 creates the collision. Independently
computed anchored histogram for that single move is also identically
zero. This is a falsifier of any inference from anchored zero to
old validity. Freeze original changes and hashes in a separate
receipt; reconstruct actual geometry and compare literal identities
before hosted use. Choose #907 as base, not #905; no sibling merge.

## 2. Guarded recoloring theorem

Let A be a certified old assignment with distinct weight-four
supports and palette checksum4 in GF5; all sums of orders 1..3
are unique within each order. Let i be an old owner. Removing i
leaves a certified subset by heredity. Keep that subset literally
unchanged; apply #881 exact fixed-pattern insertion query with i
last in the oracle's temporary order. This does not reorder the
published geometry or IDs. If COMPLETE and allowed, the modified
old assignment is certified by the insertion criterion. If
COLLISION/rejected, UNKNOWN, timeout or cap refusal, do not commit.
Accepted queries must cover n-1 pair gates and C(n-1,2) triple
targets. Induction over committed single moves preserves old
uniqueness. Full independent #880 verification before and after
is mandatory. The guard shares the earlier structural search
engine, not an independent implementation; full radix-five
verification and final #884 spectrum are separate checks.

After cancellation of common owners, a new anchored collision
has disjoint balanced sides of size 2 or 3 (singleton equality
excluded by distinct supports). A realized event has no
singleton coordinate. Every support-connected component must
itself have equal signed checksum: since at most three owners
per sign, component signed owner counts must be equal as
integers, not merely modulo 5. A disconnected balanced event
on four or six owners would include a singleton-vs-singleton
component, impossible. Therefore the #906 complete connected
no-singleton anchored motif census contains every possible
realized reduced collision, including its sign partition.
For any old assignment with certified uniqueness, zero count
at a given anchor value excludes every new collision at that
value; zero across all 51 is equivalent to all-palette anchored
admissibility. Distinct checksums also separate orders 0..3.

## 3. Exact conditional local objective

For each signed event e, leave the new anchor free. Given old
values, the outside-anchor residual must vanish, and the four
anchor digits are uniquely determined by the signed residual.
If they are in the 51-element palette, add one to that bin.
Let H be the 51-bin disjoint-event count vector and use score
(sum H, number of nonzero bins), lexicographic. This is not
conditional expectation over the set of valid old assignments.
For an old pivot, unaffected events contribute identically
for all values; subtract their affected old counterparts from
the base row and recompute only affected events. For each
affected event, the outside-anchor/pivot coordinates must
already vanish; outside-anchor pivot coordinates force exact
digits; then derive anchor value on its four coordinates.
All 51 rows are exact; a fixed proposal need only evaluate
current and proposed values. Compare committed row with a
separate full literal evaluator, and initial/final histograms
with #884 exact disjoint spectra. Greedy descent accepts only
strict score improvement; fixed proposal mode permits equal
scores but never worsens the score. It may terminate with
positive mass, or no improving certified one-coordinate move.
No unrestricted tower identity after imposing hard guards;
no claim of global optimum, global UNSAT, or global conditional
expectation bound. Multiple-owner moves may be needed.

## 4. Bounded experiments

Small genuine W32-44 and W33-79: at most four distinct active
old pivots, deterministic most currently realized incident events
then smallest ID; all 51 rows, attempt strict improvements in
score/value order with exact guard. Initial/final independent
full coverage, actual #884 comparison. Positive improvement
is a hypothesis, not a workflow acceptance assumption.

W38-768: fixed 36-move proposal from #907, owner335 first with
other owners still unchanged; its literal pair collision is
mandatory guard rejection despite zero objective. Attempt other
moves in increasing original ID, accept only nonworsening score
and complete allowed guard. No requirement to reproduce all
36 proposed changes. Initial and final H both zero; #884
independent row agreement, and independently full-verify one
actual extension using palette0 at owner768 (769,295296,75497344).
This is a distinct alternative small prefix, not an extension of
the separately qualified W38-1344 construction.

Explicit bounds: old<=768, signed events<=200000 after complete
#906 weighted census, at most 64 native guard queries, aggregate
200M #881 core work units, 50M conservative objective-loop
event/candidate evaluation units excluding initial/final literal
passes; 180s per native guard, original #906 caps unchanged.
Independent full verifier h4, bucket125000, sums76M, pairs300000,
plan500000, including actual 769 check. Separate #884 200M
per spectrum. Guard setup/hash/IO costs not captured by core
units. A stopped guard/evaluation returns independently verified
incumbent with INCOMPLETE, not completed descent; census
failure returns original full certificate only. Timeout of
other exact tools aborts qualification. No runtime claim.
Four hosted controls: literal all-51 differential on 4/6-owner
events including slot permutations; zero objective old collision
and caps; small strict descent and all 51 full literal extensions;
frozen 36 proposal identities. Locally checked actual archived
literal falsifier and small dense fixtures (isolated old pair
collision and possible rectangle all-palette recoloring); no
new native execution claimed before hosted CI.

Next: if successful, derive complete old-only guard event
universe touching a bounded mutable owner set and optimize
conditional joint objective (anchored mass plus old-only
constraints), test multi-owner moves. #908 independent conditional
MITM could cross-check weights; do not identify separate branch
results without qualification. This finite safe recoloring is
not an asymptotic ASET exponent or novel global theorem.
No main/GIO/parent/sibling/canonical literature edits.
