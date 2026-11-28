# Third-pass manuscript referee report

25 November 2026 · Independent internal mathematical review.

**Verdict.** I found no mathematical defect requiring a change to Theorem 1. The lower bound under adversarial flag deletion, the projection completion in §4, and the new matching upper bound in §5.2 all survive the audit. The mathematical draft is ready for external review after the small clarifications below. The public package still needs author-supplied metadata and a revision-specific statement of the Lean coverage.

I reviewed [paper.tex](paper.tex), 726 lines, SHA-256 `df05d904e002209f64e733bfea569cf49f6e5d5c3da841c8e2530e09900c592e`, and [references.bib](references.bib), SHA-256 `3656e4fae78346aff2930ca986e56b292dbae8d73fd76af25730480859123e14`. The checkout base was `bf40ae71c7d0b6498a6352296eb25761f704e6b7`. The source and bibliography were working-tree files at this revision.

## Lower bound and projection completion

**Graph and flags (lines 68–123, 183–297).** An edge of $H_S$ determines one original flag because the two injective pair maps recover its original point and line. The two diagonals from one flag have no common corner. On a proper six-cycle each coordinate sequence is a simple six-cycle. Its first-coordinate pair labels determine the circular order of the six owners, and consecutive labels on the two sides recover each corner. In $\mathcal B_A$ the two repeated original factors recover all three anchors, leaving a common owner order on the two coordinate paths up to simultaneous reversal. Thus the two families count sets rather than embeddings, and each certified $\mathcal B_A$ set costs exactly two directed path witnesses even when the path owners are restricted to $C$.

The high-degree argument uses the actual trimmed simple graph $F$. The owner set is independent in the source conflict graph, and coherent cuts exclude the distance-three coordinate returns. Independence excludes distance-two returns. The numerical inequalities $e(F)/v(F)\ge r/R$ and $v(F)\le(r/(RC_0))^3$ certify the threshold for the same nonempty $F$. Jiang–Yepremyan Theorem 1.1 with uniformity $2$ and $k=3$ counts ordinary six-cycles. The manuscript's cut and its owner inverse transfer those cycles to $\mathcal D_A$. I rechecked the statement on p. 700 and the graph proof in §5.2. [Published theorem and proof](https://sites.miamioh.edu/jiangt/files/2021/12/supersaturation-cpc.pdf)

**The moments used to discard paths (lines 301–428).** The three-walk floor applies to the uncut $H_C$. Both path retention probabilities come from the same local-minimum selector followed by the same two cuts. Once the target priorities are fixed, a shared outside neighbour contributes a single factor $1-\max u_i$, which is at least the product of the factors $1-u_i$. This handles shared competition without any independent-event approximation. A cyclic repeat in a nonsimple bipartite six-walk has even separation. Among slots numbered modulo six, that gives one of six two-step return slots. For a fixed slot, a rooted four-walk has at most $\Delta$ possible attached backtracks. This gives the sixth-trace estimate and then the two squared endpoint-moment orders. In the uncut core the conflict identity $Q_x+Q_y=8|C|+4e(J_C)$ counts a backtrack on both sides and four ordered returns for each conflict. With $(M^2)_{uv}\le \Delta$ this gives the deterministic fourth trace. Distance-three coordinate returns are bounded by the quadratic form of $M^2(\Delta I-M)$. The sum of the improper three-walk counts is $O_b(r^5)$.

**Endpoint masks and adversarial deletions (lines 432–471).** One pair of unordered labels produces four ordered corner endpoint pairs, from the two choices of order on each side. The minimal alphabets leave fewer than $a_P$ and $a_L$ unused labels. Missing labels, incidence and the two endpoint overlaps therefore contribute an $O_b(r^5)$ mask. In the point-side overlap count, a collinear ordered pair $(q,p)$ has one common line $m$, leaving at most $t$ choices for $\ell$. The line-side count has $s$ in the same role.

