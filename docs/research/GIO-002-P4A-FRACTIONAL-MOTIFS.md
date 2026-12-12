# GIO-002 P4A/P4B finite fractional motif packing and codegrees

Status: PROOF_CANDIDATE / finite qualification, strict child of #934 at 3c0b3c69d098ad0d5d5a9ec3fb9162a661e924f4. Refs #792/#794. No prior branch edits. Accepted geometry #791/#799, parent entropy deduction remains under independent scientific review.

## Exact object and implications

Use only distinct original six-ID D6 and constructively produced aligned BBo motifs, not physical paths, sign events or arbitrary historical BBo. H=(A,E) with original available IDs A. For one selected positive signed event per edge, conservative integer bad-count weights c_e=5643 for D6 alternating and c_e=5175 for produced BBo (accepted GF5 flow floor). The reference law is uniform 51-pattern independent columns, not a random label map. These weights are imported, not exact probabilities for all signs.

For j=1..6 let d_j(T) count edges containing j-set T and Delta_j be its maximum (zero on empty edge family). Two exact identities:
- sum_T d_j(T)=binom(6,j)|E|.
- sum_T binom(d_j(T),2)=sum_{e<f} binom(|e intersect f|,j).
The latter follows by counting pairs of distinct edges with a marked shared j-subset. It is an independent check against incidence posting intersections, not a codegree upper theorem.

Solve two classical LPs with c_e=1 and with the signed bad-count lower weights:
max sum_e c_e x_e subject to x_e>=0 and sum_{e containing i} x_e<=1.
min sum_i y_i subject to y_i>=0 and sum_{i in e} y_i>=c_e.
Exact feasibility yields weak duality. Equality of rational objectives certifies the optimum, irrespective of how proposed. A strict interval is BOUNDED, never EXACT. The integer matching and uniform active-vertex cover are baselines. Equal objective does not prove integer matching or integer transversal optimality.

Every fractional primal feasible x supplies KL(Q||U^|A|)>=sum_e x_e c_e/51^6 for any law Q avoiding the chosen signed events, by the parent weighted entropy inequality. No independence of overlapping events is assumed. The unweighted lower L also implies tau(H)>=ceil(L), since the indicator of every transversal is a feasible unweighted dual. For a nonempty safe Cartesian palette box, restricted columns form a transversal (every positive event needs a restricted column). Thus volume <=51^(|A|-ceil(L))*50^ceil(L). This is a new application of the parent framework, not new LP duality or an existence guarantee. For arbitrary fixed masks use only surviving motifs.

## Algorithm and evidence boundary

Standard-library proposals: deterministic integral matchings, uniform fractional packing 1/Delta_1, feasible covers derived from maximal matchings and incident max-cost/6. Specialist optionally uses pinned SciPy HiGHS independently for primal and dual proposals. Exact rational reconstruction, conservative fixed-grid rounding and exact capacity repairs, no floating status or objective trusted. Choose best feasible proposals; independent solver-free checker recomputes capacities, edge coverage, objectives, status, codegree profile and graph hash. JSON stores literal original sixsets and vectors; geometry qualification reconstructs both source-first and physical-first families, not a self-reported graph alone.

Full original W(3,2) lex/reverse/correlated maps, W(3,3), actual GQ(2,4) and dual GQ(4,2), bounded W(3,4) subset i mod 3=0 (NOT full W34), W33 coefficient-blind max-degree deletion. All six ranks; independent pair-intersection moments; synthetic triangle strict fractional gap, empty and disjoint cases, mutations and 256 synthetic subfamilies. Bounds only for enumerated motif family. Caps n<=768, edges<=5000 fail closed; no large-order complexity or optimum guarantee.

## All-order next gate

Uniform weights 1/Delta_1 show nu*>=|E|/Delta_1 when nonempty. An asymptotic improvement over the accepted packing requires a genuine uniform estimate on Delta_j or a constructive balanced subfamily and better constants. Finite histograms are not asymptotic fits. Neither unweighted nor weighted LP proves a new ASET exponent, global assignment existence, label-permutation concentration or sharper uniform resilience. No original mathematical priority claimed for fractional matching/cover duality, the double-count identities or standard rational certificates. Next: derive geometry-native owner-rooted degree/codegree bounds; separate D6/BBo and shared-source roles, then certify weighted balanced subfamilies.
