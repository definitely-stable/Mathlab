# GIO-002 P4D.5a — rank-three context stratification and exact joins

Proof candidate; strict child of #946 at 2ed34083c9b4fb7246cb779559950f866fab960f (3/3 exact-head CI SUCCESS). Actual D6 and produced aligned BBo only. FULL projection geometry, available original flags A, physical residual graph on C subset A. Let D>=1 bound physical degree and R=max(s,t). No new uniform subquadratic rank-three claim.

## 1. D6: three possible retained shapes

A genuine rainbow physical C6 projects to simple typed C6 in both types with identical edge order. A retained triple has 2,1,0 adjacency links among its owners, respectively a length-three path (6 of the 20 triples), length-two path and isolated edge (12), or three alternating edges (2). The ordered retained paths are forced by typed pair intersections, up to reversal. For the length-three case with endpoints u,v, exact completions are the proper physical three-paths from u to v whose internal symbols are new to the retained path in BOTH types and whose owners avoid the retained triple. Thus d3 for this role <=D^2 (choose first two steps, final edge forced). For length-two plus isolated, fix orientation of the retained two-path, choose one of four oriented edges for the isolated owner and one of two missing gap-length assignments. The gaps have lengths 1 and 2, so the former is forced and the latter has at most D choices: <=8D. For alternating, fix smallest owner first, order the other two in at most two ways and orient each of three physical edges in at most four ways; each gap is forced: <=128. These are upper bounds for distinct original sixsets, not walk multiplicity.

## 2. BBo: six disjoint roles of a retained triple

Write ordered anchors L=(q,ell), M=(p,ell), R=(p,r) and ordered residual edges e1,e2,e3. Point type is C4 with closure q plus three residuals and disjoint doubled p; line type is C4 with closure r and disjoint doubled ell. The possible retained triple contributions are:

| Role | Incidences per BBo | Fixed triple bound |
|---|---:|---:|
| All residuals | 1 | 1 |
| All anchors | 1 | 2D^2 |
| One anchor, two residuals | 9 | 864D |
| Outer anchors L,R and one residual | 3 | 288D |
| Adjacent anchors and middle residual | 2 | 192R |
| Adjacent anchors and outer residual | 4 | 384RD |

All residuals determine the unique aligned three-path (typed path in both types) and hence the FULL projection anchors, or no completion. All anchors determine q,r and the two possible unordered endpoint diagonals of closure. For each, the exact candidates are proper three-paths avoiding isolated anchor symbols in both types, with distinct source owners and available anchors; at most D^2 per diagonal.

One anchor/two residuals: choose the anchor from the three fixed owners, its role among three, ordered residual slots (6), and oriented fixed edges (4^2). Adjacent fixed residuals permit at most D extensions; separated ones force the missing middle edge. The endpoints determine ALL anchors. This gives 864D, independent of enumerating projections.

Outer anchors L,R determine q,r and unique FULL projection, at most four ordered endpoint choices. Choose residual from the three fixed owners, order the two anchors (2), its residual position (3), and its oriented edge (4). With endpoints fixed, the two unknown edges have at most D possibilities (middle residual fixes both unknown edges; outer residual leaves a two-path between known ends). Bound 288D.

Adjacent anchors fix p,ell and one of q or r; at most R choices of remaining pencil member. Choose residual from three, assign ordered anchor pair in two ways and adjacent pair type in two ways, four ordered endpoints, four oriented residual edges. Middle residual gives both missing edges forced: 192R. Outer residual has two possible positions and leaves a common-neighbor choice between fixed ends: 384RD. For a fixed retained triple in the latter role the exact pencil formula enumerates the possible FULL projections (both assignments of the repeated-factor pair), four closure corners w, and the opposite corner v of the fixed outer residual at w. The other closure endpoint u is forced. Each z in N(u) intersect N(v) gives path u,z,v,w; enforce proper typed symbols, isolated anchor disjointness and original availability, and deduplicate sixsets. This is a finite exact join, not a sufficient test by syndrome alone.

## 3. Typed odd-symbol syndromes localize the obstruction

Let syndrome sizes be the counts of odd-multiplicity symbols in the two types of the three retained owners. Each size belongs to {0,2,4,6}. For D6 path3 the syndrome is (2,2); for path2+edge (4,4); alternating (6,6). For BBo:
- all residuals and all anchors both have syndrome (2,2);
- one anchor/two residuals cannot be (2,2): in at least one type the anchor is isolated from both residuals;
- outer anchors plus residual have both sizes >=4;
- adjacent anchors plus middle residual have (2,6) or (6,2);
- adjacent anchors plus outer residual have (2,4) or (4,2).

Consequently outside the three signatures (2,2),(2,4),(4,2), the sum of all possible role contributions is O(D+R) uniformly, even if a triple extends different classes. In (2,2) with three distinct point and line factors, the exact same retained path represents D6 path3 and at most one BBo residual3; their completion sets are disjoint. With repeated point and line, it is exactly BBo anchor3. In (2,4)/(4,2) a triple with one repeated factor must be the adjacent-anchor/outer-residual case: no other BBo role or D6 can repeat a factor there. With distinct factors these syndromes are easy roles. Hence the hard contexts above give exact complete extension sets, not just lower bounds, on occurring triples. In the low-mass branch of #946, D<=r^(7/5), R<=br, so every triple outside these hard contexts has d3=O_b(r^(7/5)). In the high-mass branch #946 already gives Delta3=O_b(r^(8/5)) for its selected D6 family. No bound o(r^2) on all low-mass hard contexts is established. The rank-four result of #946 is unchanged.

Exact incidence mass: 6|D6|+2|BBo| entries in (2,2), since each D6 has six path3 and each BBo has exactly two relevant triples; four additional adjacent-anchor outer incidences per BBo. These identities count incidences, not distinct triples. Other (2,4)/(4,2) incidences may be easy.

## 4. Why rank-four alone cannot close rank-three

For integer r>=2 put n=r^4 and d=r^2. Construct two disjoint collections of n disjoint THREE-vertex blocks each, and union one left and one right block iff j-i mod n lies in {0,...,d-1}. This six-uniform simple hypergraph has 6r^4 vertices, r^6 edges, every vertex degree d, Delta2=Delta3=d and Delta4=Delta5=Delta6=1: distinct edges intersect in 0 or 3 vertices. Removing at most n/2 vertices leaves at least nd/2 edges by union bound. Yet every M-edge subfamily has Delta3>=ceil(M/n), since every edge contains one left triple. The same lower bound holds for Delta2. This rules out deducing the next theorem solely from resilience and even constant Delta4. It is not a GQ construction and does not disprove GIO-specific balancing.

## 5. Evidence and next step

Nine frozen literal parent families, 4082 motifs and 81640 triple incidences. Producer enumerates roles from source paths and original cycles. Independent verifier classifies each triple by typed intersections and repeated original factors, rebuilds the graph and FULL projection from literal flags, independently traverses all proper three-paths and joins every occurring hard context. Exact candidate counts for residual and anchor contexts, exact valid pencil completions (raw pencil count checked as an upper only), mutation tests, abstract block controls. Mixed FULL/CORE anchors remain available outside C. Finite tests are not a proof of asymptotic statements, and cannot qualify external Morris–Saxton constants. Next P4D.5b: control concentration of the hard three-path and adjacent-anchor pencil contexts, including their deletion-cover mass; then pair codegrees. No external acceptance, container theorem, ASET exponent or merge.