Every flag occurs in exactly $st$ unique intact projections in each anchor position. In the middle position one chooses another point on the fixed line and another line through the fixed point. For either outer position the first choice is the other point on the given line or the other line at the given point, followed by the corresponding incident choice. All produce nonincident endpoint pairs by the absence of an incidence four-cycle. Uniqueness of projection makes the choices distinct. A flag cannot occur in two positions of that same projection. The resulting union bound is at most $12st|Z|$ ordered corner endpoint pairs for arbitrary $Z$, including when many deleted flags share an original point or line. Projection is evaluated in the intact quadrangle and then tested for flag survival in $A$.

For an explicit uniformity check, put $L_6=24/1024+144n_0T^2$. The sixth-trace inequality in the small-$\mathcal D_A$ case gives $\|P_3\|_F\le q_3\sqrt{L_6}\,r^3$. By Cauchy–Schwarz the deletion mask then loses at most $q_3\sqrt{12b L_6\rho}\,r^6$, using $st\le br^2$ and $|Z|\le \rho r^4$. This coefficient is independent of the geometry, both maps and the particular deletions, so a single positive rational $\rho_b$ suffices.

**The mixed estimate (lines 475–550).** For the first interior first-coordinate overlap, the first-edge flag $(j,m')$ belongs to $C$ and the last anchor $(p,\ell)$ belongs to $A$. Expanding the factors $c_x(p)K_{AC}(p,j)$ retains these two actual flags, the shared second symbol $y$, the oriented label $(x,k)$ and the original neighbour $q$ of $p$. The complementary entries in $g(m')$, $f(q)$ and $g(\ell)$ reconstruct $v_1$, $v_3$ and their relation to $v_0=(x,y)$. Thus the map into the expanded sum is injective on triples $(v_0,v_1,v_3)$. For each triple, $\left(M^2\right)_{v_1v_3}$ bounds the number of full walks that continue it. With $\Delta$ choices of $v_0$ at a fixed $(v_1,v_3)$, Cauchy–Schwarz gives the stated $I_{\mathrm{first}}^2\le B_{\mathrm{first}}\Delta\operatorname{tr}(M^4)$.

For fixed $(x,p)$ there are at most two choices of $k$ and at most one $j$ per choice, giving the $2G_f$ term. The clique bound $K+1$ is on $R_C$, and $\sum_yR_A(p,y)\le 2(t+1)$ uses the original degree. In the sum of the $K_{AC}$ terms the orientation variable $x$ is uniquely the other symbol of $f(j)$ once $j,k$ are fixed. Rearrangement gives the exact degree product $\sum_{k,y}d_{H_A}(k,y)d_{H_C}(k,y)\le 4N\Delta$. Using $\Delta$ on $H_C$ here is essential. The square bound for $B_{\mathrm{first}}$ has prefactor $16(t+1)(K+1)N\Delta$. The spectral fibre formula yields $G_f=O_b(r^{11/2})$, so $B_{\mathrm{first}}=O_b(r^{23/4})$ and $I_{\mathrm{first}}=O_b(r^{47/8})$. Reversal and the independent line-side calculation cover the remaining three cases without requiring equal order or a relation between the pair maps.

**Closure (lines 556–578).** The four aggregate error bounds are the improper walks, the endpoint losses excluding deletion, the deleted-anchor loss, and the sum of the four interior obstructions. These costs are at most $wr^6/8$ apiece with the stated order of choosing constants. Every accepted walk uses three path owners from $C$ and three surviving anchors from $A$. The inverse yields $|\mathcal B_A|\ge wr^6/4$ in the low-degree case with few cycle sets. The count for the union is uniform over the two maps and $Z$.

## Matching upper bound

**Sampling and synchronized cycle order (lines 582–601).** Write $M(a)=\binom a2$. A uniform injection maps a fixed ordered list of $k$ distinct original factors to a uniform ordered sample of $k$ distinct labels, with denominator $(M(a))_k$. For $k=4,6$ the prescribed-cycle probability is exactly $(a)_k/(M(a))_k$. Given the labels in order, consecutive pair intersections recover the ordered corners on that side. The larger numerator $a^k$ in the manuscript is safe. An ordered list of six owners is fixed before either map is sampled, and only lists with distinct original point and line factors can realize $\mathcal D$. The two cycle events require the *same order* on both sides and are independent under the chosen law. Every valid set has a list and each list gives at most one set. Thus the bound $O(N^6a_P^{-6}a_L^{-6})$ applies to the number of sets without dividing out orientations.

