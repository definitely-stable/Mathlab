# First-pass manuscript referee report

25 November 2026 · Independent internal mathematical review.

**Verdict.** I found no fatal gap in the stated resilient supersaturation theorem or the two downstream claims. I recommend local revisions to the counting exposition. The central transfers survive the audit with original flag owners, separate point and line coordinates, one shared selector, and projections in the intact quadrangle. The review is an internal first pass. It provides a hand audit and targeted exact checks, with the published graph supersaturation theorem as an external input.

**Frozen source.** [reviewed TeX](first-pass-input/paper.tex), 645 lines, SHA-256 `522e08b53b6655281420de82a2eb336b6c0c9ecfd9fcead763e70f70617f718a`. Checkout base `bf40ae71c7d0b6498a6352296eb25761f704e6b7`, with the manuscript present as working-tree content. Line numbers below identify that exact source. I read the complete TeX and its bibliography, derived the checks below independently, and formed this verdict without consulting earlier local reviews or running the companion implementation.

## Proof obligations and findings

### Geometry, pair labels and the conflict cut (lines 44–215)

- The point graph has common-neighbour parameters $s-1$ and $t+1$. A common neighbour off the line of two collinear points would give a second projection onto that line. For a noncollinear pair, each line through one point supplies the unique common neighbour on that line, and the supplied neighbours are distinct. Thus the coefficient of $M_P$ in $M_P^2$ is $s-t-2$, and the restricted eigenvalues are $s-1$ and $-(t+1)$. The same argument with the factors exchanged gives the dual statement.
- The top nontrivial eigenvalue bound gives $2e(M_P[F_x])\le (st+1)d_x^2/v_P+(s-1)d_x$ because $k-(s-1)=st+1$. Injectivity bounds $d_x\le a_P-1$. Distinct pair labels have at most one common symbol, so a collinear pair counted in $e_P(f)$ is counted once across fibres and produces one flag conflict at its unique common line. The line-side count uses its own map.
- An independent owner set under the two global cuts forbids a coordinate return at distance two on a simple cycle. The two adjacent edges would have the same pair in the returning coordinate and intersecting pairs in the other. Their owners are distinct since the two diagonals of one owner are disjoint. Distance three reverses both bits. These facts cover all cyclic distances on a simple six-cycle.
- **Cycle-to-owner inverse.** The first-coordinate labels of the six owners form the edges of a simple abstract $C_6$. Its edge order is determined up to rotation and reversal. Consecutive first- and second-coordinate labels then intersect in exactly one symbol each, fixing every physical corner and its incident diagonal edges. This proves injection on unoriented cycles even if the host graph contains other diagonals of the same owners. A configuration in a subgraph still decodes against the full graph with the same labels.

### The high-degree host graph (lines 219–267)

