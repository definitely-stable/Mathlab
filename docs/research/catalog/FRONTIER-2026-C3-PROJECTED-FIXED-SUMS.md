# C3-projected-fixed-sums — exact alternative block compiler

RESEARCH_INPUT. Strict child #915 c3ff5aa4a9ed68ccd518bb34adcfd7d60126a88c, all three exact-head CI SUCCESS.
Original #915 artifact16519828373 ZIP SHA256 ecdbb0f045418674caf3366d78813ac7cfc23cd3e5f2f0521cd89036c9dcfbfb and CRC rechecked.
Concurrent #916 uses structural rooted census. This is a separate
coefficient-aware alternative from the same frozen parent; no merge
or overwrite of sibling. No default promotion.

For mutable block R (<=4), complement B fixed. Store all literal
subset sums of B of orders 0,1,2,3. Check uniqueness per order;
checksum separates orders. If complement collides, reject block.
For each active subset M of R and signs s and order t=2,3, define
a=t-#positive variables-anchor_positive, b=t-#negative variables.
Skip negative sizes. Old-only choose least active variable positive;
anchored orient anchor positive and enumerate all signs of M. Anchor
takes any value in specified target set (empty means old-only).
Let U be active support union, plus anchor support if anchored.
Fixed sums L of size a and Q of size b must agree outside U.
Group exact projections, join matches, dedup full differences Q-L.
For anchor subtract all compatible anchor values whose projection
outside active union matches difference. Exact signed 2+2 MITM
compiles residual targets to forbidden mixed-radix subtuples.

Fixed subsets may overlap: a realized equation gives distinct
order-t subsets since active owner/anchor on exactly one side;
cancel common fixed owners. Remaining equality is disjoint and
order <=3; order1 impossible for distinct supports. Conversely any
disjoint realized equality is generated. Cancellation preserves
active mask and sign up to global reversal, so dedup bad-subtuple
relations coincide with #915 for full palette unless a constant
obstruction terminates compilation. Counts are not event multiplicities.
No full motif enumeration. Exact finite lex search or exhaustion.
Independent full old and target spectrum qualification.

Six 64-bit words, 16 nibbles per word, d<=84, n<=160. Each digit
sum <=8; add3 detects >=5 without carry; subtract5 times bit3.
Negation 5-a per digit then reduction. Hash equality exact array.
Fixed sum cap700k per block, projection match cap50M, work400M,
search100M. Work charges sum rows, projections, joins, differences,
targets, relation allocation, half rows/index/probes/joins; not
sort comparisons or walltime. UNKNOWN no partial result. Parent
may be cheaper for dense small geometries; compare measured work
only within defined units, not timing claims.

W32-44 block(1,4,15,35) full palette compare all16 forbidden counts
and lex solution to #915. Random literal Cartesian full/subset/empty,
old and anchor constant, boundary15/16,63/64,79/80,83, exact caps.
Independent local PG(3,3) W33-159: 37 events,27 bins; explicit
packing11 (55 distinct old owners) proves >=11 changes needed
for all palette. Concurrent #916 reports sharper exact structural
tau12, independent audit separate. Target p3 two disjoint witnesses;
full-domain block(24,47) qualification if successful proves minimum2
for target3, not full palette. Independent #903 event oracle and
#880/#884 checks. No ASET exponent, W38 growth, scientific acceptance.
