# Frontier 2026 C3-W38-durable — verified prefix checkpoint protocol

**Status:** RESEARCH_INPUT / DURABLE_CHECKPOINT_CANDIDATE. Parent #882 exact HEAD
`223591e391f9e59dc6ab3a381e1a4621bd2a7d02`: Research 47969714816
(all four shards and aggregate SUCCESS) and INDEX 47969714965 SUCCESS.
Parent independent scientific review and merge remain pending. No new W38
certificate beyond the frozen 768 is claimed at creation.

## Invariant and protocol

On a trusted local POSIX filesystem with one cooperating writer, the checkpoint
contains the contiguous original IDs 0..n-1 of genuine correlated W(3,8)
in GF5^70; n is in [768,1024]. All 768 frozen coefficients are preserved.
The canonical record binds the full 5265-owner geometry, current source,
anchor assignment, current assignment and exact subset counts by SHA256
and deterministic serialization. Digests detect inconsistent identity;
they are not a mathematical uniqueness proof or an adversarial signature.

Start with #882's frozen assignment or load the existing checkpoint.
Fail closed on schema, geometry, prefix or count mismatch; never reset
or shrink an existing checkpoint. Independently verify the full assignment
using #880's exact radix-five partition verifier before resuming.
Extend at most 64 contiguous owners per subprocess; the #882 adapter
validates the native output and charged work ledger. An advanced candidate
is independently verified with full coverage of all singles, pairs and
triples, then persisted by same-directory temp write, flush, file fsync,
atomic replace and directory fsync. No output with UNKNOWN/COLLISION from
the verifier is published. A cooperating nonblocking flock serializes
writers on a stable lock inode; do not delete that lock file while in use.

Induction: the initial checkpoint passes exact verification, and the only
transition publishing a larger checkpoint preserves its predecessor
and passes the same verification on the whole candidate. All distinct
subset sums of size <=3 are unique (checksum separates different orders).
A search timeout does not publish an unreturned candidate; a verification
timeout does not publish an unverified one. A normally returned UNKNOWN
or BLOCKED may contain valid partial progress, which is independently
checked and committed before stopping. BLOCKED refers only to the 51
patterns at one owner for this exact prefix, never global UNSAT.

Crash model: before rename old bytes survive; after rename the new
fully verified bytes may be visible even if directory fsync fails.
On restart the actual visible file is parsed and reverified. This is
not a physical power-loss qualification, remote filesystem guarantee,
malicious-writer protection or cross-host durability protocol.
A forced process kill may leave a temporary file; it is never read as
the checkpoint. Initial verification failure/timeout raises rather than
returning an earned status. A fresh invocation rebuilds native indexes.
The reported work sums returned segment counters only; a killed segment,
index rebuilding, independent verification and I/O are not included.
Seed ordering is same-library deterministic only; resumed mathematical
validity does not depend on identical shuffle across libraries.

## Hosted acceptance

- Fault injection controls: resume, partial UNKNOWN, BLOCKED, both timeouts,
  mutation, rollback, corruption, rehashed but invalid checkpoint, verifier
  coverage, failed fsync/rename, writer exclusion. Mock tests check protocol
  control flow; they do not establish mathematical validity of mock values.
- Specialist workflow builds both real native binaries, verifies the frozen
  768, extends to 769, restarts from that exact checkpoint and independently
  verifies each advanced segment through a bounded target 832. The 769
  smoke is required; the 832 experiment can stop honestly at an earlier
  verified prefix. It exports the exact checkpoint and both JSON ledgers.
- Resource limits: target <=1024, h=4, max bucket 500000, 200 million sums,
  pair cap C(1024,2), plan cap 625*1024; chunk <=64, segment count <=256,
  per-segment search budget, explicit process timeouts. No full W38 claim.
- Exact-head Research, INDEX, specialist workflow and independent review
  are mandatory; no weakening of parent tests. Hosted CI only; no local
  native run or measured performance asserted by this slice.

## Reproduction on a supported POSIX runner

```sh
mkdir -p frontier-output
python research/frontier_c3_w38_durable.py --checkpoint frontier-output/checkpoint.json --target 832 --chunk 16
python research/frontier_c3_w38_durable.py --checkpoint frontier-output/checkpoint.json --target 896 --chunk 16
```

Check returned status and actual committed length. Preserve/export the file
between runner sessions; ephemeral hosted storage does not survive job
termination by itself. After exact-head hosted evidence, independently
audit and freeze the largest actual certificate; only then attempt
896/960/1024 or conflict-directed repair. Full W38, all-order existence,
new ASET exponent, external theorem and Lean claims remain OPEN. No
main, independent GIO branch or canonical literature mutation.
