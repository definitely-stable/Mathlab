# Frontier 2026 C3 — structural delta intersection and saturated coefficient stars

**Status:** RESEARCH_INPUT / CONDITIONAL_STRUCTURAL_EXACT /
AUDITED_W38_1344_RECEIPT. Strict child of #901 exact HEAD
`350eb67ec884e1b1c076c32d805fccd1be1724f8`. INDEX 48331001262,
Research 48331001128, specialist 48331001356 SUCCESS; all seven
specialist jobs SUCCESS. Independent review absent. Parallel #902
exact HEAD 915ff71348e6462213eea852e65caa521a5f9538 all three
workflows SUCCESS; its saturation partition census motivates the
separate fixed-pattern cover below, but no sibling merge or dependency.

## 1. Audited parent evidence

Downloaded all six original #901 ZIPs. Local SHA256, byte length and
ZIP CRC matched:
- candidate 16300090358, 40152 bytes,
  e465e982cdf8ebd4e540b82a05f32c546160de271b6ec4471adb62e8b9e08f08;
- shard 0 16300040047, 9053 bytes,
  0690c9800521f1817cfc61538441016222fde521f410e1832361ea5dd2829e94;
- shard 1 16297904792, 9027 bytes,
  a98f76dec26ca50ad5f1b6d1043e42ebc33359b662b978f8e14c9484415494cb;
- shard 2 16299660823, 9056 bytes,
  606cb23a9857a5b9632adab3fbac77796e2c69cb2dd0ab379f66e90a9dc5d306;
- overlap 16299855633, 50626 bytes,
  ec56db4f104910b752f2736a0d6745993fce072a2e3a2656e6e0a984c6c5cd73;
- qualification 16300325727, 145179 bytes,
  c3781180f781ac92edef05b3aec665a02d1100eb9cca8002a68166902c1ed67e.

All separate JSON members byte-identical to their aggregate copies.
Original #900 indices literally equal the first 1280 of #901;
canonical assignment hashes recomputed. The two full-anchor raw
receipts equal the original #900 worker JSON objects. For all
3125 buckets, three raw range ledgers match final six-count rows;
every fresh/scanned/skipped row sum and binomial total checked.
Independent local three-range minimax audit: for every first cut
choose second cut nearest half of the remaining cumulative weight
(binary search with both neighboring positions), yielding exact
optimum 134921803 at 1041,2083. Shard work 134798350,134921803,
134898972. Full counts (1344,902496,403716544), total 404620384.
Fresh (64,83936,55009984), scanned (21,818560,348706560), skipped
(1259,0,0), total work 404619125. Peak sorted delta bucket 18072
(578304 bytes of raw 32-byte keys, not total RSS). All old triples
were still scanned. Overlap AGREEMENT on 1152->1280. Search COMPLETE,
work 175675467. Freeze literal suffix and original identities;
new hosted experiment reconstructs source, recomputes exact delta
census, and fully reverifies 1280 before structural replay.

## 2. Conditional fixed-assignment replay

Old prefix independently verified unique through order 3. Each
column has two coordinates of each of two types, all nonzero GF5
coefficients, checksum 4; distinct original supports. For each
fixed new owner i, let x be its assigned vector. A new pair collision
has x+a = b+c with old b,c distinct, checked for all old a by exact
pair dictionary. After the pair gate succeeds, a new triple
collision is x+a+b = c+d+e with old owners distinct within each side.
If there is a common old owner, cancellation gives a forbidden
pair or singleton equality. Thus after the pair gate it suffices to
consider disjoint old right owners and exclude a,b from the chosen
right pivot. Enumerate every old left pair once. For target
t=x+a+b, select a complete cover of eligible right pivots, subtract
one old vector, and use exact pair-key dictionary lookup; require
distinct right owners. Full three-plane keys compared literally;
hash tables are only indexing, not fingerprints. Any exact hit is
a real collision; return literal owner witness. Otherwise append x,
maintaining all exact old pair records. Induction over largest
new owner proves conditional uniqueness through order 3. Orders
zero through three have different checksums modulo 5.
This is the existing #881 incremental criterion applied to a fixed
assignment, not an independently developed equality engine. It
provides a different verification path from #901 radix-five
sorting/scanning, but shares the search engine's core logic.

## 3. New saturated coefficient-star cover