For the journal theorem, the applicable specialization is uniformity $2$ and $k=3$. A simple graph is a linear $2$-graph, and the $2$-expansion of a six-cycle is the ordinary simple cycle. The threshold is $C v^{4/3}$ and the conclusion concerns at least $c(e/v)^6$ cycle copies. I checked the published statement on p. 700, the expansion convention on p. 701 and the closing graph-case proof in §5.2. The published copy at NSF PAR has SHA-256 `4db967e7acd093aef42a0f88bd7de69a017eef28bed6e4e565b0e32624215e07`. [Journal record](https://doi.org/10.1017/S0963548320000206) · [Published full text](https://par.nsf.gov/servlets/purl/10544237)

- If $r^4/8$ full physical edges meet $Q$, they have at least $r^4/16$ distinct owners. Deletion leaves at least $r^4/32$. The local-minimum bound then gives $|U_1|\ge r^4/[32(1+64J_0)]$. A coherent cut keeps some realization of at least $|U_1|/4$ owners. One selected edge per owner and one chosen heavy endpoint per edge give at least $|U_1|/8$ distinct crossing edges after fixing the chosen endpoint's first bit.
- When $|Y|>|U|$, trimming preserves at least the fraction $|U|/|Y|$ of those $U$–$Y$ edges and leaves $2|U|$ vertices. When $|Y|\le |U|$, it preserves all those edges and leaves at most $2|U|$ vertices. Hence $e(F)/v(F)\ge |U_1|/(16a_Pa_L)\ge r/R$. The full degree sum is $4N$, so $v(F)\le 2|Q|\le 8N/(Tr)\le (r/(RC_0))^3$. These are bounds for the same positive-edge simple graph $F$. The theorem applies to $F$, whose cycles inherit properness from the conflict-free cut and inject into $\mathcal D_A$.

### The shared selector and walk moments (lines 272–397)

- The core removes at most one owner per deleted flag or per heavy-touching edge, and at most $2e(J)/(K+1)$ owners for conflict degree. Its size is more than $r^4/2$. With $4|C|$ directed edges, the endpoint distribution has mass $d(v)/(4|C|)$. Convexity gives a log-degree mean at least $\log(4|C|/(a_Pa_L))$, which gives the asserted lower bound on three-walks.
- **Shared competitors.** Given all target priorities, each outside competitor $j$ contributes one factor $1-\max_{i\in S\cap N(j)}u_i$. This is at least $\prod_{i\in S\cap N(j)}(1-u_i)$. Only after the single factor for each competitor has been bounded does the integrand factor over the independent target priorities. The bound is valid when targets share competitors. For example, two leaves of a three-vertex path are simultaneously selected exactly when the center has highest priority, with probability $1/3$ against the product lower bound $1/4$. Along a proper $i$-path, each cut alternates on $i+1$ distinct symbols, so the two cuts contribute $4^{-i}$. These marginal path bounds all apply to the same random graph $G$. Squaring expected endpoint counts uses Jensen, and $\|M_G^i\|_F^2=\operatorname{tr}(M_G^{2i})$ bounds those squared counts.
- **Sixth trace.** The cycle inverse ensures that the expected number of simple cycles is at most $|\mathcal D_A|/1024$, since the two cuts alternate around the six distinct symbols on each side with probability $(2/2^6)^2$. Any repeated vertex among the six cyclic slots of a bipartite closed walk has an even slot difference, hence cyclic distance two. For a specified return slot, the backtrack has at most $\Delta$ choices once its base vertex is fixed, and the remainder is a rooted four-walk. Summing over six slots gives $\operatorname{tr}(M_G^6)\le12C_6(G)+6\Delta\operatorname{tr}(M_G^4)$. Spectral and expectation Cauchy–Schwarz yield $\mathbb E\operatorname{tr}(M_G^4)\le\sqrt{XY}$. The displayed Young bound gives $X=O(r^6)$ under $|\mathcal D_A|<r^6$, and the fourth trace expectation is $O(r^5)$.
- In the deterministic core, the sum of coordinate-return counts is $8|C|+4e(J_C)$. Backtracks contribute once per coordinate. A nonbacktracking return comes from exactly one conflict and each such conflict has two middle corners and two orientations on the relevant side. Since every entry of $M^2$ is at most $\Delta$, the improper two-walk count gives the deterministic $\operatorname{tr}(M^4)=O(r^5)$. Improper three-walks extend a distance-two return or return at their endpoints in one coordinate. The fibre inequality $h^\top M^3h\le \Delta h^\top M^2h$ follows from the nonnegative eigenvalues of $M^2(\Delta I-M)$ and bounds the latter loss. All these three-walk losses total $O(r^5)$.

### Masks and the mixed count (lines 401–517)

- **Deletion anchors.** Each available pair of labels yields four ordered physical endpoint choices. Missing labels, incidence, and disallowed overlaps between $q,p$ or $m,\ell$ account for $O(r^5)$ such choices. A flag in a designated outer anchor position gives $st$ projections by choosing the other geometrical factor and one incident choice at that factor. At the middle position, choose one other point on its line and one other line at its point, giving $st$ again. The resulting ordered pairs are nonincident by the absence of four-cycles in the incidence graph. Each ordered endpoint pair has a unique projection, with the given flag at just one anchor position. Thus at most $12st|Z|$ ordered physical endpoint choices lose an anchor. Taking the squared-moment bound for $P_3$ gives a path loss $O(r^{11/2})+O(\sqrt{\rho}\,r^6)$, uniformly in $\rho$.
- **Mixed triple injection.** For the first interior first-symbol overlap, let the recorded data be $(j,(x,k),p)$, the neighbour $q$ of $p$ counted by $c_x(p)$, the common symbol $y$, the first-edge flag $(j,m')$ in $C$, and the final anchor $(p,\ell)$ in $A$. Recover $v_0=(x,y)$ and $v_1=(k,z)$ using the other symbol $z$ of $g(m')$. Recover $v_3=(x',y')$ using the other symbol $x'$ of $f(q)$ and the other symbol $y'$ of $g(\ell)$. Hence these choices encode at most one corner triple and the counted certificates cover every such triple. For fixed $v_1,v_3$, at most $\Delta$ possibilities for the initial neighbour $v_0$ can occur. Cauchy–Schwarz and the continuing multiplicity $(M^2)_{v_1v_3}$ give $I_x^2\le B_x\Delta\operatorname{tr}(M^4)$. The mixed factor $A,C$ is essential to this accounting.
- For fixed $(x,p)$, the oriented pair in $f(j)$ has at most two choices for $k$ and at most one $j$ per choice. A set of $C$-flags at one point carrying a common second symbol is a conflict clique, so its size is at most $K+1$. Expanding the sum of $K_{AC}$ factors over $k,y$ removes the orientation choice because $x$ is the other symbol in $f(j)$. It gives $\sum_{k,y}d_{H_A}(k,y)d_{H_C}(k,y)\le 4N\Delta$. The bound remains valid when $A$ is enlarged to $\mathcal I$. The spectral identity gives $G_f=O(r^{11/2})$ with the middle coefficient of either sign. The exponents are $B_x=O(r^{23/4})$ and $I_x=O(r^{47/8})$. Path reversal covers the other interior place, and the dual estimate uses the line-side labels and swaps $s,t$.

### Configuration count, packing and coefficients (lines 106–120 and 519–621)

- **Projection-completed inverse.** Disjointness makes $p$ the sole repeated original point and $m$ the sole repeated original line. The middle flag $(p,m)$ and the other flag incident to each repeated factor recover the anchors. Removing them leaves a simple three-edge path of pairs on each side. The first-coordinate pairs give the flag order up to reversal. A realizing physical path must use that same flag order on the second side. The inner intersections and the complementary endpoints in the first and last pairs recover the corners. Each occurring set therefore has two directed realizations, even when only residual path owners are required to belong to $C$.
- The closure fixes constants before the quadrangle, both labellings and deletions. If $|\mathcal D_A|\ge\delta_b r^6$ the bound is immediate. Otherwise the uniform errors, grouped into improper walks, masks independent of $\rho$, deletion masks, and all interior overlaps, can each be made at most $(w/8)r^6$. The surviving proper paths are then at least $(w/2)r^6$. Dividing by the inverse multiplicity gives at least $(w/4)r^6$ sets. For packing, after choosing $\lfloor\rho_b r^4/6\rfloor$ disjoint sets the deletion budget still permits one further invocation of the theorem.
- **GF(5).** Each support coordinate has exactly two occurrences. Orient its edge between the two flag columns and choose its signed contribution at the tail. Cancellation forces the negative of that signed value at the head. Recovering the raw coordinate by multiplying its signed value by that column's assigned sign establishes a bijection. The assigned column sign makes the divergence $+4$ or $-4$, and precisely enforces its palette sum. The two support multigraphs in the text follow from the coordinate path/cycle inverses. The independent count below confirms all stated integers. A fixed sign on each set in a deterministic flag-disjoint packing gives independent Bernoulli events even if sets share row coordinates. Their means are at least $p_*=5175/51^6$. Since $\mathbb E X\ge p_*m$, the stated Chernoff bound follows, as does the deletion lower bound for hitting those chosen, realized collisions.

## Local revisions

1. **Group the four interior errors explicitly in the closure (lines 516–517 and 528–535).** The text first bounds *each* of the four counts by $O(r^{47/8})$, then allocates $(w/8)r^6$ to each of three remaining error orders after the deletion error. If the reader allocates $(w/8)r^6$ to each individual interior loss, the displayed budget only gives $w r^6/8$ before dividing by two. Insert a sentence that the *sum* of the four counts is $O(r^{47/8})$, and apply the $(w/8)r^6$ budget to that sum. Taking $r_0(b)$ larger supplies exactly this estimate.
2. **Name the choices encoded by the mixed count (lines 459–472).** The phrase “This data recovers all three corners” relies on expanding both $R$ factors into the actual flags and retaining their common symbol as part of the record. Spell out the record and reconstruction above. The proof needs injection of corner triples into these expanded choices, followed by the separate two-walk factor for complete paths.
3. **Specify the positive-vertex domain for the supersaturation statement (lines 219–223).** With zero vertices the written threshold is satisfied and $e(F)/v(F)$ is undefined. Qualify the statement by $v(F)>0$. The graph built in the proof has a positive edge count.
4. **Pin the additive precedent to §3 (lines 141–145).** Keevash, Mubayi, Sudakov and Verstraëte derive equal sums of disjoint $k$-sets from the alternating colours of a rainbow $2k$-cycle in their additive difference graph. The provenance at $k=3$ is correct. A section-level pointer and the qualification about the difference graph would distinguish the exact precedent. [Published primary text, §3](https://people.math.ethz.ch/~sudakovb/rainbowturan.pdf)

## Exact independent checks

The finite-field check used grouped-edge incidence convolution, with each aggregate on a doubled edge weighted by the number of ordered nonzero pairs attaining it. Splitting the groups in two and pairing complementary divergence vectors counts all coefficient assignments without reconstructing tree edges. The independent enumeration gave palette size $51$, alternating $\mathcal D$ count $5643$, and the following $\mathcal B$ counts in lexicographic order of the positive triples containing $0$.

| Positive triple | 012 | 013 | 014 | 015 | 023 | 024 | 025 | 034 | 035 | 045 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Assignments | 5175 | 5346 | 5436 | 5346 | 5436 | 5535 | 5436 | 5346 | 5436 | 5346 |

Minimum $5175$, sum $53838$.

The physical checks used the duad–syntheme quadrangle and the binary zero locus of $ab+cd+e+ef+f$ on nonzero vectors, with each line a singular triple $a,b,a+b$, and the dual of the latter. The script checks the quadrangle axioms on each fixture. It builds independently shuffled minimal pair maps, deletes $\lfloor N/8\rfloor$ original flags and uses the surviving owners with zero-based indices not divisible by five for the core. This stresses the use of $A\setminus C$ and is a check of the component counts. The seed is `431021` for each fixture.

| Order | $\lvert A\rvert$ / $\lvert C\rvert$ | Proper cycle owner sets in $C$ | Projection-completed sets, paths in $C$ and anchors in $A$ | Directed proper paths excluded for a deleted anchor | First interior overlap certificates / distinct corner triples / paths / paths with last anchor in $A\setminus C$ |
| --- | ---: | ---: | ---: | ---: | ---: |
| $(2,2)$ | 40 / 32 | 0 | 1 | 116 | 1267 / 9 / 10 / 1 |
| $(2,4)$ | 119 / 95 | 55 | 94 | 976 | 6385 / 257 / 288 / 50 |
| $(4,2)$ | 119 / 95 | 28 | 73 | 1008 | 5952 / 141 / 157 / 27 |

I checked the $st$ incidence multiplicities in all three positions, the two-orientation inverse, disjoint configuration classes, the conflict-return identity, mixed triple coverage and injectivity, and the sixth-trace bound in five cut/selector realizations per fixture. In fixtures with a proper cycle, I set that cycle's owners' priorities to zero and force its alternating cuts in the first realization to exercise the simple-cycle term. These checks give finite evidence for the bookkeeping. The large-order lower bound uses the proof above. I did not formally certify it in Lean, re-prove the published supersaturation result, render a new manuscript PDF, or audit the novelty of the full paper. Mathlab MCP research tools were absent, so the local report preserves the review and live reporting was unavailable. The code below was run with Python 3.13.17 via PowerShell `@' ... '@ | python -`.

<details>
<summary>Reproduction code for the exact coefficient and shared-competitor checks</summary>

SHA-256 of the code block with LF line endings `71538455346db27fec8c3f1120cb0768810c39f9c27b02b72fee26db23c4e9e4`.

```python
from collections import Counter
from itertools import combinations, product, permutations

def balance_counts(edges):
    mult = Counter(tuple(sorted(e)) for e in edges)
    groups = sorted(mult)
    weights = {m: Counter(sum(x) % 5 for x in product(range(1,5), repeat=m))
               for m in set(mult.values())}
    def half(part):
        counts = Counter()
        for vals in product(range(5), repeat=len(part)):
            v = [0]*6
            w = 1
            for (a,b),x in zip(part,vals):
                v[a] += x
                v[b] -= x
                w *= weights[mult[a,b]][x]
            if w:
                counts[tuple(x % 5 for x in v)] += w
        return counts
    cut = len(groups)//2
    left,right=half(groups[:cut]),half(groups[cut:])
    def at(positive):
        demand = [4 if i in positive else 1 for i in range(6)]
        return sum(w*right[tuple((d-x) % 5 for d,x in zip(demand,key))]
                   for key,w in left.items())
    return at

doubled_cycle=[(i,(i+1)%6) for i in range(6)]*2
anchor_multigraph=[(1,2)]*2+[(0,3),(3,4),(4,5),(5,0)]+[(0,1)]*2+[(2,3),(3,4),(4,5),(5,2)]
flow_d=balance_counts(doubled_cycle)({0,2,4})
flow_b={(0,*pair): balance_counts(anchor_multigraph)({0,*pair})
        for pair in combinations(range(1,6),2)}
palette=sum(sum(values)%5 == 4 for values in product(range(1,5),repeat=4))
good=sum(r[2]>max(r[:2]) for r in permutations(range(3)))
assert (palette,flow_d,min(flow_b.values()),sum(flow_b.values()),good)==(51,5643,5175,53838,2)
print('palette', palette, 'D',flow_d, 'B',flow_b,'minimum',min(flow_b.values()),'total',sum(flow_b.values()))
print('common-competitor leaf targets:',good,'of 6 vs individual-product 1/4')
```

</details>

<details>
<summary>Reproduction code for the physical graph, anchor and path checks</summary>

SHA-256 of the code block with LF line endings `07a821ffd30c57679a1954d96f6c0817a26d3869c5788a281f150da2b8fc23a7`.

```python
from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random

def doily():
    duads = list(combinations(range(6),2))
    return len(duads),[p for p in combinations(range(len(duads)),3)
                      if len(set().union(*(set(duads[i]) for i in p)))==6]

def elliptic():
    def q(n):
        a,b,c,d,e,f = ((n>>i)&1 for i in range(6))
        return (a*b+c*d+e+e*f+f)%2
    ps = [v for v in range(1,64) if q(v)==0]
    idx = {v:i for i,v in enumerate(ps)}
    ls = sorted({tuple(sorted((idx[a],idx[b],idx[a^b])))
                 for a,b in combinations(ps,2) if a^b in idx})
    return len(ps),ls

def canonical(c):
    return min(tuple(c[i:]+c[:i]) for c in (c,c[::-1]) for i in range(len(c)))

def run(n,ls,st,seed):
    r=Random(seed)
    s,t=st
    pts=list(range(n)); lines=list(range(len(ls)))
    fs=sorted((p,l) for l in lines for p in ls[l]); flags=set(fs)
    assert len(fs)==(s+1)*(t+1)*(s*t+1)
    assert set(Counter(p for p,l in fs).values())=={t+1}
    assert all(len(line)==s+1 for line in ls)
    ptslines={p:{l for l in lines if p in ls[l]} for p in pts}
    common={frozenset((p,q)): sorted(ptslines[p]&ptslines[q])
            for p,q in combinations(pts,2)}
    assert all(len(m)<=1 for m in common.values())
    near={p:{q for q in pts if q!=p and common[frozenset((p,q))]} for p in pts}
    projections={}
    positions=[Counter(),Counter(),Counter()]
    for (q,l) in set(product(pts,lines))-flags:
        (p,m),= [(p,m) for p in ls[l] for m in common[frozenset((p,q))]]
        anchors=((q,m),(p,m),(p,l))
        assert len(set(anchors))==3 and set(anchors)<=flags
        projections[q,l]=anchors
        for cnt,h in zip(positions,anchors):
            cnt[h]+=1
    assert all(set(cnt)==flags and set(cnt.values())=={s*t} for cnt in positions)
    def labels(num):
        a=next(a for a in range(2,num+2) if a*(a-1)//2>=num)
        pairs=list(combinations(range(a),2))
        r.shuffle(pairs)
        return pairs[:num]
    f,g=labels(n),labels(len(ls))
    Dp={x:i for i,x in enumerate(f)}
    Dl={x:i for i,x in enumerate(g)}
    A=flags-set(r.sample(fs, len(fs)//8))
    C={h for i,h in enumerate(sorted(A)) if i%5!=0}
    def adj(S):
        adj=defaultdict(dict)
        for p,l in sorted(S):
            x,k=f[p]; y,z=g[l]
            for a,b in [((x,y),(k,z)),((x,z),(k,y))]:
                assert b not in adj[a]
                adj[a][b]=adj[b][a]=(p,l)
        return adj
    H=adj(C)
    d=max(map(len,H.values()))
    def conflict(a,b):
        p,l=a;q,m=b
        return (p==q and set(g[l])&set(g[m])) or (l==m and set(f[p])&set(f[q]))
    J={a:{b for b in C if a!=b and conflict(a,b)} for a in C}
    step2=Counter((a,c) for a in H for b in H[a] for c in H[b])
    two_returns=[sum(v for (a,c),v in step2.items() if a[i]==c[i]) for i in (0,1)]
    assert sum(two_returns)==8*len(C)+2*sum(map(len,J.values()))
    def walk3():
        for a in H:
            for b in H[a]:
                for c in H[b]:
                    for e in H[c]:
                        yield (a,b,c,e)
    def proper(v):
        return all(len({u[i] for u in v})==len(v) for i in (0,1))
    def owners(v):
        return tuple(H[a][b] for a,b in zip(v,v[1:]))
    triples={}
    mixed_paths=Counter()
    bsets=defaultdict(set)
    dsets=defaultdict(set)
    endpoints_bad_z=0
    anchor_outside_core=[0,0]
    fixed_last_outside=0
    for v in walk3():
        if not proper(v): continue
        a,b,c,e=v
        key=(Dp.get(tuple(sorted((a[0],e[0])))),Dl.get(tuple(sorted((a[1],e[1])))))
        if key not in projections: continue
        anchors=projections[key]
        if not set(anchors)<=A:
            endpoints_bad_z+=1
            continue
        q,l=key
        p,m=anchors[1]
        if set(f[q])&set(f[p]) or set(g[l])&set(g[m]): continue
        if b[0] in f[p]:
            j,other=H[a][b]
            cert=(j,other,p,l,q,a[0],b[0],a[1])
            triple=(a,b,e)
            assert triples.setdefault(triple,cert)==cert
            mixed_paths[triple]+=1
            if anchors[-1] not in C: fixed_last_outside+=1
        if not set(f[p])&{u[0] for u in v} and not set(g[m])&{u[1] for u in v}:
            ids=frozenset((*owners(v),*anchors))
            assert len(ids)==6
            bsets[ids].add(v)
            anchor_outside_core[0]+=int(not set(anchors)<=C)
            anchor_outside_core[1]+=int(anchors[-1] not in C)
    certificates=set()
    for (j,other),(p,l) in product(C,A):
        for x,k in (f[j],f[j][::-1]):
            if k not in f[p]: continue
            for y in set(g[other])&set(g[l]):
                for q in near[p]:
                    if x in f[q]:
                        certificates.add((j,other,p,l,q,x,k,y))
    assert len(triples)==len(set(triples.values())) and set(triples.values())<=certificates
    assert all(multiplicity<=step2[b,e] for (a,b,e),multiplicity in mixed_paths.items())
    assert sum(mixed_paths.values())**2 <= len(certificates)*d*sum(v*v for v in step2.values())
    for ids,walks in bsets.items():
        v=next(iter(walks))
        assert walks=={v,v[::-1]}
        pc=Counter(p for p,l in ids)
        lc=Counter(l for p,l in ids)
        assert sorted(pc.values())==sorted(lc.values())==[1,1,1,1,2]
        (p,)=tuple(x for x,d in pc.items() if d==2)
        (m,)=tuple(y for y,d in lc.items() if d==2)
        assert (p,m) in ids
    def paths(graph,length,valid):
        def grow(path):
            if len(path)==length:
                yield path
            else:
                for u in graph[path[-1]]:
                    if valid(path,u):
                        yield from grow(path+(u,))
        for a in graph:
            yield from grow((a,))
    def cycles(graph,valid):
        return {canonical(v) for v in paths(graph,6,valid) if v[0] in graph[v[-1]]}
    cys=cycles(H,lambda path,u:proper(path+(u,)))
    for v in cys:
        ids=frozenset(owners(v+(v[0],)))
        assert len(ids)==6
        dsets[ids].add(v)
    assert all(len(vs)==1 for vs in dsets.values())
    assert set(bsets).isdisjoint(dsets)
    for i in range(5):
        ur={owner:r.random() for owner in sorted(C)}
        cut=[[r.randrange(2) for _ in range(max(max(a) for a in pairs)+1)] for pairs in (f,g)]
        if i==0 and cys:
            forced=min(cys)
            for owner in owners(forced+(forced[0],)):ur[owner]=0
            for j,v in enumerate(forced):
                for k in (0,1):cut[k][v[k]]=j%2
        selected={a for a in C if all(ur[a]<ur[b] for b in J[a]) and
                 all(bits[pair[0]]!=bits[pair[1]]
                     for bits,pair in zip(cut,(f[a[0]],g[a[1]])))}
        G=adj(selected)
        gsix=cycles(G,lambda path,u:u not in path)
        assert all(proper(v) and v in cys for v in gsix)
        counts=[]
        for h in (2,3):
            step=Counter((v[0],v[-1]) for v in paths(G,h+1,lambda path,u:True))
            counts.append(sum(n*n for n in step.values()))
        if i==0 and cys: assert gsix
        assert counts[1]<=12*len(gsix)+6*d*counts[0]
    print(st, f'labels {len(f)}/{len(g)} A/C {len(A)}/{len(C)} D(C) {len(dsets)} B(paths in C, anchors in A) {len(bsets)}',
          'good path witnesses with some/last anchor outside C',anchor_outside_core,
          'paths excluded for a deleted anchor',endpoints_bad_z,
          'first interior certificates/triples/paths/paths with last anchor outside C',
          len(certificates),len(triples),sum(mixed_paths.values()),fixed_last_outside)

n,d=doily();run(n,d,(2,2),431021)
n,e=elliptic();run(n,e,(2,4),431021)
run(len(e),[tuple(l for l,ln in enumerate(e) if p in ln) for p in range(n)],(4,2),431021)
```

</details>