**Anchored encodings (lines 603–613).** Fix the ordered triple of original path owners and the original nonincident endpoint pair before sampling the maps. These data determine the three anchor flags in the intact quadrangle, and thus at most one unordered union of six flags. A realization forces four distinct original factors on each side, with the endpoint factor closing the three edge labels into a four-cycle in the fixed order. Candidates lacking those distinct factors have zero chance of a realization. Keeping only these necessary pair events discards the additional anchor-label disjointness requirement, which can only increase the expected count. For comparison, if the fifth original factor on a given side is also distinct, enforcing that requirement changes the exact numerator and denominator to $(a)_4\binom{a-4}{2}/(M(a))_5$. This confirms that the displayed upper bound need not assume independence between the closing four-cycle and the fifth label.

**Sharpness quantifiers (lines 614–620 and 125–138).** From the exact geometry counts and fixed balance, $N=\Theta_b(r^4)$ and $v_P,v_L=\Theta_b(r^3)$, so minimality gives $a_P,a_L=\Theta_b(r^{3/2})$. The two expectation exponents are respectively $24-18=6$ and $12+6-12=6$. Take a single pair of maps whose total is at most the expectation. In fact, for either family $\mathcal F=\mathcal D,\mathcal B$, one has $\mathcal F_A=\{S\in\mathcal F_{\mathcal I}: S\subseteq A\}$, because original labels and projections are fixed. Hence the same pair of maps gives the upper bound for every surviving subset, even when deletions are chosen after seeing the maps. This matches the exponent of the universal lower bound. The upper bound is an existence statement for each geometry, with a constant uniform over geometries at fixed $b$.

## Actionable edits and release assessment

