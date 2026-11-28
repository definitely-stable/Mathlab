# Second-pass manuscript referee report

25 November 2026 · Independent internal mathematical review.

**Verdict.** I find no fatal mathematical gap in the revised theorem, packing corollary, or coefficient consequence. Three first-pass fixes are complete. The fourth needs a narrower correction to the Keevash et al. citation. An external combinatorics reader would benefit most from a proof roadmap, a precise statement of what ordinary $C_6$ supersaturation contributes, and one concrete distinction between the two flag families and the known Kikuchi construction.

Reviewed [paper.tex](second-pass-input/paper.tex), 662 lines, SHA-256 `ca6672bf9f05f713b7cf39923c2664a7af99a4598be014d2ade8c2b182216d43`, and [references.bib](second-pass-input/references.bib), SHA-256 `3656e4fae78346aff2930ca986e56b292dbae8d73fd76af25730480859123e14`. The working-tree sources were based on Git commit `bf40ae71c7d0b6498a6352296eb25761f704e6b7`. Source line numbers refer to these bytes.

## First-pass follow-up

| Prior item | Finding at the reviewed revision |
| --- | --- |
| Budget all four interior losses together | Resolved at lines 546–550. The sum of the four $O(r^{47/8})$ bounds takes one quarter of the total error allowance. |
| Recover the mixed triple from counted choices | Resolved at lines 479–487. The proof records the oriented pair, the common second symbol, the two actual flags and the geometric neighbour. The other entries of the three pairs recover the remaining corner symbols. |
| State the positive-vertex domain of ordinary supersaturation | Resolved at lines 232–235. The proof builds $F$ with positive edge count. |
| Cite the additive rainbow-cycle precedent precisely | Partly resolved at lines 141–144. In the published paper, the equal-sums argument occurs at the beginning of §3, crossing pp. 116–117, before §3.1. The new pointer to §3.2 goes to the rainbow $C_6$ Turán problem. Use “In the additive difference graph of Keevash et al., a rainbow six-cycle yields disjoint triples of colours with equal sum” and point to §3, p. 117. [Published primary text](https://people.math.ethz.ch/~sudakovb/rainbowturan.pdf) |

## Statement, contribution and primary inputs

- **Theorem 1 has the needed quantifier order.** For every fixed integer $b\ge1$, the constants precede the order, the choice of an existing quadrangle, the two arbitrary injective maps and the deletion set. For a given real ratio bound $B\ge1$, taking $b=\lceil B\rceil$ gives the abstract's formulation. The two types are disjoint, so the displayed sum counts six-element subsets of original flags. The lower bound concerns the union. The high-degree branch supplies the cycle family. The low-degree branch can have enough cycle sets already, or supplies projection-completed sets. The theorem permits $s=t$ and unbounded $r$ along any existing family of admissible quadrangles.
- **The title is accurate.** “Resilient six-flag supersaturation under pair labellings of generalized quadrangles” is an optional more specific title. In the abstract, change “those lifting a cycle” to “owner sets of simple six-cycles whose two coordinate sequences have distinct symbols.” Describe the other type as “proper three-edge paths completed by their surviving original projection anchors, subject to label disjointness.” The current sentence starting “For bounded physical degrees” can be read as an assumption on $H_A$. “In the other case we prune to a bounded-degree subgraph and use one common random selection to control three-edge path multiplicities” states what is actually proved. In the last sentence, distinguish flag-disjointness from coordinate-disjointness and describe the collision as two disjoint triples of columns with equal sums under independent palette choices.
- **The ordinary graph input is applied at the right level.** Jiang–Yepremyan Theorem 1.1 uses a linear uniform hypergraph and gives at least $c(e/v)^{2k}$ copies at edge density $Cv^{1+1/k}$. At uniformity $2$ and $k=3$ these are ordinary simple $C_6$ copies. The graph in the application is the trimmed graph $F$ on corners in Section 3. The authors' hypotheses require neither a colouring nor regularity of $F$. The conflict cut and original-owner decoding are separate steps in the manuscript. The low-degree path argument also uses its own walk estimates. [Journal theorem and graph-case proof](https://sites.miamioh.edu/jiangt/files/2021/12/supersaturation-cpc.pdf)
- **The new Kikuchi identification is exact.** For two two-element sets $S,T$ with $S\mathbin{\triangle}T$ a four-element support, $S,T$ are disjoint, which also gives the equal-half condition in Hsieh et al. §3.1. If $S$ has one point symbol and one line symbol, so does $T$. Each flag support gives two edges on these mixed pairs and one edge between a pair of point symbols and a pair of line symbols. Consequently the monochromatic-pair part of this level-two graph is the surviving incidence graph under the label maps, with unused labels isolated. Hsieh et al. use the odd multiplicities of colours along a closed walk to obtain an even cover. That result supplies parity cancellation and belongs in the context paragraph. The level-two mixed restriction itself is the known construction restricted to these vertices. [Published Hsieh–Kothari–Mohanty–Munhá Correia–Sudakov paper, §3.1](https://people.math.ethz.ch/~sudakovb/even-covers-edge-colored-graphs.pdf)
- **A concrete distinction will help the reader.** A set of either type is an even cover of its flag supports, as every used coordinate has multiplicity two. A type $\mathcal B$ set cannot be traced by a single closed walk that uses each of the six owners exactly once in the mixed-pair graph. Projecting such a walk to the first symbols would traverse all edges of its disconnected four-cycle and doubled pair, which is impossible for one walk. In the monochromatic-pair part, such a walk would be a closed trail of length six in the original incidence graph, also impossible by girth. This limited observation can be stated directly after the Kikuchi paragraph and underscores the independent projection completion. It makes no claim about representations by longer walks that use extra owners, other levels, or broader novelty.
- **Roadmap.** Add three sentences after the theorem or prior-art paragraphs. Many edges touching high-degree corners yield a small dense graph after cutting and trimming. Otherwise the core is large and its degree is bounded by $Tr$. If proper six-cycles are sparse, a shared selector bounds the moments of two- and three-path endpoint multiplicities, allowing the proof to discard bad projection completions while retaining enough paths.

## Recheck of the mathematical dependencies

| Manuscript lines | Premises and conclusion checked |
| --- | --- |
| 44–120, 169–228 | The point count, line count and two common-neighbour parameters follow from unique projection and no four-cycle. The collinearity eigenvalues and fibre inequality have the stated signs, including the unequal-order coefficient $s-t-2$. Both flags in each conflict share one original factor and their labels on the other side intersect. Cut parity handles coordinate returns at distance three and independent owners handle distance two on a simple six-cycle. The first coordinate alone fixes the cyclic edge order of the six owners. Intersections in both coordinates then fix every physical corner. Repeated factors identify the three projection anchors, leaving two directed path realizations for each $\mathcal B$ set. |
| 232–281 | Heavy-touching edges have at least half as many owners. Deletions reduce that owner count by at most $r^4/32$. The independent subset and two cuts retain enough owners. The chosen heavy endpoints can be confined to one first-bit side. When $\lvert Y\rvert>\lvert U\rvert$, trimming costs at most the factor $\lvert U\rvert/\lvert Y\rvert$ in edges and leaves $2\lvert U\rvert$ vertices. In the other case it keeps all those edges. The resulting $e(F)/v(F)\ge r/R$ and $v(F)\le8N/(Tr)\le(r/(RC_0))^3$ certify the threshold for the actual host. The inherited properness and cycle inverse convert those cycles into distinct original owner sets. |
| 285–347 | The core size exceeds $r^4/2$, with degree ceilings $\Delta=Tr$ and $K$ in the two different graphs. The degree-biased endpoint law gives the ordered three-walk floor by convexity of $d\log d$. A proper path's owner set is independent. Conditioning on all its target priorities leaves one constraint per outside competitor, even when it is shared. The product lower bound and alternating cuts hold for all paths in the same random graph. The path-count matrix moment follows by entrywise Jensen and the Frobenius norm of the symmetric walk-count matrix. |
| 349–410 | A simple six-cycle survives both cuts with probability at most $1/1024$. Any repeated vertex among six cyclic positions has even separation, hence gives a cyclic two-step return. For each slot, at most $\Delta$ backtracks extend a rooted four-walk. Cauchy–Schwarz and the stated Young inequality give the sixth- and fourth-moment orders. In the deterministic core, two-walk coordinate returns consist of doubled backtrack contributions and four ordered returns per conflict. The entrywise ceiling $\Delta$ gives the deterministic fourth trace bound. The quadratic form of $M^2(\Delta I-M)$ bounds distance-three coordinate returns without imposing bipartiteness on the core. |
| 414–453 | Each pair of available labels determines four ordered corner endpoint pairs. Minimality bounds missing labels and the spectrum bounds the endpoint overlap masks. A fixed deleted flag belongs to $st$ intact projections in each of the three positions. Every projection used by a surviving path is determined in the original geometry and tested for anchor survival in $A$. The mask cardinality times the squared $P_3$ moment yields the error uniform over deletions. |
| 457–532 | The new explicit reconstruction is valid for a corner triple, with continuing paths counted separately by $(M^2)_{v_1v_3}$. For each continuation endpoint pair, the first step offers at most $\Delta$ starting corners. In the mixed estimate the clique bound uses only $C$, and the final anchor uses $A$. Summing the mixed indices fixes the otherwise implicit index $x$ as the other label symbol and gives the product of corner degrees of $H_A$ and $H_C$. The $M_P^2$ identity gives exponents $11/2$, $23/4$ and $47/8$ in sequence. Reversal handles the other interior position, and duality exchanges the maps and $s,t$. |
| 536–638 | All four aggregate losses can be bounded by $w r^6/8$ apiece, leaving the ordered path floor $w r^6/2$. The two-orientation inverse gives the claimed set count. The deletion budget supports the final greedy packing step, including the floor term. In the finite-field argument the two support multigraphs have twelve edges, and the sum of signed vertex demands is zero. A fixed successful sign event depends only on its six original coefficient columns. The packing gives independent events under the stated law and the Chernoff lower tail. |

As a check on uniformity in the closure, put $L_6=24/1024+144n_0T^2$. In the small-$\mathcal D$ case the sixth-moment equation gives $X\le L_6r^6$, and thus $\|P_3\|_F\le q_3\sqrt{L_6}\,r^3$. Since $st\le b r^2$, the deletion part of the mask costs at most $q_3\sqrt{12b L_6\rho}\,r^6$. The manuscript can choose its positive rational $\rho_b$ from this bound before seeing the geometry and labels. The other three errors have exponents strictly below six.

## Additional local fixes

1. Introduce “physical graph” and “corner” at the definition of $H_S$ (lines 73–81). Replace “resulting paired graph” at line 337 with “the resulting subgraph $G$ of $H_C$, keeping both diagonals of every selected flag.” Distinguish the trimmed high-degree graph $F$ from this random graph in the roadmap.
2. At lines 472–473 the $x$ in $B_x$ is summed out. Use a subscript for the first coordinate, such as $B_{\mathrm{first}}$ and $I_{\mathrm{first}}$, or define that subscript convention once. At lines 499–513, the most direct way to expose the mixed bound is to display the sum before enlargement as $\sum_{k,y}d_{H_A}(k,y)d_{H_C}(k,y)$. This makes it clear why $\Delta$ is applied on the core factor and why the final anchor is allowed outside $C$.
3. At lines 620–622, make explicit that $53838$ is the sum over the ten representatives with $0$ positive. Sign reversal preserves the collision event, so summing all twenty oriented sign assignments would include each representative's count twice.
4. Replace “original endpoint bound” at line 547 by “endpoint loss from missing labels, incidence and endpoint overlaps.” It will then be immediately clear that the deletion loss had its own budget in the preceding sentence.

The conclusions are scoped to the combined count, fixed bounded order ratio, separately minimal alphabets and intact original projection law. Larger alphabets affect both the $a_Pa_L$ envelope and the missing-label mask. Increasing the aspect ratio affects the uniform constants. Partial incidence geometry calls for new control of lost projection mass and related conflicts. The probability statement is for the specified independent uniform $\mathbb F_5$ model, and its deletion implication concerns the chosen realized collisions on flag-disjoint sets. The manuscript gives a lower bound without an optimality claim.

## Executed checks and scope

- Built this source to a temporary directory with `tectonic -C --keep-logs --outdir <temp> docs/research/gio-balanced-gq-paper/paper.tex` (Tectonic 0.17.0+20260731). The build exited zero, the TeX log search found no warning, overflow or undefined-reference diagnostics, and the process emitted a Fontconfig configuration message. `pdfinfo` confirmed nine pages. Python `pypdf` reported identical extracted text on every page of the fresh build and local draft PDF.
- Archived the companion's exact commit `f42aa108a2f9e15dadebf5c45fa4923cc435742b` into a temporary directory and ran `python -m unittest test_gio_generalized_gq` within its `research` directory using Python 3.13.17. All 22 tests passed in 8.615 seconds.
- Ran the independent check below using Python 3.13.17 via PowerShell `@' ... '@ | python -`. From 40 surviving original flags it reconstructed 80 mixed edges and 40 incidence-side edges in the full level-two graph. The type $\mathcal B$ witness has original flags `(0,1), (0,2), (3,9), (8,5), (9,14), (10,1)`, with each of twelve symbols present twice and the doubled first-coordinate pair disjoint from the four-cycle. The exact check verifies the concrete graph description and exercises the anchored type at a finite size.
- This is a hand reread supported by a published-source applicability audit, compilation and finite checks. Full priority claims and formal certification are outside the review's scope. Mathlab MCP research tools were absent from this session and live reporting was unavailable.

<details>
<summary>Independent Kikuchi and anchored-support check</summary>

SHA-256 of the code block with LF line endings `8daae107f6723466c1e984c8617f5e9a6814ebd00c800e41bae14151fa54295b`.

```python
from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random

def check(points, lines, seed=431021):
    rng = Random(seed)
    flags = sorted((p, line) for line, members in enumerate(lines) for p in members)
    Z = set(rng.sample(flags, len(flags)//8))
    A = set(flags)-Z
    def labels(n, alphabet):
        size = next(a for a in range(2, n+2) if a*(a-1)//2 >= n)
        pairs = list(combinations([(alphabet, i) for i in range(size)],2))
        rng.shuffle(pairs)
        return list(map(frozenset,pairs[:n])), size
    f, a_P = labels(len(points),0)
    g, a_L = labels(len(lines),1)
    supports = {f[p] | g[l]:(p,l) for p,l in A}
    assert len(supports)==len(A)
    symbols = [(j,i) for j,a in enumerate((a_P,a_L)) for i in range(a)]
    pairs = list(map(frozenset,combinations(symbols,2)))
    M = {v for v in pairs if {i for i,_ in v}=={0,1}}
    all_edges = {frozenset((u,v)):supports[u^v]
                 for u,v in combinations(pairs,2) if u^v in supports}
    mixed = {(edge,owner) for edge,owner in all_edges.items() if edge <= M}
    monochrome = {(edge,owner) for edge,owner in all_edges.items() if not (edge & M)}
    assert len(mixed)+len(monochrome)==len(all_edges)
    expected_mixed = {(frozenset((frozenset((x,y)),frozenset((u,v)))),(p,l))
                      for p,l in A for (x,u),(y,v) in product(
                          [tuple(f[p]),tuple(reversed(tuple(f[p])))],
                          [tuple(g[l]),tuple(reversed(tuple(g[l])))])}
    expected_mono = {(frozenset((f[p],g[l])),(p,l)) for p,l in A}
    assert mixed==expected_mixed and len(mixed)==2*len(A)
    assert monochrome==expected_mono and len(monochrome)==len(A)

    H=defaultdict(dict)
    for edge,owner in mixed:
        u,v=sorted(tuple(sorted(w)) for w in edge)
        H[u][v]=H[v][u]=owner
    near={p:{l for l,members in enumerate(lines) if p in members} for p in points}
    F={v:i for i,v in enumerate(f)}
    G={v:i for i,v in enumerate(g)}
    for v0 in sorted(H):
        for v1 in sorted(H[v0]):
            for v2 in sorted(H[v1]):
                for v3 in sorted(H[v2]):
                    path=(v0,v1,v2,v3)
                    if any(len({v[i] for v in path})!=4 for i in (0,1)):
                        continue
                    q=F.get(frozenset((v0[0],v3[0])))
                    l=G.get(frozenset((v0[1],v3[1])))
                    if q is None or l is None or l in near[q]:
                        continue
                    (p,m),= [(p,m) for p in lines[l] for m in near[p]&near[q]]
                    anchors={(q,m),(p,m),(p,l)}
                    if anchors-Z != anchors or f[p]&{v[0] for v in path} or g[m]&{v[1] for v in path}:
                        continue
                    B=anchors|{H[u][v] for u,v in zip(path,path[1:])}
                    assert len(B)==6
                    counts=Counter(sym for p,l in B for sym in (f[p]|g[l]))
                    assert len(counts)==12 and set(counts.values())=={2}
                    fp=Counter(f[i] for i,_ in B)
                    edge,= (v for v,mult in fp.items() if mult==2)
                    assert all(not(v&edge) for v in fp if v!=edge)
                    print('flags',len(A),'mixed edges',len(mixed),'incidence edges',len(monochrome),
                          'type B', sorted(B), 'two-occurrence rows',len(counts))
                    return
    raise AssertionError('the fixture must exercise the type B claim')

duads=list(combinations(range(6),2))
lines=[line for line in combinations(range(15),3)
       if len({x for index in line for x in duads[index]})==6]
check(range(15),lines)
```

</details>
