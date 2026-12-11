# APP-GIO-02A.1 — recursion lifetime isolation, exact frozen replay

**Status:** RESEARCH_COMPARATOR / CLASSICAL_IMPLEMENTATION_FIX /
NO_DEFAULT_PROMOTION / NO_RUST_GO / NO_NOVELTY.
Strict child of #914 at f885eaf93af013cfc3be55fa23ac934bc75c72df;
all 3 exact-head workflows SUCCESS: specialist 48776452669,
INDEX 48776452745, Research 48776452654 (all 5 jobs SUCCESS).
#911 remains draft, no independent scientific acceptance recorded.
No parent/main/GIO/C3 changes.

## Original evidence audit (not a rerun of timings)

Original GitHub artifact 16519855465 downloaded to local container:
7042 bytes, SHA256
877a37e86cfaa2ada915d17cba6df55b7ae6942fd0ac5f464cae5ac8e3b8226a;
matches GitHub metadata. ZIP CRC verified, exactly one member
app-gio02a-report.json, member SHA256
11875e13c1c0e5ca3fd9baf4f66b8022330fbb72cc177143c028dc4b441ffb7c.
Independently parsed all 32 raw rows (4 cases * (6 timing + 2 memory)).
Recomputed setup medians, 42-sample p50 and nearest-rank p95, traced
peaks and summed update postings; exact digest and final-count equality,
full per-step state/hit equality and posting dominance, repeat ledgers
including memory runs. This audits consistency, not independent
enumeration of all output IDs (the original report stores hashes).
Freeze 4 output and 8 full ledger digests in the new replay driver;
the raw ZIP remains upstream and is not copied into git.

## Root cause and minimal experiment

In #914, a nested function visit references its own enclosing cell:
function -> closure tuple -> cell -> function. It also retains hits,
anchor, support and neighbor closures, the latter capture self, overlay,
changed and meter. The recursive self-reference can retain unreachable
objects after search return (or budget refusal) until cyclic GC.
Python CPython 3.12 docs:
https://docs.python.org/3.12/library/gc.html
https://docs.python.org/3.12/library/tracemalloc.html
A reference cycle is not necessarily a permanent memory leak. Its
quantitative impact depends on collector scheduling and other allocations.

Change precisely the recursion binding: visit takes a callable recurse
as its first parameter; recursive invocation recurse(recurse, ...) and
entry visit(visit, ...) avoid capturing the visit binding. No changed
frontier selection, sorting, scan order, predicate, budget, state update,
or hit materialization. No gc.collect in implementation. No production
GC settings modified.

**Equivalence proof:** both execute the same root arguments and same
ordered child arguments at each node, with identical predicates and
meter ticks. Induct on remaining depth, then on the ordered siblings.
Every tick and hit occurs in identical order. Therefore not only exact
complete result and ledger but also first exhausted budget and refusal
ledger match for every budget under ordinary single-writer execution.
No stronger concurrency, RSS, or durability claim. Unlike the parent,
the fixed function does not capture itself; recursion argument exists
only in active call frames. On normal return or caught _Limit in the
parent apply, absent external references, this particular self-cycle
cannot keep the search state alive. Python implementation-specific
refcount behavior is checked in hosted CPython 3.12, not promised for
all runtimes.

**Causal positive/negative control:** with automatic cyclic GC disabled
after explicit collection, drop all strong external references to a
direct anchored hit set and engine; #914 weakrefs remain live, fixed
weakrefs are dead; explicit gc.collect releases the #914 references.
Repeat engine lifetime after budget refusal. Restore prior GC state in
finally. No byte threshold as correctness gate. Exhaustive K4 states,
256 fixed-seed mixed batches, literal oracle, full result and postings
index equality, every sub-complete cap value on one fixture plus exact
boundary retry.

## Matched measurement protocol

Re-use #914 workload and run()/summarize() unchanged:
same setup, 14 updates per trace, fixed explicit budgets, same digests.
Parent A, canonical B, lifetime C, warmup each and 3 cyclically rotated
rounds, 42 update measurements per case/algorithm. Independent memory
run per algorithm reproduces #914 whole-trace tracemalloc method.

Separate instrumented phase measurement per algorithm with automatic
cyclic GC on and off (bounded same trace), no timing inference from
tracing. Record current traced bytes immediately before apply,
reset_peak(), peak/current with result live, current after result drop,
and current before/after explicit final collection. Record full
per-step ledgers and exact output digest on these diagnostic runs too.
These numbers include base state, interpreter bookkeeping, output
construction and other traced allocations; differences do not precisely
attribute exclusive bytes to search frames/index/output. GC-off is a
causal diagnostic, not a deployment suggestion. Restore GC mode.
Whole-process RSS, native allocator bytes and true production traces are
still unmeasured.

**Decision:** accept only exact frozen outputs/ledgers and lifetime
control; compare normal-GC peaks and timings separately. No automatic
promotion on a single runner or improved one-case peak. If regressions
persist, next A.2 isolates frontier/counter copy costs and live output
retention with in-place reversible DFS or explicit stack; no conflating
with cycle fix. If satisfactory, proceed to APP-GIO-02B count-only
contract with combinatorial factorization; derive exact created and
removed counts separately, not only signed difference. Isolated
identical-support classes provide a tractable first proof but not a
general hypergraph counting theorem. Later weighted GF5 motifs must
separately check signs and disconnected cases; no Rust GO before
same-output external baselines and measured benefit.

## Acceptance

New additive specialist + existing Research/INDEX exact-head success,
original artifact audit, raw replay receipt and separate scientific
review. No merge or default selection authorized here.
