# GIO-003 / G6-F15-A — exact original coordinate returns

Frozen parent [#837](https://github.com/definitely-stable/Mathlab/pull/837), exact HEAD 061d7498f3b40513b52c8cc201d2c20977e0def8. Four PR gates and extra push SUCCESS; original specialist job #144296022043 checked all 15 declarations with only propext, Classical.choice, Quot.sound and PASS marker.

## Target and proof

F3 §6: for the actual unselected hostGraph of the retained original CORE C, Qx and Qy count ordered two-edge walks (u,v,w) with equal endpoint x or y, respectively. A walk returning in both types is counted in both sets. No source girth, regularity, selector law or bipartiteness assumption enters.

Partition each finite literal return set by its ordered ORIGINAL owner pair (a,b), unique by pair-map injectivity. For fixed owners the middle corner v lies in their actual rectangle intersection. Every such corner has exactly one opposite corner in each owner's rectangle. The typed return occurs iff the two owners have the same corresponding original factor. Thus the literal walk fiber is bijective to that set of middle corners.

Equal owners give 4 middle corners for each type, i.e. 8 tagged returns. Distinct owners cannot share both factors. In the equal-point case the distinct line pairs have intersection of size one if and only if they overlap, so the fiber has 2 middle corners of the first type and none of the second. Equal-line case is dual. All other cases give zero. Each unordered conflict edge produces two ordered owner pairs, hence four tagged returns. The final candidate Lean statement is Qx+Qy=8|C|+4|J_C.edgeFinset|, with the actual Mathlib unordered edge count. Empty CORE is included.

## Independent falsifiers

The Python test constructs the physical adjacency from original diagonals, enumerates literal tagged (type,owner1,owner2,u,v,w) returns, and compares the *sets* against an independently constructed source-first rectangle-intersection inverse and its per-pair cardinal. Includes all 512 subsets of a 3×3 source, explicit disjoint/shared pairs and both typed conflict directions, actual W32, W33, switched non-GQ and unequal dual Qminus42, masks, and comparisons with the historical F3 counters. Finite tests are not the all-order proof.

## Acceptance

14 candidate declarations, strict hosted Lean 4.34.0 / pinned Mathlib kernel and complete standard-axiom audit, independent tests, inherited F4, INDEX and Research exact-head gates. PENDING. No ancestor/main mutation, no merge. Historical executable D6 equality, proper/improper fourth moment decomposition, gap-three PSD, books/inverse, budgets and full T3 remain separate obligations.
