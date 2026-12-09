# Frontier 2026 C3 — exact joint coefficient repair at bounded radius two

**Status:** RESEARCH_INPUT / CONDITIONAL_JOINT_REPAIR_THEOREM /
AUDITED_W38_1032_RECEIPT. Strict child of #889 exact HEAD
`2f9aedb25fc1fe2b76602f04585f2af5367db7cc`; Research 48139786038,
INDEX 48139786016 and specialist 48139786316 SUCCESS, both specialist
jobs SUCCESS. Independent scientific review absent. Parallel #890
quotient-energy at d128b7d1bbdebc868c99235f52a0a725e8e44119 also has
three successful exact-head workflows, but no dependency/merge.

## 1. Audited hosted results

Downloaded both original #889 ZIPs. Artifact 16202274091 (762 bytes):
SHA256 ce0cf8a5fb1c7cec8a5f0a6190fe89441b55f0eca64b14df579e84ad44083e5f,
CRC passes, sole member transversals.json. Radius one: six calls,
no feasible deletion, lower bound 2. Radius two: 31 calls, all 25
minimal pairs, all checked (9,36,84).
Artifact 16204500711 (1903 bytes):
SHA256 aee11bd5a8ef1697366bfaa50a12bc296a5421045de0f7f00376f1009cad2617,
CRC passes, sole member advance.json. COMPLETE at 1032, exact counts
(1032,531996,182651960), eight suffix values all zero. Canonical
assignment digest recomputed from downloaded 1032 and its first
1024 entries; both match original report. Frozen receipt also binds
reported source digest; child reconstructs geometry before hosted
reverification. Per-owner forbidden sets 1024..1031:
[], [5], [], [], [25], [27,31], [6,14], []. Counts 6 of 408
possible palette decisions, not a random sample or asymptotic law.
No saturation observed in this eight-owner window. Freeze receipt
in frontier-2026-c3-w38-1032-receipt.json.

## 2. Complete joint repair theorem

Fix a certified old prefix A, a distinct new support and fixed
new value p, a mutable owner set M, and domains V_i contained in the
51-pattern alphabet minus each owner's original value (default:
all 50 changed values). Empty domains lock an owner. Seek a final
collision-free assignment with at most r changed old owners and no
removed owners. Define H_p as in #889, projected onto the effective
mutable set. Every feasible actual change set D must hit all edges
of H_p. By #889, every hitting set contains an inclusion-minimal
hitting set F, and deleting any superset of F leaves a valid
surviving prefix with the new fixed column. Thus enumerate all
supersets D of any F, with |D|<=r, not merely the minimal F.

For each D, start with the unchanged surviving prefix plus new
column p. Fix a deterministic insertion order for D, e.g.
increasing (domain size, original ID). At each step compute the
complete exact #884 spectrum for the original support of the
next victim and take its intersection with V_i. Recurse on every
allowed changed value. If a valid full solution with exact change
set D exists, all intermediate subsets in this fixed order are
collision-free by heredity; therefore its values survive every
oracle test. Conversely, every completed branch is collision-free
by repeated exact extension. Restore original owner order.
This is sound and complete for a certified input and stated finite
domain. Enumerating change sets in nondecreasing cardinality
makes the first solution an exact minimum within that domain,
provided all previous smaller cases completed. UNKNOWN does not
prove any minimum. NO_REPAIR only within the given radius and
domains, not global UNSAT. Full independent #880 verification is
mandatory for both input and positive output; negative decisions
still rely on completeness of the exact spectrum and traversal.
No checkpoint is overwritten.

## 3. Resource scope

Implementation caps r<=2, explicit total spectrum-call cap and
change-set cap, per-call native work budget and process timeout.
First obtain complete #889 minimal transversals; fail closed if
that search is UNKNOWN. Deduplicate supersets. Number of candidate
change sets is bounded above by
sum_F sum_{j=0}^{r-|F|} C(|M|-|F|,j);
this can depend on n even for fixed r. For one D of size k,
at most sum_{i=0}^{k-1} 50^i reinsertion spectrum calls (one
last spectrum can determine all remaining values). Stops early on
a solution. This is a call bound, not a runtime guarantee.
In particular radius two can require up to 51 reinsertion calls
per candidate pair. No FPT runtime claim in n independent of
superset enumeration. Ledger stores original-ID reinsertion states,
not a new compact certificate of exhaustive negative decisions.

## 4. Concrete finite controls, locally dense checked

Double-D6 (#889) has two disjoint five-owner witnesses. A local
literal GF5 dense enumeration of sums confirms the full 11-owner
assignment (1,0,0,0,0,1,0,0,0,0,0) is collision-free. Since radius
one is impossible by the two disjoint witnesses, radius two is
exact for the unrestricted old palette and fixed new p=0.
Hosted full native verification required.

Restricted-domain nonminimal obstruction: seven distinct four-slot
supports in GF5^12, old six supports
(0,1,6,7), (0,1,4,5), (2,3,6,7), (8,9,10,11),
(0,1,8,9), (6,7,10,11); new support (2,3,4,5).
Old palette indices (0,0,0,0,0,36); new forced 0. Index 0 is
(1,1,1,1), 1 is (1,1,3,4), 36 is (3,4,1,1).
Only IDs 0 and 3 mutable, each changed domain {1}.
Original trade a0+x=a1+a2 forces change of ID0. Deleting ID0
alone gives a valid reduced assignment (local dense check),
so the sole inclusion-minimal mutable transversal is {0}.
Changing ID0 to 1 without changing ID3 induces
a0'+a3=a4+a5. A local literal dense census confirms the full
assignment (1,0,0,1,0,36,0) is collision-free. Therefore minimum
repair radius 2 but deletion minimum 1 for these restricted
domains. This is an explicit counterexample to limiting repair
to minimal transversals in the restricted-domain model, NOT a
claim that unrestricted palette needs two here, or a GQ instance.

Independent hosted dense brute oracle compares exact outcomes,
including the restricted control, Double-D6, locked/empty domains,
radius zero, duplicates, call/set cap, timeout and invalid input.
Four repair tests; three separate W38 receipt tests. Full #880
verification on all positive qualified outputs. Local work here
was literal dense enumeration and downloaded ZIP/hash audit only;
no new native code execution claimed before hosted CI.

## 5. Separate W38 continuation

Freeze original 1032 receipt; reconstruct full geometry and
assignment on every fresh invocation. Two hosted bounded
continuations toward 1040 and 1056 using unmodified #882 strict
extend and #880 independent full verifier. Verify input and each
advanced returned prefix, no skips or mutation. Normal UNKNOWN or
BLOCKED may retain verified progress, timeout keeps old verified
receipt. Export 1040 receipt before second invocation; second
checks all identities and reverifies before extension. This is
artifact chaining on hosted runner, not #885's atomic disk
durability protocol. Full cap remains 200000000 sums; at 1056
coverage is (1056,557040,195706720), total 196264816 nonempty sums.
Pair and plan caps explicitly sized for bounded target, no cap
relaxation in parent code. Target is not a claimed certificate.
Two specialist jobs separate repair and W38.

Next: compare actual reinsertion spectra with #890 marginal
bounds; use conflict-directed enlargement of victim sets or
exact CSP to reduce nonminimal enumeration, without assuming
all minimal deletions suffice. If W38 reaches 1056, independently
audit new receipt before selecting a resource-aware verification
policy for larger prefixes. No main/parent/GIO/canonical literature
mutation, no ASET exponent, external theorem or novelty claim.
Exact-head Research/INDEX/specialist CI and scientific review required.
