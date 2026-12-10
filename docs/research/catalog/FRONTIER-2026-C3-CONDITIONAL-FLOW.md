# Frontier 2026 C3 — conditional nonzero flows and exact expectation descent

RESEARCH_INPUT / CONDITIONAL_FINITE_CONSTRUCTION. Strict child of #906
exact HEAD 9c34e3328c7a6c2bfed7347cb236b73659b927fd; Research 48397934917, INDEX 48397934896,
specialist 48397934958 SUCCESS. Parallel #905 untouched.

## Conditional forest bijection

For one signed motif of m=4/6 owners fix arbitrary owner palette
values. Use signed nonzero variables y=sigma*x on remaining owner-
coordinate incidences. At free owner demand 4sigma, at coordinate
demand sum of fixed signed currents (negate coordinate equation).
Use oriented owner->coordinate matrix, owner +1, coordinate -1.
Isolated coordinates must have zero residual demand. Every component
of the free graph must have balanced total demand. Choose a spanning
forest. Non-tree currents are free in GF5*, tree currents are uniquely
forced by leaf elimination. Thus every assignment occurs exactly once;
reject zero tree currents. Affine dimension E-V+c for graph including
isolated vertices; bound 4^dimension and 51^free owners. Component
demand balance is necessary, not sufficient for nonzero currents.

Precompute each tree current as affine expression of chord variables.
Check nonzero as soon as its last dependency is assigned, prune branch.
At leaf extract actual pivot's four unsigned currents and palette ID.
This yields all 51 conditional counts at once, not 51 independent
searches. Arbitrary fixed owners may disconnect residual graph;
no connectedness premise for residual. Exact integer arithmetic,
no full assignment materialization, no Fourier reuse. Compare all
unconditional histogram totals to #903/#906 and partially fixed
counts to literal palette enumeration. One solve counts one event;
node cap counts visited recursive states, checks counted separately
(up to 4*24*(nodes+solves), graph setup bounded per solve). No
walltime or asymptotic improvement claim.

## Exact descent

For supplied complete signed event universe E, conditional mass
Phi=sum C_e/51^f_e. Common integer scale 51^6, within uint64 since
<=200000 events and 51*200000*51^6<2^64. Fixing free owner i splits
each affected event count into 51 disjoint counts. Sum of histogram
equals previous C_e. Unaffected event contribution unchanged; sum
of 51 scaled candidate potentials equals 51 times current potential.
Choose minimum, preference if tied else least palette index. Select
owner with most positive-count incident events (tie least ID).
Zero-count events remain impossible under further fixing; skip them.
Once no positive event contains a selectable owner, fill remaining
owners by preference. Fixed owners never changed. Terminal mass
recomputed by independent literal GF5 evaluator for every event.
No assumption that initial fixed old assignment is certified.

All-free initial weights inherited from complete #906 universe,
per-event conservation rechecks every positive event encountered.
For partial initial fixed map compute exact counts directly by
forest. For a full assignment Phi integer; if initial Phi<1,
final zero. With one common anchor left free, Phi=M/51, M integer;
if 51*initial Phi<1, final all 51 patterns safe for supplied anchored
events. Does NOT guarantee old-only uniqueness. A complete global
universe can be composed by assigning every motif to maximum owner
and running #906 on each prefix; no duplicates, completeness follows
from each anchored census. Small owner cap only; no global scaling
claim. Disjoint 2/3 trades suffice for subset sums <=3: checksum
separates orders, cancel common owners; distinct weight-four supports
exclude order1 equalities. Thus zero complete global mass certifies
all such subset sums.

## Qualification

Separate explicit node/solve/event limits, UNKNOWN no partial
assignment or mass; timeouts raise. Histogram checks original
Fourier and literal up to 3 remaining owners, positive branches,
incompatible residues, disconnected residual, cross-word coords.
Small actual W32 complete global universe and independent Prefix
verification; fixed W33-79/W38-768 full anchored spectra compared
to #903. W38-768 all-free deterministic descent with anchor free,
old preference frozen assignment, exact terminal all-palette check.
Separate old-only pair diagnostic, not independent full verification
or W38 extension. First specialist run 48574577550 (4/4 SUCCESS)
constructively attained zero anchored mass at W38-768 from all-free
expectation 51961142/17596287801, 64 active steps, 36 old changes,
but old pair equality (43,335)=(42,336) was found. This is a concrete
NO-GO for treating the result as a certified extension. W32-12 global
955 signs, exact expectation 143384767/17596287801, final zero;
independent JS exhaustive support/weight census agrees. Follow-up
qualification adds full literal subset checks on W32-12, a locked
positive terminal control, malformed native histogram guard and
canonical JSON receipts containing full assignments, 51-score ledgers,
event universe, supports and literal old-pair falsifier. No new ASET exponent, no unconditional global
theorem, no parent/sibling/main edits. Exact-head gates and
independent scientific review required.
