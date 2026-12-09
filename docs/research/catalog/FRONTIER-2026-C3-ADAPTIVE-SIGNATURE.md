# Frontier 2026 C3 — adaptive exact signature dimension

**Status:** RESEARCH_INPUT / CONDITIONAL_ADAPTIVE_ROUTING /
AUDITED_W38_1152_RECEIPT. Strict child of #898 exact HEAD
`152bb32bf12afe1c04ef3c18cb2ced82b9357fa0`. INDEX 48265995671,
Research 48265995559, original shard regression 48265995568,
weighted specialist 48265995617 SUCCESS; all five weighted
specialist jobs SUCCESS. Independent review absent. Parallel
#897 exact HEAD 500f56bf72b1395dba7abb4fb97c3d16623fe0eb has three
successful workflows, no sibling merge or dependency.

## 1. Audited parent evidence

Downloaded four original #898 ZIPs and verified SHA256, byte length
and CRC:
- candidate 16264374123, 8862 bytes,
  c6dbb216188ef57ca7210f5e7c5804d1b058314159d79afdfaf55850456df46e;
- shard 0 16264703877, 2208 bytes,
  1d1b2f0da08c0edbd825e59994c76738411996a3f52c92347d3752f66257d5bb;
- shard 1 16263659751, 2212 bytes,
  80d8f475eaa05c95f88d683c03150032105557009801dc4bff7b4bd415a80f78;
- qualification 16264998793, 18831 bytes,
  92c74e7825de1f1541dc893111ebc2b487885db0f9dbbabd9beb6e8992cddf72.

Standalone candidate and raw shard members byte-identical to their
copies in final archive. Recomputed canonical assignment SHA256 and
binomial counts; literal 1088 prefix equals original #896 archive.
FULL_WEIGHTED_SHARDED_EXACT, n=1152, coverage (1152,662976,254140800),
total 254804928, search work 110611551. Shard counts
(583,330577,126871230) and (569,332399,127269570), sums 127202390
and 127602538. Independent exhaustive 624-cut enumeration on the
original rows confirms optimum 127602538 at boundary 312, equal
range baseline identical. Maximum single-order bucket 408251.
Frozen receipt stores 64 appended values and original identities;
new hosted preparation reconstructs geometry and fully reverifies
1152. No claim that an archive alone proves uniqueness.

## 2. Pigeonhole barrier and nested refinement theorem

For signature dimension h, let B=5^h. For any assignment, the
largest order-3 bucket is at least ceil(C(n,3)/B). With h=4
and cap 500000, C(1234,3)=312419184 <=312500000 but
C(1235,3)=313179945 >312500000. Thus no h4 routing can meet
this cap at n>=1235; actual failure may occur earlier. At 1280
C(n,3)=348706560, lower bound 557931 (h4), 111587 (h5).
Increasing workers cannot solve a single-bucket violation.

The existing signature coefficients are independent of requested
dimension; h+1 appends a base-five digit. Therefore the exact
projection from fine bucket b+j*5^h to coarse bucket b is
reduction modulo 5^h. For each order k=1,2,3,
N_h(b,k)=sum_{j=0}^4 N_{h+1}(b+j*5^h,k).
In particular maximum per-order bucket size cannot increase
under refinement. This identity is checked for every coarse
bucket and every order when evaluating both dimensions. Exact
key equality still occurs within a single fine bucket, so
the #896 composition theorem applies without change.

Choose h=4 if all exact resource gates pass; otherwise evaluate
h=5 and check the full nested count identity, then choose h=5
only if all gates pass. Otherwise return PLAN_INFEASIBLE,
which is not a mathematical obstruction. This is the smallest
feasible dimension among the fixed policy (4,5), not an
optimization over all linear maps, all dimensions or wall time.
Contiguous minimax schedule is still exact in the count objective.
We do not infer h5 feasibility from its average; independently
compute all counts and the actual peak before any worker.

## 3. Explicit bounded envelope

Keep original default h<=4 and max_n=1088. Preserve previously
allowed size opt-ins through 1152, add explicit max_n=1280 only;
max_h=5 is opt-in. Default census cap remains 2000000; new
policy allows at most 8000000 DP updates, with 2*B*n explicit
bound for each census. Native engine unchanged, already accepts
h5. Per-worker sum cap 200000000 and per-order bucket cap
500000 unchanged. Pair cap C(1280,2)=818560, plan cap 4000000
(3125*1280). The additional global routing and independent
census work is explicitly accounted for; no silent cap raise.

Full 1280 coverage (1280,818560,348706560), total 349526400.
Two-worker mean lower bound 174763200. Total cubic work and
replicated global planning remain; no measured speedup claim.
At 1280 h4 mathematically infeasible; h5 must actually pass
all exact planning gates. Trusted pinned workers, not Byzantine
proofs; aggregation independently recomputes census and validates
all complete same-dimension ranges, common identity and counts.

## 4. Falsification and hosted experiment

Four new test methods: literal subset census versus DP at h4/h5,
nested projection, full native h5/monolithic comparison and
literal collision controls, mixed-dimension receipt rejection;
real 1152 exact h4 optimum and forced refinement under a smaller
test bucket cap; exact envelope/pigeonhole boundary and preserved
default policy, candidate plan tampering; staged timeout and
prefix mutation. Re-run both previous shard and weighted tests.
New native tests not run locally; actual parent archive audit
and binomial arithmetic performed locally.

Hosted prepare reverifies 1152 under original weighted h4
envelope; strict #882 extension in two bounded stages 1216
and 1280, each <=200M counted search work and <=180 s timeout.
Intermediate 1216 is a conditional search prefix, not a separately
fully qualified published certificate. Any incomplete stage
preserves the diagnostic candidate but cannot reach aggregate.
Full candidate is marked UNVERIFIED_CANDIDATE. Each worker
recomputes plan, then verifies complete h5 range. Aggregate
recomputes both profiles and independent fine census, checks
complete exact coverage and exports raw candidate, both worker
receipts and full qualification. Exact PR head checkout.

Next: if 1280 qualifies, audit actual work and bucket distributions;
design conditional delta plus sharded verification with exact
partition into new and old subsets, independent full cross-check
on overlapping feasible range. #897 separate marginal optimization
remains relevant but not yet imported. No >1152 certificate
claimed at creation, no new ASET exponent, global UNSAT or
novelty claim. No main/parent/GIO/canonical literature mutation.
Exact-head Research, INDEX, specialist and independent review
required.
