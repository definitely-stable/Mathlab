# Frontier 2026 C3-incremental — exact prefix extension and full W33/W34 witnesses

**Status:** RESEARCH_INPUT / EXACT_FINITE_W33_W34_WITNESSES / PREFIX_EXTENSION_THEOREM. Parent #874 exact head 2cf5508ac8fb2a59de76c6eb1e70e7424ced21ae; 33/33 prior current-head workflows successful. Related #794 A1–A4, #793, #169/#176. Main last verified f42aa108a2f9e15dadebf5c45fa4923cc435742b. No main/GIO proof change, unrestricted ASET exponent, external theorem or Lean claim. Independent mathematical acceptance and new hosted CI pending.

## 1. Exact incremental theorem (all occupancy types)

Let A be a finite named set of accepted weight-four columns in GF5^m, with nonzero coefficients and checksum 4, such that all sums of distinct subsets of size 0..3 are unique. Write I_k for the exact keys of the sums of k-element subsets of A (I_0={0}). A candidate column x on a new distinct support extends this property if and only if

    (x + I_1) intersect I_2 = empty,
    (x + I_2) intersect I_3 = empty.

All comparisons are in GF5^m, not comparisons of hash digests. Proof: sums of different cardinalities 0..3 are distinguished by checksum 4k mod5. Single-column equality cannot happen on distinct supports. For each k=2,3 the new sums are exactly I_k union (x+I_(k-1)); old sums are unique, new-containing sums are internally unique by cancellation of x, so disjointness of the two groups is necessary and sufficient. This handles all overlaps of original subsets, not merely D6/BBo or a necessary support shape. If x is accepted, append x+I_2 to I_3 BEFORE updating I_2, then append x+I_1 to I_2, then append x to I_1. Induction from the empty prefix gives the certificate for every accepted subset. If the intersection is nonempty the two subset IDs witness a rejection (common original owners may be cancelled). If all 51 valid patterns are rejected, the specific prefix cannot be extended by that owner. It does NOT prove global UNSAT: another order or previous coefficients may work. Skipping owners is explicit, never called a full-instance solution.

For N original owners, at most 51 candidates per owner, and exact hash membership with expected constant probe count, the worst number of membership queries is at most 51 sum_(n=0..N-1) [n+binom(n,2)] = 51[binom(N,2)+binom(N,3)]. Insertions are at most binom(N,2)+binom(N,3). Each key update touches only four digits. Storage O(N^3) exact keys plus O(N^2) pair list; hashing can have worse probe complexity in adversarial cases. This replaces explicit four-/six-owner structural enumeration, with C(N,6) already about 8e12 for N=425. No guarantee that the greedy process accepts all N.

## 2. Native exact search and separately implemented verifier

The new bounded C++17 search on GCC-compatible unsigned 128-bit integers uses 3 bits per coordinate (m<=42) and digitwise mod5 updates. The index is open addressing with full key equality, never only a fingerprint. Zero sentinel is safe for orders 2/3 because the checksums are 3 and 2, respectively. Fixed seed 0, original owner order, std::mt19937 and std::shuffle of palette indices per owner. The standard library may change permutation order; reproduce correctness, not platform-independent bit-identical replay. Native harness is explicitly bounded to N<=425, m<=42, validates input and separate support IDs, and reports skipped owners as -1. No general production or Rust library claim.

Independent C++ verifier instead uses dense coordinate columns, base-five positional encoding, pair sums computed by literal coordinate addition, and exact sorting + adjacent comparison for each order 1,2,3. Triple accumulation updates base-five digits from the literal pair vector; it never uses search hash tables or 3-bit encoding. Base-five encoding is injective within m<=42 (5^42<2^98<2^128). Cross-order uniqueness by checksum; order zero unique. Both tools have explicit finite size bounds, not a proof of scalability. Python reference retains exact rejection witnesses on small prefixes and wrapper reconstructs repository supports, validates SHA256 of canonical input, patterns and expected sum counts. Hashes in certificate are only artifact integrity, not equality tests. Tests cross-check independent parent sparse sum oracle on small fixtures; native verifier rejects intentionally corrupted coefficient assignments that actually collide.

## 3. Actual independently reconstructed finite witnesses

Use exact correlated maps of repository model, canonical original order, aP and aL minimal pair alphabets. Independently constructed projective points and totally isotropic projective lines over GF3 and GF4 (irreducible x²+x+1, same field coding as repository); original flags sorted, f(p)=pair[(step*p+1) mod V], g(l)=pair[(step*l+3) mod V], first step>=2 coprime to V. Input digests freeze this exact order. Both full assignments found with seed zero, no skips. Locally independently sorted all sums:
    
| kind | N | m | singles | pairs | triples | total incl empty | triple lookup probes (search) |
|---|---:|---:|---:|---:|---:|---:|---:|
| W33 | 160 | 20 | 160 | 12720 | 669920 | 682801 | 796015 |
| W34 | 425 | 28 | 425 | 90100 | 12704100 | 12794626 | 16928220 |

Exact 0 duplicate sums within every order; different orders differ by checksum. These are concrete finite 2v2/3v3-free assignments of ALL original owners. The certificate [frontier-2026-c3-incremental-witnesses.json](frontier-2026-c3-incremental-witnesses.json) contains every original-order palette index, input digest and counts. Local search and separate native sorting passed on independently constructed geometries; hosted CI additionally reconstructs repository `model` for the SAME original IDs and checks the frozen digests, frozen witness and replay. No scientific novelty or numerical maximum claim, no assertion of previous full-domain solver superiority. This is finite evidence for #794, not an all-r extrapolation. Distinct subset sums only, no repeated-column multiset claim.

## 4. Limits and next research

The exact prefix obstruction is conditional on previous assignments and order. The independent random-palette HYP-105 lower bound is not contradicted by a deterministic finite witness. No iid marginals or independence claim. W38 has N=5265; full triple index would have over 24 billion entries, not in this slice. Next: derive compressed exact extension checks via support-complement projections / typed sparse sums or partitioned external-memory search; quantify whether all 51 candidate patterns can be ruled out uniformly for large prefixes, study actual rejection structures and deterministic repair. An asymptotic construction or restricted impossibility remains OPEN. No benchmark or hardware speedup claimed. Reference and native source in research/, hosted tests require GCC-compatible g++ on ubuntu-latest (explicit failure if absent, no skipped acceptance). No new external theorem or canonical bibliography changes. Independent scientific review required.