1. At lines 126–138 explicitly quantify $C_b>0$ alongside $\rho_b,\delta_b,r_0(b)$. The present final clause already communicates uniform dependence, and the edit makes the quantifier order immediately visible.
2. At lines 74–75 replace “The maps are deterministic throughout” with “For the lower bound the maps are fixed and may be chosen jointly.” Section 5.2 samples this same pair of injections temporarily for its existence proof.
3. At lines 603–613 add one short sentence that a candidate with a repeated factor on either side has zero chance of realization and that the upper bound deliberately drops the disjointness test on the fifth label. The current larger count is correct, and this sentence makes the use of independence transparent.
4. The earlier issues concerning the four separate interior losses, the mixed triple coordinates and the $v(F)>0$ domain remain resolved. The Keevash citation now points correctly to the equal-sums argument at the opening of §3, p. 117. The Kikuchi paragraph uses the published mixed-pair restriction, and its argument distinguishing the disconnected first-side projection of $\mathcal B$ is accurate. [Keevash et al.](https://people.math.ethz.ch/~sudakovb/rainbowturan.pdf) · [Hsieh et al., §3.1](https://people.math.ethz.ch/~sudakovb/even-covers-edge-colored-graphs.pdf)

The abstract can safely claim order optimality for these two families and these fixed-balance minimal alphabets. The proof supports an internal referee verdict, a reproducibly compiled manuscript, finite evidence with original owners and restricted published-source applicability. The public release should put author-supplied metadata in the currently empty author field and complete the repository's verification and explicit Lean-status record for the final statement. These are separate from this proof review. The first moments give an upper example for the sum of the two specified families. The probabilistic corollary concerns the stated independent coefficient law. [Mathlab preprint criteria](../../../preprints/README.md)

## Executed checks

- Built the exact source with `tectonic -C --keep-logs --outdir <temp> docs/research/gio-balanced-gq-paper/paper.tex` using Tectonic 0.17.0+20260731. It exited zero and produced ten pages. TeX log search found no warning, overfull or undefined-reference diagnostics. The executable emitted its Fontconfig configuration message. Python `pypdf` found identical extracted page text in the fresh build and repository draft PDF. This was a text and build check.
- Archived commit `f42aa108a2f9e15dadebf5c45fa4923cc435742b` to a temporary directory and ran `python -m unittest test_gio_generalized_gq` in its `research` directory. All 22 tests passed on Python 3.13.17.
- Ran the independent code below using Python 3.13.17 via PowerShell `@' ... '@ | python -`. The fixture starts with the binary elliptic quadrangle and its dual. The 11 deleted flags have the largest anchor loads among proper paths in the full physical graph for the seeded labellings. A proper surviving anchor can still be outside the chosen core. The checks exercise the combinatorial components at finite size, with a chosen core and deletion size outside the asymptotic theorem's quantified range.

| Order | Surviving flags / core | Missing, incident, first overlap, second overlap, deleted-anchor masks | Projection-completed sets with paths in $H_A$ / $H_C$ | First-coordinate / second-coordinate bad paths with a counted anchor in $A\setminus C$ |
| --- | ---: | ---: | ---: | ---: |
| $(2,4)$ | 124 / 103 | 180, 540, 1536, 1504, 960 | 209 / 110 | 69 / 61 |
| $(4,2)$ | 124 / 103 | 180, 540, 1728, 2112, 940 | 166 / 96 | 41 / 49 |

The anchor counts were exactly $st=8$ in each position on each fixture. Each realized anchored set decoded from its original flag encoding with exactly two directed paths, and each mixed certificate decoded its corner triple. The direct mixed sum agreed with the product of the two corner degrees. The one-alphabet exact counts at sizes $6,7,8$ were respectively $(720,360)$, $(5040,2520)$ and $(20160,10080)$ for ordered six-cycles and ordered three-edge paths closed by an endpoint label with a disjoint fifth label.

This report is a hand audit supported by exact finite calculations. The Lean check is tracked independently. Live Mathlab MCP research tools were unavailable.

<details>
<summary>Independent deletion, projection, mixed-count and random-label checks</summary>

SHA-256 of the code block with LF line endings `1f98ad40fe85127cc007b9f996a68b21411f03b47755137c8217a93fc6d0b1a5`.

```python
from collections import Counter, defaultdict
from itertools import combinations, product
from math import comb, perm
from random import Random

def quadrangle():
    def singular(v):
        a,b,c,d,e,f=(v >> j & 1 for j in range(6))
        return not ((a*b+c*d+e+e*f+f)%2)
    points=[n for n in range(1,64) if singular(n)]
    i={v:k for k,v in enumerate(points)}
    return len(points),sorted({tuple(sorted((i[u],i[v],i[u^v])))
                               for u,v in combinations(points,2) if u^v in i})

def check(n, lines, order):
    s,t=order
    rng=Random(629917)
    flags={(p,l) for l,pts in enumerate(lines) for p in pts}
    on=[{l for l,pts in enumerate(lines) if p in pts} for p in range(n)]
    assert all(len(q)==s+1 for q in lines) and all(len(ls)==t+1 for ls in on)
    assert all(len(on[p]&on[q])<=1 for p,q in combinations(range(n),2))
    projections={}
    for q,l in product(range(n),range(len(lines))):
        if l not in on[q]:
            (p,m),=[(p,m) for p in lines[l] for m in on[p]&on[q]]
            projections[q,l]=((q,m),(p,m),(p,l))
    for i in range(3):
        cnt=Counter(a[i] for a in projections.values())
        assert set(cnt)==flags and set(cnt.values())=={s*t}
    def labels(n):
        a=next(a for a in range(2,n+2) if comb(a,2)>=n)
        pairs=list(combinations(range(a),2))
        image=pairs[:]
        rng.shuffle(image)
        return image[:n],pairs
    f,all_f=labels(n)
    g,all_g=labels(len(lines))
    point={pair:p for p,pair in enumerate(f)}
    line={pair:l for l,pair in enumerate(g)}

    def graph(S):
        H=defaultdict(dict)
        for p,l in S:
            x,u=f[p]; y,v=g[l]
            for a,b in (((x,y),(u,v)), ((x,v),(u,y))):
                assert b not in H[a]
                H[a][b]=H[b][a]=(p,l)
        return H
    def proper_paths(H):
        for a in H:
            for b in H[a]:
                for c in H[b]:
                    for d in H[c]:
                        path=(a,b,c,d)
                        if all(len({v[j] for v in path})==4 for j in (0,1)):
                            yield path
    masks=[set() for _ in range(5)]
    for a,b in product(all_f,all_g):
        u,v=a; x,y=b
        ends={((u,x),(v,y)),((u,y),(v,x)),((v,x),(u,y)),((v,y),(u,x))}
        p,l=point.get(a),line.get(b)
        if p is None or l is None:
            masks[0].update(ends)
        elif (p,l) in flags:
            masks[1].update(ends)
        else:
            anchors=projections[p,l]
            q,m=anchors[1]
            if set(f[p]) & set(f[q]): masks[2].update(ends)
            if set(g[l]) & set(g[m]): masks[3].update(ends)
    def anchor_tuple(path):
        a,_,_,d=path
        p=point.get(tuple(sorted((a[0],d[0]))))
        l=line.get(tuple(sorted((a[1],d[1]))))
        return projections.get((p,l),())
    Hfull=graph(flags)
    load=Counter(flag for path in proper_paths(Hfull) for flag in anchor_tuple(path))
    Z=set(sorted(flags,key=lambda h:(-load[h],h))[:11])
    A=flags-Z
    C={h for i,h in enumerate(sorted(A)) if i%6}
    H_A,H_C=graph(A),graph(C)
    for a,b in product(all_f,all_g):
        p,l=point.get(a),line.get(b)
        if any(flag in Z for flag in projections.get((p,l),())):
            u,v=a; x,y=b
            masks[4].update({((u,x),(v,y)),((u,y),(v,x)),((v,x),(u,y)),((v,y),(u,x))})
    m_P,m_L=len(all_f)-len(f),len(all_g)-len(g)
    e_P=sum(bool(on[p]&on[q]) and bool(set(f[p])&set(f[q]))
            for p,q in combinations(range(n),2))
    e_L=sum(bool(set(lines[l])&set(lines[m])) and bool(set(g[l])&set(g[m]))
            for l,m in combinations(range(len(lines)),2))
    assert len(masks[0])==4*(m_P*len(g)+m_L*len(f)+m_P*m_L)
    assert len(masks[1])==4*len(flags)
    assert len(masks[2])<=8*t*e_P and len(masks[3])<=8*s*e_L
    assert len(masks[4])<=12*s*t*len(Z)

    def B_sets(H):
        result=defaultdict(set)
        for path in proper_paths(H):
            a,b,c,d=path
            if any((a,d) in mask for mask in masks): continue
            anchors=anchor_tuple(path)
            assert len(anchors)==3 and set(anchors)<=A
            p,m=anchors[1]
            if set(f[p])&{v[0] for v in path} or set(g[m])&{v[1] for v in path}: continue
            owners=(H[a][b],H[b][c],H[c][d])
            ends=(anchors[0][0],anchors[-1][1])
            for side,labels_on_side in enumerate((f,g)):
                factors=tuple(owner[side] for owner in owners)+(ends[side],anchors[1][side])
                assert len(set(factors))==5
                pairs=[set(labels_on_side[i]) for i in factors[:4]]
                assert len(set().union(*pairs))==4
                by_intersections=[pairs[j-1]&pairs[j] for j in range(4)]
                assert by_intersections==[{v[side]} for v in path]
            ids=frozenset((*anchors,*owners))
            assert len(ids)==6
            result[ids].add(path)
        for paths in result.values():
            path=next(iter(paths))
            assert paths=={path,path[::-1]}
        return result
    B_A,B_C=B_sets(H_A),B_sets(H_C)
    assert B_C.keys()<=B_A.keys()

    step2=Counter((a,c) for a in H_C for b in H_C[a] for c in H_C[b])
    step3=Counter((a,d) for a,b,c,d in proper_paths(H_C))
    union=set().union(*masks)
    assert sum(step3[e] for e in union)**2 <= len(union)*sum(x*x for x in step3.values())
    extra={}
    for side in (0,1):
        Fs,Gs,sym_on=(f,g,on) if side==0 else (g,f,[set(pts) for pts in lines])
        def directed_flag(h):
            return h if side==0 else h[::-1]
        Cs={directed_flag(h) for h in C}
        As={directed_flag(h) for h in A}
        near=[{p for p in range(len(Fs)) if p!=q and sym_on[p]&sym_on[q]}
              for q in range(len(Fs))]
        D=defaultdict(list)
        for p,l in As:
            for k,y in product(Fs[p],Gs[l]):
                D[k,y].append((p,l))
        direct_sum=cert_count=0
        for j,mprime in Cs:
            for k,y in product(Fs[j],Gs[mprime]):
                x,=set(Fs[j])-{k}
                direct_sum+=len(D[k,y])
                cert_count+=sum(sum(x in Fs[q] for q in near[p]) for p,_ in D[k,y])
        assert direct_sum==sum(len(H_A[v])*len(H_C[v]) for v in H_C)
        seen={}
        counts=Counter()
        outside_C=0
        for path in proper_paths(H_C):
            a,b,c,d=path
            if any((a,d) in mask for mask in masks): continue
            anchors=anchor_tuple(path)
            p=anchors[1][side]
            if b[side] not in Fs[p]: continue
            other=1-side
            owner=directed_flag(H_C[a][b])
            anchor=directed_flag(anchors[-1] if side==0 else anchors[0])
            q=(anchors[0] if side==0 else anchors[-1])[side]
            assert owner in Cs and anchor in As and q in near[p]
            assert a[side] in Fs[q] and anchor in D[b[side],a[other]]
            certificate=(owner,anchor,q,a[side],b[side],a[other])
            triple=(a,b,d)
            assert seen.setdefault(certificate,triple)==triple
            outside_C+=int(anchor not in Cs)
            counts[triple]+=1
        assert len(seen)==len(set(seen.values())) and len(seen)<=cert_count
        assert all(n<=step2[b,d] for (a,b,d),n in counts.items())
        assert sum(counts.values())**2<=cert_count*max(map(len,H_C.values()))*sum(x*x for x in step2.values())
        extra[side]=(cert_count,len(counts),sum(counts.values()),outside_C)
    print(order, 'A/C',len(A),len(C),'masks',list(map(len,masks)),
          'B_A/B_C',len(B_A),len(B_C),'mixed cert/triple/path/outside',extra)

n,lines=quadrangle()
check(n,lines,(2,4))
dual=[tuple(l for l,pts in enumerate(lines) if p in pts) for p in range(n)]
check(len(lines),dual,(4,2))

for a in (6,7,8):
    pairs=list(map(frozenset,combinations(range(a),2)))
    neighbours={e:[f for f in pairs if len(e&f)==1] for e in pairs}
    def runs(edges, symbols, size):
        if len(edges)==size:
            yield edges,symbols
        else:
            for edge in neighbours[edges[-1]]:
                if len(edge&symbols)==1 and (len(edges)==1 or not (edge&edges[-2])):
                    yield from runs((*edges,edge),symbols|edge,size)
    count6=count4=0
    for e in pairs:
        for edges,_ in runs((e,),e,5):
            count6+=int(((edges[0]-edges[1]) | (edges[-1]-edges[-2])) in pairs)
        for edges,symbols in runs((e,),e,3):
            assert ((edges[0]-edges[1]) | (edges[-1]-edges[-2])) in pairs
            count4+=sum(not (anchor&symbols) for anchor in pairs)
    assert count6==perm(a,6) and count4==perm(a,4)*comb(a-4,2)
    print('alphabet',a,'ordered cycle / ordered path plus disjoint pair',count6,count4)
```

</details>
