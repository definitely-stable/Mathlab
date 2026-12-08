# Frontier 2026 C3 — exact witness-pruned radius-one repair

**Status:** RESEARCH_INPUT / CONDITIONAL_RADIUS_ONE_THEOREM / HOSTED_1024_RECEIPT.
Strict child of #884 exact HEAD `ef012f368919745dd0e0cc5c86bb0fec7484200e`,
Research 48129728715, INDEX 48129728693, specialist 48129728690 SUCCESS.
Parent scientific review remains pending. Siblings #886/#887 not merged or
modified. Import only the original finite 1024 certificate evidence from
#887, not any unaccepted delta algorithm.

## 1. Audited actual continuation

#887 specialist run 48133243565 / job 147714770033 SUCCESS.
Qualification artifact 16199632959 SHA256
ac335bf54f26fa4073c87801ad71cb8fb80c5a8d71d9d680b439bf5a42613988:
downloaded bytes match metadata, checkpoint exactly equals #885 artifact
16199018246, conditional delta 33143 peak keys vs full 153986; sorted
20490976 new keys, scanned old triples 75202816, no subcubic-time claim.
Final original continuation artifact 16199304230: ZIP 7647 bytes, SHA256
19db33e3ec967438f1d34c3d517c89d089be8789fb4baf123a39a3a85d8b9d5b.
CRC checks and all four checkpoint assignment hashes recomputed from
literal downloaded indices; no changed or skipped old owners. Exact
prefix counts independently recomputed by binomial arithmetic:

| n | pairs | triples | reported segment work from previous checkpoint |
|---:|---:|---:|---:|
| 832 | 345696 | 95642560 | prior #885 |
| 896 | 400960 | 119486080 | 60931489 |
| 960 | 460320 | 146995520 | 80778856 |
| 1024 | 523776 | 178433024 | 81966508 |

All three extension reports COMPLETE; each used #885 full verifier for
each publication, not conditional delta. Freeze 256 suffix palette indices
relative to #882, source/assignment digests of all four checkpoints, and
full geometry hash in frontier-2026-c3-w38-1024-receipt.json. Full source
reconstruction and exact 1024 verification repeated in this child's
hosted qualification. No local native execution; hash audit is not an
independent mathematical verification by itself. Full W38 remains OPEN.

## 2. Radius-one theorem (elementary, conditional)

Fix a certified old assignment A on n distinct original four-coordinate
supports, with checksum four over GF5, and new distinct support S.
Let T be any nonempty subset of the 51 new patterns and M a set of
mutable old owners. Seek a collision-free extension changing at most one
owner of M. If a target p is already allowed, a radius-zero solution exists.

Otherwise, for each p in T choose one exact disjoint signed 2v2 or 3v3
witness W_p containing the new owner x. Any successful repair for p must
change at least one old owner in W_p: changing only outside W_p leaves
every term of this exact equality unchanged. Thus for radius one the
only possible victim v belongs to (W_p minus {x}) intersect M, at most
five choices per p. If that intersection is empty p is impossible even
for any number of changes restricted to M.

For every such pair (p,v), delete v. The resulting old prefix remains
certified by heredity. If p is forbidden for that reduced prefix, no
assignment of v can remove the surviving trade. Otherwise append x with
p: the extended reduced prefix is certified by the complete #884
spectrum. Reinsert original support v with any allowed palette value,
as determined by a second exact spectrum. This is equivalent to checking
all 51 possible values of v, with all collisions involving v checked.
Restore original order. Any valid repair must follow one of these
branches; conversely a returned candidate satisfies the stated domain
and exact extension criteria. This proves completeness only for radius
<=1, T, M, fixed supports, and a certified input.

At most 5|T| pairs survive the witness filter instead of n|T| (or
|M||T|); each 2v2 witness leaves at most three. With cached first spectra
per victim the number of calls is at most 1 + number of distinct victims
+ number of surviving pairs, at most 1+10|T|. Not a time bound or proof
of successful extension: index rebuilding and native work per call are
extra. One witness per pattern suffices for complete pruning, not for
characterizing all repairs. Do not combine witnesses for different
target patterns as though all must be simultaneously removed.

## 3. Implementation and failure scope

Reuse #884 exact native spectrum, no copied search/verification engine.
Temporary owner order changes only internal positions; final assignment
restored in literal original input order. CONDITIONAL_FOUND requires
certified input; qualified wrapper independently full-verifies old and
new assignments with unmodified #880, checks exact coverage and changed
owner membership, and returns VERIFIED_REPAIR. NO_REPAIR means only
exhausted fixed radius-one domain, never global UNSAT. UNKNOWN on
call cap, spectrum budget, or spectrum timeout; no new candidate on
unknown. Full verification failure raises, no earned output.
No repair writes to the original immutable checkpoint.

## 4. Falsification and hosted experiment

Independent dense GF5 oracle enumerates all old-victim/new-pattern
combinations on rectangle and genuine D6 controls, compares exact
yes/no outcomes; W32 n44 frozen case forces a genuinely forbidden
value, tests witness pruning and locked witnesses, then exact full
verification. Negative controls: call cap, zero oracle budget,
timeout, malformed domains, invalid old prefix, receipt reconstruction.
Five test methods. Specialist runs full 1024 verification from the
original geometry; checks spectrum of original owner 1024; if a
forbidden value has a witness touching the last 64 old owners,
tries one such value with only IDs 960..1023 mutable, max six spectrum
calls, 90s each. This is a forced-value experiment even if normal
extension is possible, not a claim that the entire palette is blocked.
UNKNOWN or no eligible forced value is an honest diagnostic. A candidate
1025 must pass full 1025 subset coverage; it is a separate repaired
assignment, not monotone extension of the frozen 1024. No new 1025
certificate claimed at creation.

Research and INDEX plus specialist CI and independent scientific review
required. No main, canonical literature, GIO, or sibling mutation.
Next: compare actual results to #886 quotient census; if true palette
saturation occurs, collect multiple witnesses, search bounded hitting
sets for one target at a time, then exact multi-victim repair. No
all-order existence, ASET exponent, external theorem or novelty claim.
