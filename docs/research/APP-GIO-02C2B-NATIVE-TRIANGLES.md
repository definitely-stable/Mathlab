# APP-GIO-02C.2b — pinned native dynamic triangle comparison

Status: RESEARCH_COMPARATOR / EXACT_RESTRICTED_SUBMODEL / NO_SOTA /
NO_DEFAULT_PROMOTION / NO_RUST_GO. Strict child of #935 at
930323d9ca432db7c4424c7fbe77362a6c9cd4f7. Parent exact-head workflows
all SUCCESS: Triangle 49010474947, INDEX 49010475002, Research
49010474887 (5/5 jobs). Parent original ZIP 16632072486 reverified:
33119 bytes, SHA256 ff26fa5906cf2e785edb22199c97cf92f1ce478026a657e9bfa9e223e7056ae0,
CRC PASS, member SHA256 ffb5b4b39bf5a5e2c719994d0e8260ef7046aa162b87076b8a7958cdd5882ef2.
No parent or main edits.

## Exact upstream provenance and maturity

Use released dynG 0.3.0, not moving main or development docs.
GitHub tag v0.3.0 resolves to c74fe714d855f519f08c4dbac1dc69cd7c2efc24.
Pinned source API:
https://github.com/dyng-dev/dyng/blob/c74fe714d855f519f08c4dbac1dc69cd7c2efc24/python/dyng/triangle_delta.py
and graph.py, batch.py, resources.py at same ref.
PyPI https://pypi.org/project/dyng/0.3.0/ publishes CPU wheel
dyng-0.3.0-cp312-abi3-manylinux_2_27_x86_64.manylinux_2_28_x86_64.whl,
SHA256 a45fc87697dcd4aa2f74da0dd733f936104460900d8c8532695f56f00a890671.
Pin NumPy 2.2.6 CPython 3.12 manylinux x86_64 wheel SHA256
fd83c01228a688733f1ded5201c678f0c53ecc1006ffbc404db9f7a899ac6249.
Retain NetworkX 3.6.1 and original wheel hash. CI must actually install
these wheels using pip --require-hashes --only-binary=:all: --no-deps;
no silent substitute or source build. Record versions and show_config.
Tag and wheel are independently pinned; not claiming reproducible
source-to-binary attestation. Local container could not retrieve the
dynG wheel; specialist hosted workflow is execution gate.

Upstream labels triangle_delta teaching material, not tuned research
algorithm (https://dyng-dev.github.io/dyng/algorithms/triangle_delta.html).
It is a real native C++ implementation and valuable external dynamic
baseline, not proof of best known performance. C++ source build,
OpenMP/GPU, latest 0.4.x, external hypergraph predicates and real temporal
streams are NOT qualified by this slice.

## One mixed call versus two monotone calls

The pinned Python source exposes Stats.triangles_removed,
triangles_added, deletions, insertions, frontier_visits; update() changes
the native graph and count. It counts changed old/new triangles via
minimum changed-edge ownership. Unlike a net-delta-only engine, its
mixed-batch stats can be directly adapted to exact stable-edge churn.
For effective D=E0-E1, A=E1-E0, every old triangle not preserved
contains at least one D edge, every new triangle not preserved
contains at least one A edge. Unique ownership counts each once.
The two sets are disjoint as triangle identities; common identity
sets equal T(E0 intersect E1). Therefore R=triangles_removed,
C=triangles_added, P=before-R, after=P+C. Verify native result.count
and version, exact effective counts, frontier visits and no fallback.
Do not infer R=C=0 from affected==0: count may be unchanged despite
nonzero churn.

Two-phase control calls the actual same native routine on D only,
then A only; skip empty phases. These calls have identical exact
output by #935 phase ownership theorem. One call for mixed effective
edits versus two for phased. Verify all five fields, not just net.
No-op bypasses native invocation. No measured speculative execution.

## Bounded comparable domain and adapter costs

Same simple undirected stable endpoint-ID final assignments as #935.
The native comparator additionally rejects vertex labels >=1,000,000
before native calls. This bound ensures C(1,000,000,3)<2^64 and
int32 vertex IDs fit, with int64 edge offsets. It is not a storage
capacity or latency guarantee. Dense native vertex storage can retain
isolates up to the largest seen vertex ID, unlike edge-induced maps.
Start with one isolated vertex, permit automatic native growth; no
future max-ID lookahead. Explicit compact layout, sorted rows,
set semantics, no parallel edges, unweighted, no transpose,
sequential resources, CPU-only. No multithread or GPU claim.

Maintain a shadow set of canonical edges solely to normalize effective
edits and validate native snapshot symmetry. This is additional
adapter state, not free preprocessing: all membership tests, array
conversion, native calls, stats validation and set updates inside
timed apply; all shadow/native memory included in RSS. No shadow
triangle counting or substitute implementation. Native graph snapshots
via edges() outside measurement; verify exact symmetric stored graph
against shadow, no loops/duplicates. Native arrays use int32.
All invalid input rejected before calls. On native or post-native
validation exception poison adapter and rethrow; do not pretend
rollback or atomic UNKNOWN. A two-phase failure can leave a partly
updated native state. Mathlab retains its bounded atomic refusal;
comparisons only of completed traces, report refusals explicitly.
No concurrency/crash/bit-cost guarantee.

## Qualification

Six inherited frozen output digests from original #935; preserve all
setup/update batches, no changes to parent code or tests. Add original
80-edge star refusal and deterministic skewed hubs/leaf-chain trace.
Eight traces, five methods (Mathlab, Local, NetworkX, dynG mixed and
phased). Unit oracle: all 4096 old/new simple graph transitions on 4
vertices, literal vertex triples, 500 seeded growth/noop batches,
zero-net churn, multi-edge ownership, high-degree star, native
integrity/static recount, validation, injected post-native failure
poisoning. Optional dependency tests skipped in standard Research
without dynG; specialist imports and verifies exact dependency versions
before testing, skip not accepted there.

Untimed exact replay records all intended transactions with full rows
and work, including NOT_ATTEMPTED after first UNKNOWN; verify complete
outputs, final edges, digest, snapshot symmetry. For a refused case,
do not time Mathlab or divide times against incomplete prefixes.
Do not alter default Mathlab budget. Other methods may finish.
Three rotated same-run timing repetitions with per-step expected rows,
separate whole-trace tracemalloc run, p50/p95/p99/max and setup. Native
memory not fully visible to tracemalloc. For every completed method-case,
a separate fresh Linux process runs the same trace with expected rows
provided on stdin (no other engine constructed). Read /proc/self/status
VmHWM, VmRSS before and after the replay; report absolute peak VmHWM
in KiB, initial/current RSS, ru_maxrss cross-check. Includes interpreter,
imports, case input, native/shadow state and setup; no diagnostic
snapshot before measurement. Linux process RSS is approximate and
not heap attribution; no subtracting high-water marks or claiming
native allocation equality. One runner, 3 timing repeats, synthetic
updates (Florentine real static topology only). No timing gate.
A true real temporal stream, independently pinned input and repeated
runners remain separate qualification gates. Report all regressions,
including potential wrapper/FFI cost; compare actual same-run outputs.

Next: if native replay succeeds, research rank-exactly-two K=3
specialization including duplicate supports, then exact identity-aware
common count with movable IDs (not just triangle intersection).
External hypergraph comparison needs separate equivalence, F-IVM query
contract and real workload qualification. If native dependency or
API fails, record exact failure rather than substituting a local
algorithm. No SOTA, default promotion, merge, or Rust gate on this
restricted evidence. Independent scientific review remains open.
