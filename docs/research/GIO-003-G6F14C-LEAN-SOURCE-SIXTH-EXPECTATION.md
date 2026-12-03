# GIO-003 / G6-F14-C — literal source sixth-moment expectation

Frozen parent [#836](https://github.com/definitely-stable/Mathlab/pull/836) exact HEAD f27f4a9e89ecb6ac2d10c4d3be99b6651fc27199. All four PR gates SUCCESS: specialist #47106766139 (job #144254530609, 20/20 standard-axiom-only declarations and PASS marker), inherited F4 #47106766331, INDEX #47106766110, Research #47106766211; extra push #47106754983 SUCCESS. New stacked Draft only.

## Fixed source representatives and actual cut events
Index by the finite subtype of literal FULL sourceSixsets from F14-B. For each index S choose a proper witness before sampling. The witness has both coordinate sequences injective and actual owner image S. F14-B proves every selected witness of S has the same orbit. Since F13-C1b proves the actual selected rooted cycles are closed under rotation and reversal, the fixed representative is itself selected whenever any selected witness of S exists. Thus both of its typed coordinate arrays satisfy the first five successive cut constraints. No choice of representative depending on the sample and no new randomness.

Define the necessary cut event as the full owner-priority space times the two F11 cutEvents with n=5. It is measurable by the accepted F11 lemmas. Each typed event has mass half^5, the two full arrays have the original product law, and the unrestricted owner component has mass one. Hence the event has real probability exactly 1/1024. This is the probability of the dominating cut event, NOT the probability that a source actually survives priority selection. The upper bound does not require proving that the sixth closing cut is redundant, nor assuming independence between different source events.

## Finite coverage and expectation
For each actual selected unoriented class, choose its rooted witness and actual owner sequence using F14-A. Its literal sixset belongs to FULL by F14-B and C subset A. Its fixed representative is selected and thus the sixset index lies in eligibleSources. The representative orbit equals the actual class. Therefore cycleClasses is contained in the image of the eligible source indices under the fixed representative orbit map. Image cardinality is at most domain cardinality; no injectivity of that map and no surjectivity of all FULL sixsets onto selected cycles is assumed. The count of eligible indices is the actual finite sum of source cut indicators. Pointwise C6 <= eventCount. F13-B gives integrability and linear expectation of that sum; F13-C2 gives integrability of the literal cycle count. Consequently
`E[C6] <= |sourceSixsets A f g| / 1024`.
This counts unoriented classes, not rooted walks; no additional factor 12 is introduced.

## Integrated spectral conclusion
Apply the accepted F13-C2 bound to the same actual sampledAdj and selectorLaw:
`E[trace(A^6)] <= (3/128) |sourceSixsets A f g| + 36 D^2 W_C`.
A frozen CORE corollary discharges both subset of FULL and the physical degree cap through F13-A. All original map injectivity and pair-cardinality assumptions retained. Empty source and CORE cases included.

## Acceptance and remaining obligations
15 named candidate declarations, pinned hosted Lean/Mathlib and strict complete axiom audit. PENDING exact-head specialist, INDEX, inherited F4, Research. This closes the candidate formal spectral transfer of F3 §5 with the mathematical D6 definition of F14-B; historical executable D6 equality remains unaudited. Next inspect F3 §§6–7 for proper/improper source returns, FULL/CORE book/inverse and mass/degree budgets, and HEAVY supersaturation. No full T3 or ASET claim, no merge or main/ancestor mutations.
