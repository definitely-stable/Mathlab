# Frontier 2026 C3 — exact lazy coefficient-star selection

**Status:** RESEARCH_INPUT / CONDITIONAL_EXACT_COVER_CUTOFF /
DEFAULT_PROMOTION_BLOCKED. Child of #904 exact HEAD
`20235883e14ea3104629c5a17be169cf21ca0eb1`. Research 48380136558,
INDEX 48380136677, specialist 48380136716 SUCCESS; controls
148575588360 and fixed-replay 148575759608 SUCCESS.
No independent review. Parallel #903 exact HEAD
37292d7486824feed831713d0a5505f0d2d379e9 all three CI SUCCESS;
its connected signed-flow and HYP-105 crosswalk is not merged.

## 1. Audited evidence and decision

Original #904 ZIP 16320839636, 23480 bytes, SHA256
1d6126868548b683b7ffcf0c44ee16c88760e788dabd6c93203d12ab45e59806,
CRC valid, sole structural.json. Original #901 ZIP 16300325727,
145179 bytes, SHA256
c3781180f781ac92edef05b3aec665a02d1100eb9cca8002a68166902c1ed67e,
CRC valid. Compared all 1344 literal indices and both full-anchor
raw receipts/aggregate against #901. Recomputed canonical assignment
digest and all 64 cumulative pair/target counts, monotone cover
cost relation and final counter identities. Both #904 modes
COMPLETE, AGREEMENT with prior conditional full coverage
(1344,902496,403716544). Freeze exact identity, final ledgers and
canonical per-owner step digests in baseline JSON.

Parent: 108133861 visits, 3615419 residual lookups, 163227781
core work. Star: 77308467 visits, 3090879 lookups, 132402387
core work. Saved 30825394 visits (28.51%), but 546801930 extra
posting accesses and 1093603860 additions. Savings per added owner
208224..1055096. Diagnostic elapsed 32.624181634 vs 39.113852286 s;
single sequential run, not a benchmark. NO-GO for default promotion.
GO for eliminating avoidable selection overhead, not for changing
the exact witness/equality algorithm.

## 2. Exact incumbent cutoff theorem

For a saturated type the six stars are five nonnegative edge
weights each. Parent incumbent has cost C. Evaluate stars in the
same vertex order as #904; within each star use the same increasing
partner order. If a partial sum is >= current incumbent, remaining
nonnegative weights cannot yield a strict improvement, so abandon
that star. Otherwise finish all five edges; update only on strict
improvement. Induction over the six stars proves identical minimum
and identical earliest winning star (parent retains ties). If
incumbent is zero, all remaining stars can be skipped. With two
saturated types retain the original type order and same incumbent
between them. An unordered edge occurs in exactly two stars;
cache its posting pointer at first use, then reuse it. Loaded-bit
mask protects uninitialized entries, no stale pointer across targets.
For each evaluated type at most 15 distinct accesses, at most
30 additions, and accesses <= additions <= 2*accesses. This
never increases either counter versus exhaustive selection on the
same target, and preserves chosen lists and their order. The
existing parent covers, typed tests, full exact key comparison,
literal witness and append rules remain unchanged.
No universal runtime win: added branches and cache bookkeeping
may exceed the saved accesses. No new asymptotic ASET bound.

## 3. Falsification and timing policy

Independent local exhaustive enumeration: all 32768 binary
edge-weight vectors and seven incumbents (0..6), 229376 cases;
same cost and winner, all bounds PASS. Aggregate lazy counts
2259852 accesses and 3497841 additions over this synthetic grid
(including zero incumbent); not a prediction for W38.
Hosted tests rerun this oracle, add larger weights, zero optimum,
original native #904 comparison on accepted 14-owner fixture
and no-new case, identical pair/triple collision witnesses,
exact work/selection/pair refusal boundaries and altered anchor/
receipt checks. Rerun original #904 suite. Native adaptation and
adapter additive, original #904 unchanged. New native not locally
run. No new construction growth.

Benchmark: fully reverify 1280 once via unchanged full sharded
engine. Identical fixed 1280->1344 input in all three modes:
parent, exhaustive star, lazy cutoff. One warmup per mode,
three measured rounds with cyclic order, sequential on same
runner. Compile/full anchor outside timing; subprocess launch,
index construction, replay and Python validation included.
Require each repeated receipt identical, baseline counters and
64-step digests match #904 exactly, cutoff counters identical
except selection accesses/additions; both can only decrease per
owner. Export raw nanoseconds, medians, min/max, run order,
runner platform and receipts. No speed threshold in correctness
CI, no claim of cutoff speed before actual evidence. All caps
unchanged (200M core, 1.7B star accesses, 902496 pair records,
300 s per replay). Separate resource costs and no total RSS or
hardware-independent speed guarantee. Trusted full anchor and
pinned workers, not Byzantine proof or independent equality
engine relative to search. If cutoff is slower or inconclusive,
keep parent default; if convincing, require independent repeat
before any promotion.

Next: inspect actual savings and timing spread; if selection still
dominates, pursue cheap screening of saturated cases (or structural
partition join) rather than blindly adding covers. #903 opens a
separate path toward a uniform exceptional-motif bound; integrate
scientific results with explicit hypotheses, not just finite growth.
No main/parent/GIO/canonical literature mutation; independent
scientific review and exact-head CI required.
