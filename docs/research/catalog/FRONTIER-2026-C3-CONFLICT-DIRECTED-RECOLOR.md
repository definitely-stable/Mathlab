# Frontier 2026 C3 — conflict-directed minimum-Hamming recoloring

**Status:** RESEARCH_INPUT / CONDITIONAL_EXACT_MINIMUM_DISTANCE /
HOSTED_QUALIFICATION_PENDING. Strict child of #910 exact HEAD
`251a63810eb440b92dc00799cf38e5d815bb1dfa`.
Research 48629468103, INDEX 48629468092, specialist 48629468649
all SUCCESS. #909 exact HEAD cd56bae0c5e515b5cbd5ecb7f2bafe1e3dddeb48
all 3 CI SUCCESS. No independent review recorded for #909;
#910 remains draft.

## 1. Audited inputs

Original #909 ZIP 16435535823, 4860 bytes, SHA256
5f526276da14ebaf66d2fd2e19446e60276a5c76b0f5ff5cb6e14b1cb4380124;
guarded.json SHA256
8b196d11e86b228b7273714c6d11c608087fe433bfee4a3eb68fef7846dae0fb.
CRC valid. Replayed all 42 step assignments and row transitions,
checked nonworse scores, accepted complete guards, canonical
initial/final assignment hashes and final binomial coverage.
W32-44 (39,29)->(14,13), four accepted moves, 7 queries;
W33-79 (2,2)->(0,0), two accepted moves;
W38-768 (0,0)->(0,0), 31 accepted of 36 proposals, 36 queries.

Original #910 ZIP 16447261122, 16074 bytes, SHA256
c08e7f5b9c5dd6ae87e794568f242f06ed49045e3f36deeb09aa6d2d213e8794,
CRC valid. Recomputed all three feasible rectangles from the raw
first/second allowed sets, eligible subsets, score/change/tuple
optima, unchanged owners, canonical result hashes.
Atomic-swap 2 feasible/1 eligible, optimum (26,6).
W32-44 1032 feasible/518 eligible of 2601, optimum (18,38) at
owners (25,28), score (8,8), baseline (14,13), single (10,8).
W38-768 forced 335=31, free owner42: 42 feasible/eligible,
optimum (31,2), score (0,0).
Local independent full literal enumeration of all 294528 pair
keys for the original #907 geometry with only 335 changed
found exactly one pair equality: (43,335)=(42,336).
This checks pair equality, not all old triples locally.
Local literal double-rectangle control: all four assignments
after forcing two moves checked through order 3; only the
two additional companion changes yield uniqueness.

## 2. Necessary repair-set theorem

Fix a certified reference assignment A and explicit finite
domains D_i. Owners outside D are immutable. Forced values are
locked. Nonforced domains contain their reference value.
Distance means Hamming distance from A, including forced changes.

At a complete candidate B, let C be a set of owners such that
every feasible candidate must differ from B in at least one
owner of C. There are three sound certificates:

* Old equality of distinct same-order subsets L,R. Cancel
  common terms. C=L symmetric_difference R. If all these
  coefficients stay unchanged, the equality persists.
* Anchored mass exceeds M. Choose M+1 distinct realized signed
  events (each with its current anchor palette bin). All must
  remain realized in those bins if their old owners stay
  unchanged. C is their union, excluding the free anchor.
* More than F forbidden anchor values. Choose one realized event
  from each of F+1 distinct bins. If all their old owners stay
  unchanged, those F+1 bins stay forbidden. Again use their union.

The old verifier gives a literal GF5 witness or fully verified
coverage; no incomplete old motif list is treated as complete.
The anchored universe is complete by #906/#909's cancellation,
no-singleton and connected-component argument. The union
witnesses are necessary, not sufficient, repair conditions.
No probabilistic independence premise.

At each search node, already changed and forced owners are
locked. All remaining owners hold their reference values.
Branch only on C intersect remaining mutable owners, trying
every nonreference domain value, lock that owner in the child.
Any feasible extension respecting the locks differs on some
branch owner and has a value represented by that branch.
Induction on remaining Hamming radius proves completeness.
Memoizing identical sorted change sets within a radius is safe:
they define identical assignments and identical locked sets.
Oracle results are cached across radii. Iterate radii from the
forced distance up to cap. First accepted candidate at radius r,
after exhaustion of all smaller radii, proves exact minimum r
within the supplied domains and thresholds. No lexicographic
optimum among minimum-distance assignments is asserted.
Exhaustion is scoped to the radius and domain, not global UNSAT.
UNKNOWN stops the entire proof, even if an unexplored sibling
could be feasible. No published candidate on UNKNOWN.

## 3. Implementation and resource contract

Additive Python search, unchanged #880 full native verifier
for every distinct complete candidate, exact #906 unweighted
anchored census and #884 spectrum for final independent anchor
check. Full old verification also before and after the search;
the final old verifier is the same engine as the search guard,
independent of the anchored census, not a second old-key engine.
Per-node old witness symmetric difference; exact event row
and threshold witness representatives; per-radius exhaust/found
ledger, unique-state trace, original domains/forced values,
assignment/source hash, final coverage and 51 allowed values.
Full verified guard requires literal binomial counts.
No change to the #910 pair-rectangle optimizer.

Bounds: n<=768, dimension<=84, radius<=4, 20000 DFS calls
(including memo hits), 64 distinct candidate verifier calls,
600M reserved full key slots across candidate calls (each call
charged all C(n,1)+C(n,2)+C(n,3) regardless of early exit),
50M event evaluations, 200000 signed events. Existing full
verifier caps unchanged. Initial/final independent qualification
and census/final spectrum have their original separate bounds;
the aggregate planned-key counter is not wall time, total RAM,
or an exact comparison count. Timeout of a candidate verifier
returns UNKNOWN; timeout or exception in initial/final/census
qualification aborts without a certificate.

## 4. Falsification and genuine experiments

120 seeded small ternary-domain constraint cases against
exhaustive 3^5 enumeration (including forced values, impossible
cases, multi-owner witness sets); cap and forced-distance
refusals; literal mass and forbidden-bin witness controls.
Native double atomic swap, two disjoint copies of #910's
rectangle: force first change in each, require two companions,
minimum distance four, radii 2 and 3 exhausted, all 51 anchor
extensions independently dense-checked. W32-44 #909 final,
restricted domain 25:{14,18},28:{22,38}; thresholds mass<=8,
forbidden<=8; #910 establishes the expected optimum distance two
in this domain; no claim of global W32 minimum over other owners.
W38-768 original frozen: force 335=31, all 768 owners have
the full 51-value domain, thresholds both zero, radius cap two.
No preselected companion; let literal collision select branch
owners. If complete, proves minimum two over every old owner
and every coefficient, not just #910's fixed pair. Full original
and final old qualification and independent final anchored
spectrum required. If a budget refuses, no minimum claimed.
Hosted test and raw receipts required; no new native execution
locally prior to CI. No W38-1344 continuation or growth claim.

Next: audit actual witnesses and radius proofs. Cache literal
forbidden partial assignments as reusable nogoods, prove
multi-conflict disjoint lower bounds and add exact restricted
multi-owner conditional weighting from #907/#908. Full old
verification is expensive per node; replace with a complete
mutable-touching event census only after independent coverage
qualification. No main, parent, GIO or canonical literature edits;
no new asymptotic ASET exponent, global UNSAT or novelty claim.