For one type, suppose target t has six nonzero coordinates R.
Three right owners have exactly six occurrences of that type, so
any representation must partition R into three pairs. No repeats,
outside occurrences or cancellations are possible in that type.
The coefficients on each of the six slots must agree with t.
For each of the 15 unordered pairs {u,v} subset R, let L_uv be the
posting list of old owners having exactly that typed pair with the
two required coefficient values. For any pivot u in R, the five
lists L_uv (v in R minus u) form a complete cover: every representing
triple has exactly one owner using u, whose partner v is in R.
They are disjoint because each owner has exactly one pair of that
type. Therefore the minimum of the six star weights is valid.
If W=sum_{u<v}|L_uv|, then sum of star weights=2W and min<=W/3.
This is a count bound for the saturated type, not a claim that five
lists always beat the parent's six-list or single-coordinate cover.
In the uniform cost case five lists cost 5K versus six lists 6K.
Do not apply the star lemma for unsaturated types: there may be an
outside partner or cancellation.

Evaluate all parent #881 singleton and typed four-of-six candidate
covers exactly as before. If no cover is empty, evaluate all six
stars per saturated type using 15 dense direct typed-pair/value
posting accesses and 30 cost additions. Select a star only when its
cost strictly beats the current best; parent wins ties. When both
types are saturated either type provides a complete cover. Exact
residual total and typed-weight tests unchanged. Pointer table
references existing unordered_map vector objects (references stable
under rehash), no duplicate owner postings. At most 25*d*d pointer
slots, d<=84; explicitly separate from quadratic pair records.
For each *accepted* target, raw visits equal the chosen complete
cover size. Consequently, on any accepted fixed replay, raw visits
are never greater than parent, and every selected star saves at
least one visit. For early rejected targets, actual visited counts
depend on witness order, so no monotone actual-visit claim there.
Parent baseline cost is recorded on each target even in star mode;
per-owner comparison must agree with actual parent-mode visits.
No monotonicity of residual lookups, total operations or time is
asserted. Extra 15/30 probes/additions per evaluated saturated
type may dominate the saved visits. No default-policy promotion
without credible measured benefit.

## 4. Bounded replay and actual experiment

No new W38 growth. Use exactly the audited assignment 1280->1344
to avoid changing both algorithm and input. Requalify full 1280
via #900 full sharded verifier; compare original #901 independently
recomputed census to frozen totals. Native fixed replay modes
parent and star use the same exact #881 equality engine and same
trusted anchor, each max 902496 pair records, core budget
200000000 (pair gates + triple targets + candidate visits),
300 s subprocess timeout. Separate extra star access cap
1700000000; star additions=2*accesses, at most 30 accesses per
target. Parent selection overhead, index setup and all hash/key
costs are not bounded by the core counter; no wall-time or total
RAM guarantee. Do not compare unlike units directly to #901 scan
counts. Full accepted replay must exhaust exactly
C(1344,2)-C(1280,2)=83936 pair gates and
C(1344,3)-C(1280,3)=55009984 triple targets.
Per-owner cumulative counters, literal witnesses on collision,
source/assignment/anchor/native hashes and resource policy bound
the trusted execution. UNKNOWN cannot qualify. A claimed anchor
object is not by itself a proof; hosted execution actually runs
full verifier. Conditional certificate not a Byzantine proof.
Full coverage (1344,902496,403716544), no exhaustive old triple
stream in the structural step. Old full anchor requalification
still enumerates old triples. Keep #901 scan verifier unchanged.

Five new test methods: exhaustive 15 matchings and 32768 binary
edge weight vectors; deterministic forced improvement on certified
14-owner instance (one target parent cover cost 1, star cost 0);
exact budget boundaries; literal dense pair/triple/cross controls,
random fixtures, no-new case, invalid old-only anchor; corrupted
anchor/parser/ledger controls; frozen 1344 source/assignment.
Local work: six-ZIP audit, exact minimax enumeration, literal
dense forced fixture, exhaustive matching/binary weights; no new
native local execution. Hosted controls then actual full-anchor
and fixed 1344 comparison. Raw two-mode receipts and diagnostic
single sequential timings exported; not a controlled benchmark.
No new >1344 certificate, speedup, asymptotic ASET exponent,
global UNSAT or novelty claim. Main, GIO, parent, sibling and
canonical literature unchanged. Exact-head Research, INDEX,
specialist and independent scientific review required.

Next: audit actual per-owner savings and separate selection costs.
If extra cost dominates, STOP default star promotion and pursue
earlier cost cutoff or support-structural partition join instead.
If counts justify further work, compare a controlled repeated
native A/B and integrate #902 saturation/exception decomposition.
Do not substitute finite prefix growth for the open uniform
mathematical bound.
