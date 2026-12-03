# GIO-003 / G6-F13-C2 — actual sixth trace and expectation

Frozen parent [#833](https://github.com/definitely-stable/Mathlab/pull/833) exact HEAD 56a88afa20c6c8f5b37b2ad0723bc9fd3e431ff5. All four PR gates SUCCESS: specialist #47014118571 (job #143939170044, 30/30 standard-axiom-only declarations), inherited F4 #47014118572, INDEX #47014118689, Research #47014118574. Extra push #47014090290 SUCCESS. New stacked Draft only.

## Deterministic bound
For any finite real symmetric matrix M, the accepted F13-B even-trace equality gives nonnegative even traces. Expanding the diagonal of M*M^3 identifies trace(M^4) with the Frobenius pairing of M and M^3. Apply Mathlib finite Cauchy-Schwarz on the actual product index V×V and use the even-trace identities for n=1 and 3:
`trace(M^4)^2 <= trace(M^2) trace(M^6)`.
For the literal real adjacency matrix of a finite simple graph, the diagonal of A*A is degree, and the degree-sum identity gives trace(A^2)=2|edgeFinset|. This is the same actual edge count as F12-B, not a weighted or directed surrogate.
Let t=trace(A^6), e=|edgeFinset|, u=sqrt(t), m=sqrt(2e). Then u^2=t, m^2=2e, u*m>=0, and Cauchy implies trace(A^4)<=u*m. Substitute into F13-C1b trace(A^6)<=12 C6+6D trace(A^4), with D a physical degree cap and C6 the literal rotation/reversal class count. Apply the accepted F4 sixth_walk_young to obtain
`trace(A^6)<=24 C6+72 e D^2`.
There is no division by t or e, so empty graphs and zero traces are included. No spectral decomposition is needed. The selected graph specialization uses its proven point-bit coloring and the frozen CORE degree cap.

## Actual expectation, not assumed integrability
For every positive n, the event of a specified cyclic sequence is the finite intersection of actual adjacency events, already measurable by F13-A. The rooted six-cycle event additionally filters by the deterministic injectivity condition. Their finite indicator sums equal the cardinalities of the actual closedFinset and rootedSix. F13-C1b gives trace(A^n) as the first sum and C6 as 1/12 times the second sum. These identities transfer the F13-B bounded-event-count integrability to the actual trace and actual cycle count. Trace(A^2)=2e also establishes integrability of the literal edge count. Integrate the pointwise inequality on the same selectorLaw (no fresh randomness, no cycle independence), and apply F12-B physical_edge_expectation, E[e]=W_C/2:
`E[trace(A^6)] <= 24 E[C6] + 36 D^2 W_C`.
A frozen CORE corollary discharges the physical degree cap by F13-A. It retains the original separate injective label maps and cardinality-two label assumptions of the edge expectation. D=Tr is the source specialization. This slice does not assume or prove E[C6]<=D6_A/1024; the original six-owner inverse and exact cut event bound are next.

## Acceptance and scope
19 named candidate Lean declarations, pinned hosted Lean 4.34.0 / Mathlib and full strict axiom ledger. PENDING exact-head specialist, INDEX, inherited F4, Research. Next F14: coordinate-return exclusion, genuine six-flag source inverse, class multiplicity and selector survival upper bound, leading to E[trace(A^6)] <= (3/128) D6_A +36D^2 W_C. LOW/HEAVY mass budgets and integration remain open. No full T3 or ASET claim, no main/ancestor mutations or merge.
