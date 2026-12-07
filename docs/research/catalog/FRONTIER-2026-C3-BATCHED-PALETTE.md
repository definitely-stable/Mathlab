# Frontier 2026 C3-batched-palette — exact projected forbidden-pattern extraction

**Status:** RESEARCH_INPUT / EXACT_BATCH_GATE / BOUNDED_FINITE_COMPARISON. Parent #877 exact head df156ed67837a0beeb2e8ba4ad7a082f600dbfd0; 37/37 prior current-head workflows SUCCESS. Related #793, #794, #795, #169/#176. Main last verified f42aa108a2f9e15dadebf5c45fa4923cc435742b. No full W38 witness, asymptotic ASET exponent, external theorem or Lean claim. New hosted CI and independent scientific review pending.

## 1. Exact complement projection

Let the accepted original prefix have all distinct-subset sums through size 3 unique, as in #875/#877. Fix a new distinct weight-four support S, in its original slot order. Let pi erase S, retaining all other coordinates. Let I2 be the list of exact old pair sums with the two distinct original IDs attached. Group all I2 by pi(q); do not identify their full keys or owners. Any q in a fixed group has fixed total sum 3 mod5, so its four missing residues have a fixed sum. There are exactly 5^3 possible four-tuples, hence at most **125** pair keys per group by prefix pair uniqueness. The cap is independent of geometry, dimension, and N. This is a key-fibre bound, not a bound on the number of sixsets.

For a new pattern x supported on S, a disjoint 2v2 collision is precisely x+c=q with c an old singleton and q an old pair disjoint from c. The necessary outside equality is pi(q)=pi(c); for each matching pair the unique candidate is x=q-c. Extract its four S coefficients and retain it iff it belongs to the 51-pattern palette (all nonzero and checksum 4). This is sufficient because all outside residues cancel.

For a disjoint 3v3 collision write x+p=q+c, where p and q are old pairs and c is an old singleton, all five old IDs distinct. Given p and c, query the group at pi(p)-pi(c). For every matching q reconstruct the unique x=q+c-p on S. Require the exact palette and five-ID distinctness. If true, record the pattern and a literal signed witness. Conversely every disjoint 3v3 involving the new owner has this representation. No triple dictionary or separate per-pattern query is needed. If a collision between two distinct size-2 or size-3 subsets shares owners, cancel them: a one-column equality is impossible on distinct supports, and a remaining 2v2 or 3v3 is covered by the disjoint cases. Thus the complement of the extracted forbidden set is exactly the set of prefix extensions, conditional on the prefix invariant. This is not a test of old triple uniqueness on its own.

## 2. Adaptive required-coordinate pivot

For fixed p and unknown x, every old positive triple summing to x+p has nonzero target at each coordinate of
    R(p,S)=(supp(p) minus S) union (S minus supp(p)).
Indeed outside S the target is p, and at a zero p coordinate inside S every valid x is nonzero. Any representing triple must contain an old column through EACH such coordinate. Choose the shortest old support posting among R; enumerate only those possible pivots c. The other two old owners are supplied by the projected pair group. This cannot miss a collision because every triple has at least one such pivot. If R is empty (supp(p)=S), enumerate all old columns. There are at most 125 such p because they project to zero. If the projected residual has weight greater than 8, no projected pair can match; discard that query exactly. No assumption about nonzero values on S where p is already nonzero, and no value posting filter at those coordinates. A pair with outside projection zero is explicitly tested.

At most C(n,2) projected pair records, O(n) columns/postings and an output of <=51 patterns with witnesses. For a fixed-width bounded representation storage O(n²) records; arbitrary ambient m still costs O(n² m) bits for dense keys. For maximum coordinate load D, posting visits <=D*C(n,2)+125*n, because the all-owner fallback occurs only for <=125 p. Each group yields at most 125 rows, so total fibre visits <=125*(n+posting visits). Build projection groups once per S, not once per palette choice. These bounds count operations, not wall time; exact hash membership has expected constant lookup, not worst-case constant. The previous #877 can stop after its first valid pattern; batch scans the entire domain, and may be slower for finding only one extension. No universal acceleration or lower time exponent is proved. The relevant comparison here is full forbidden-mask extraction.

## 3. Independent finite observations

Reconstructed genuine prime-field geometries W32/W33 with the existing correlated maps independently, froze prior W32/W33 certificate prefixes, enumerated all old pair/triple keys with exact radix-five integers (dimension <=20, exact within binary64 integer range), and compared every candidate's direct stored-triple lookup with a separate JavaScript projected join. Results:

| instance | n old | pairs | projected groups | max fibre | posting visits | projected lookup attempts | matched fibre rows | direct stored-index membership queries | forbidden |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| W32 |44|946|939|2|13278|13201|240|36177|29|
| W33 |79|3081|3080|2|26726|24995|5|159364|2|
| W33 |159|12561|12554|2|299910|296533|147|460294|27|

All 153 individual candidate classifications agreed. Query counts measure different operations; the direct oracle requires cubic storage and these are NOT runtime speedups. Existing next-pattern indices 13,34,48 respectively are all allowed. The exact forbidden masks are frozen in the method card and tests; no new full geometry coefficient assignment claimed. This is independent finite JavaScript evidence, not local execution of the committed native binary.

## 4. Implementation and acceptance

Python reference `frontier_c3_batched_palette.py` returns the complete mask and one literal disjoint signed witness per forbidden pattern. Native bounded GCC C++17 `frontier_c3_batched_palette.cpp` uses exact three 128-bit planes, full equality on projected keys, owner-ID checks and 125-fibre bound, explicit N<=5265,m<=128. Both require a certified old prefix; the frozen-prefix adapter checks supports and pair uniqueness but not old triple uniqueness. Native output witnesses are independently verified coordinatewise in Python. Native budget counts posting and matched fibre visits; projection builds, empty queries and insertions are not all charged, so it is NOT a wall time or memory limit. On exhaustion returns UNKNOWN, no complete mask. Python raises explicit BatchBudgetExceeded. No claims of global UNSAT from a blocked prefix or from UNKNOWN.

Hosted tests compare full masks against independent exact radix-five pair/triple index for all three frozen observations and small sequential actual GQ prefixes against #875; include a zero-projection pair, literal witness and repeated-owner checks, malformed input/budget checks. For bounded W34 and W38 final-prefix queries (424 old owners), verify a returned allowed candidate and (when present) a forbidden candidate with the separate #877 radix-five sorting verifier. These are future hosted execution gates, not already observed full W34/W38 mask counts. Preserve prior source maps/IDs and all existing tests.

## 5. Next gate

Use complete masks to measure the fraction of all 51 patterns blocked along prefixes, classify which actual signed trade types account for blocking and when all patterns are forbidden. For first-acceptable search use hybrid dispatch only after measured evidence (individual first, batch after enough failures); compare same input/owner order and identical acceptance outcomes. Need an independent partitioned or projection-based full W38 verification route; no complete W38 or uniform extendibility. Do not equate complete local masks with global CSP feasibility. No main/GIO or canonical literature mutation. Independent mathematical review and exact-head hosted CI mandatory.
