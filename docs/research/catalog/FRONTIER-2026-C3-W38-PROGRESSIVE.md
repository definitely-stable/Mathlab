# Frontier 2026 C3-W38-progressive — verified 768-owner contiguous extension

**Status:** RESEARCH_INPUT / EXACT_FINITE_W38_768_WITNESS. Parent #881 exact HEAD 51a161e2941b00c3561be1c41b5c6a032d946777; Research 47868055920 and INDEX 47868055846 SUCCESS. Main last verified f42aa108a2f9e15dadebf5c45fa4923cc435742b. Related #793/#794/#795/#169/#176. New hosted CI and independent scientific review pending.

## 1. Strict extension rather than another search heuristic

Use the genuine W(3,8) correlated model and existing 425-owner certificate from #877, without changing any old coefficients or relabelling the alphabet. The original owner IDs are 0..767 in lexicographic original flag order, 35 point and 35 line symbols, full GF5^70. The #881 typed-cover and pair-only invariants certify each accepted addition conditional on the supplied prefix. Unlike the earlier greedy construction, strict extension stops at the first unextendible owner and never skips it. A known BLOCKED result requires all 51 patterns rejected for that exact prefix; UNKNOWN is budget exhaustion, not a blocked owner or global UNSAT. Complete output after normal budget stop contains the accepted contiguous prefix and a next-owner index. An external process timeout may lose unsaved progress; the previous caller-owned checkpoint remains unchanged. Rebuilding the index on resume is explicit. Seed-zero shuffle advances once per absolute original owner including frozen rows, so segmented continuation has the same priority order on the same standard library. No claim of identical shuffle permutations across libraries.

## 2. Actual local experiment

An independent local GF8 reconstruction (x^3+x+1, 585 points and lines, 5265 flags) exactly matched the frozen #877 source and coefficient SHA256 at 425. Executed a native C++ prototype of #881 with dense same-type posting arrays rather than the committed sparse maps, fixed seed zero, explicit work cap 10^9. Extended 425 to 768 with no blocked or skipped owners; preserved every old coefficient. Counters: 64,313,837 triple targets, 89,392,726 posting visits, 5,419,847 residual index lookups, 213,956 singleton pair gate visits, total charged work 153,920,519. Local /usr/bin/time -v: 20.64 s wall, 57,856 KiB peak RSS. These are one-run prototype measurements, not controlled baseline speedups, and not measurements of the new committed binary.

Independently executed a separate C++ two-block radix-five sorting verifier with #880 linear signature routing, h=4 (625 buckets). All 768 singles, 294,528 pairs, and 75,202,816 triples were generated and compared by exact full keys, zero duplicates. Bucket maxima 6, 526, 121185; all different cardinalities distinguished by checksum. Wall 8.45 s, RSS 7168 KiB. Total distinct subsets of size 0..3: 75,498,113. No probabilistic equality or dependence on search index. This independently certifies the 512 restriction as well by heredity; it is not a separate measured verification run.

Frozen source SHA256 at 768: 8f843b502fad8c6da37a1f7d944cfa308d1f44b8dbfe98b891d1432def7afa51.
Frozen assignment SHA256 (canonical trailing-space serialization): 7e1d0d42da1195891c1c58fb86f25db0b9e91bb9c2d1167d94a60cfc62561ac4.
The JSON stores the 343 appended palette indices and links them to the immutable #877 prefix by digest, along with a 512 checkpoint digest.

A subsequent 768→1024 local attempt timed out at the tool's 120s limit. Last progress log reported 960 accepted, but no complete assignment was returned or saved. Do NOT count 960 or 1024 as verified, and do not infer BLOCKED from timeout. Largest frozen and independently verified prefix remains 768/5265.

## 3. Repository implementation and acceptance

Extend #881 native command with strict `extend` scope without changing the existing query/construct modes or their gates. Python adapter validates contiguous owner ledger, prefix preservation, work-budget status and certificate digests. Hosted tests independently verify every frozen 768 subset via #880 with explicit caps (125000 per bucket, 76 million sums), replay 425→512, verify that replay independently, compare segmented and single continuation on the same binary, check zero-budget preservation and malformed inputs. Hosted replay is a bounded test, not the local 768 measurement. New repository native implementation has not yet been executed locally; independent local prototype and sorting outputs are evidence for the frozen finite witness, hosted tests are mandatory for repository acceptance.

## 4. Next gate

Use bounded checkpoints (e.g. 768→832→896→960→1024), each normal work-budget stop returns accepted assignments, persist only after independent verification. Add durable atomic checkpointing before any longer uninterrupted experiment; profile same-input timings separately. Full W38, arbitrary-map claims, all-order prefix extendibility, and a new ASET exponent remain OPEN. No main/GIO or canonical literature mutation. No novelty or optimality claim.
