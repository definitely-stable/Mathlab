# C3-factorized-wide-block — sparse exact constraints up to eight mutable owners

RESEARCH_INPUT. Strict child #916 20e9cf6384ea3bd9338425371056f09e234b8ac8, all three exact-head CI SUCCESS.
Sibling #918 c27cb142cd1384585727a4f417f973bac2e07ed6 all three SUCCESS.
Original #916 artifact16526545238 and #918 artifact16525632780 ZIP SHA256,
CRC and all five member hashes rechecked. Same certified W33 incumbent.
No sibling merge or overwrite; structural parent chosen for wide arity.

## Residual minimum certificates

W33-159 incumbent after changes 24:37->3,44:5->29,45:12->3,119:31->10
has 18 anchored events and 35 allowed values. Eight pairwise disjoint
literal old-owner sets PACK in tests require >=8 further changes.
R=(8,26,32,34,46,64,109,136) hits all18; exact structural tau8.
Original tau12 compact disjoint subfamily certificate inherited #916,
independently checked again on literal original witnesses. R disjoint
from the four original changes. If full all-palette repair on R succeeds,
distance8 from incumbent and12 from original, both globally minimal
for this finite geometry/anchor. If no solution, only this fixed block
and domains excluded; no assertion about other eight/12-owner sets.

## Wide exact compilation

Preserve #916 canonical rooted old and anchor motif enumeration. Any
old collision uses <=6 active variables, anchored <=5, even when
mutable block has eight. For each active signed set canonicalize by
global reversal (least active owner positive). Exact target dedup with
cap. For active owner j, its private coordinates are S_j minus union
of other active supports. Signed target fixes these digits, so filter
domain by exact private projection posting. Empty posting implies
unreachable target; other coordinates still checked by exact equality.
For each target choose split of active owners minimizing max product
of filtered domain sizes (then sum, then mask); both halves <=3 owners,
thus <=125000 half assignments, not 50^8. Enumerate halves exactly,
join complementary GF5 sums. Store only actual forbidden mixed-radix
indices in sparse sets per mask; exact hash equality, no approximation,
deduplicate repeated witnesses. Products fit uint64 (50^8<2^64).
No dense eight-dimensional table. Counts per mask equal #916 for
same <=4 block, canonical sign/private filtering change target/probe
counts but not relation cardinalities.

## Factorization and search

Build components from all nonempty compiled relation scopes, including
isolated variables, NOT from initial literal witness graph. Each
constraint belongs to exactly one component, so satisfiability factors.
Lexicographic assignment within each component yields global lex first
solution. If all variables but one of a scope fixed, exact sparse
membership tests remove values that close a forbidden tuple. Empty
candidate domain prunes. Forward checks are sound, full DFS complete.
No claim of decomposition if all variables connected. Independent
Python component reconstruction validates receipt. Initial/final
full old #880 and all-palette #884 gates mandatory for success.
NO_FEASIBLE scoped only; UNKNOWN on caps no assignment. Separate caps
300M census nodes+scans,10M signs,500M compile work,100M search work,
1M distinct targets,2M distinct forbidden tuples. Work charges
target insert attempts, private posting rows/probes, split candidates,
half rows/index/probes/joins, component scans; not all setup/hash
costs, no walltime claim. Search counts states, candidate tests,
relation membership probes. Native 128 coordinates; certified <=84.
No global ASET bound, W38 growth or independent scientific acceptance.

## Qualification

Two independent atomic swaps, component split and cap boundaries;
small literal Cartesian differential up to8 variables and cross-word
128 layout; exact W32 parent relation cardinalities and solution;
W33 incumbent all51 target and all50 nonbaseline values for each R,
literal packing and original structural certificate. Record full
scope counts, arity histogram, components, private filter and search
ledgers, final assignment and independent verification. If scoped
negative, retain evidence, do not claim global impossibility.
