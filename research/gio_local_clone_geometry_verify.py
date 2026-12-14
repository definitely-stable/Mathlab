"""Independent exact literal incidence, label, and paired graph audit."""
from collections import Counter, defaultdict
from itertools import combinations, permutations
import hashlib, json


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def verify_geometry(row):
    F = [tuple(z) for z in row['flags']]
    s, t = row['s'], row['t']
    np, nl = len(row['f']), len(row['g'])
    require(len(F) == len(set(F)) == (s+1)*(t+1)*(s*t+1), 'flag census')
    require(np == (s+1)*(s*t+1) and nl == (t+1)*(s*t+1), 'factor census')
    on, through = defaultdict(set), defaultdict(set)
    for p, l in F:
        require(0 <= p < np and 0 <= l < nl, 'factor domain')
        on[p].add(l)
        through[l].add(p)
    require(all(len(on[p]) == t+1 for p in range(np)) and
            all(len(through[l]) == s+1 for l in range(nl)), 'regularity')
    col = defaultdict(set)
    for l in through:
        for p, q in combinations(sorted(through[l]), 2):
            require(q not in col[p], 'partial linearity')
            col[p].add(q)
            col[q].add(p)
    for p in range(np):
        for l in range(nl):
            if l not in on[p]:
                require(len(col[p] & through[l]) == 1, 'unique FULL projection')
    return True


def verify(row):
    verify_geometry(row)
    F = [tuple(z) for z in row['flags']]
    f, g = list(map(tuple, row['f'])), list(map(tuple, row['g']))
    m, ids = row['m'], row['owners']
    S = set(ids)
    require(type(m) is int and m >= 3 and len(ids) == len(S) == 3*m and
            all(type(i) is int and 0 <= i < len(F) for i in S), 'owner domain')
    sizes = []
    for labels in (f, g):
        require(len(set(labels)) == len(labels) and all(0 <= a < b for a,b in labels), 'injectivity')
        a = 1+max(max(p) for p in labels)
        require(a*(a-1)//2 >= len(labels) > (a-1)*(a-2)//2, 'minimal alphabet')
        sizes.append(a)
    pts, lns = ({F[i][j] for i in S} for j in (0,1))
    require(len(pts) == len(lns) == 3*m, 'matching')
    require({(p,l) for p,l in F if p in pts and l in lns} == {F[i] for i in S}, 'induced matching')
    for k,i in enumerate(ids):
        p,l = F[i]
        require(f[p] == g[l] == (k//m, 3+k%m), 'clone labelling')
        for j,(q,h) in enumerate(F):
            if i != j:
                require(not ((p==q and set(g[l])&set(g[h])) or
                             (l==h and set(f[p])&set(f[q]))), 'FULL conflict isolation')
    adj, full = defaultdict(dict), Counter()
    full_owner = {}
    for i,(p,l) in enumerate(F):
        a,b = f[p]; x,y = g[l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            key=tuple(sorted((u,v)))
            require(key not in full_owner, 'unique physical owner')
            full_owner[key]=i
            full[u]+=1; full[v]+=1
            if i in S:
                adj[u][v]=i; adj[v][u]=i
    centers = [(k,k) for k in range(3)]
    leaves = [(j,j) for j in range(3,3+m)]
    for i,u in enumerate(centers):
        require(adj[u] == {v:ids[i*m+j] for j,v in enumerate(leaves)}, 'center neighborhood')
    for j,v in enumerate(leaves):
        require(adj[v] == {u:ids[i*m+j] for i,u in enumerate(centers)}, 'leaf neighborhood')
    require(sorted(map(len,adj.values())) == [1]*(6*m)+[3]*m+[m]*3, 'isolated paired diagonals')
    P = {j:Counter() for j in (2,3,4)}
    cycles = set()
    for u in adj:
        def visit(path,owners):
            if len(path)-1 in P and path[0] < path[-1]:
                P[len(path)-1][path[0],path[-1]] += 1
            if len(path) == 6:
                if u in adj[path[-1]]:
                    cycles.add(tuple(sorted((*owners,adj[path[-1]][u]))))
                return
            for v,i in adj[path[-1]].items():
                if all(v[j] not in {x[j] for x in path} for j in (0,1)):
                    visit(path+(v,),owners+(i,))
        visit((u,),())
    # Second enumeration: choose three leaves and omit one distinct center at each.
    independent=set()
    for L in combinations(range(m),3):
        for omit in permutations(range(3)):
            independent.add(tuple(sorted(ids[i*m+j] for j,o in zip(L,omit) for i in range(3) if i!=o)))
    require(cycles == independent and len(cycles) == m*(m-1)*(m-2), 'exact cycle census')
    require(max(P[2].values()) == m and max(P[3].values()) == 2*(m-1) and
            max(P[4].values()) == max(m*(m-1),6*(m-2)), 'path maxima')
    ranks = {str(j):max(Counter(T for e in cycles for T in combinations(e,j)).values()) for j in range(1,7)}
    require(ranks['1'] == 2*(m-1)*(m-2) and ranks['2'] == max(m-1,3)*(m-2) and
            ranks['3'] <= 6*m and ranks['4'] <= 6*m and ranks['5'] == ranks['6'] == 1, 'rank caps')
    pos = {i:k for k,i in enumerate(ids)}
    require(all(sum(pos[i]%m == pos[j]%m for i,j in combinations(e,2)) == 3 for e in cycles), 'pair cover')
    q = max(P[4].values()); total = len(cycles)
    return dict(m=m, owners=3*m, alphabets=sizes, core_vertices=len(adj), core_degree=m,
                full_degree=max(full.values()), full_J_degree=0, common_max=m,
                path3_max=2*(m-1), path4_max=q, cycles=total, ranks=ranks,
                pair_cover=3*m, factor_reuse=1,
                cycle_sha256=hashlib.sha256(json.dumps(sorted(cycles),separators=(',',':')).encode()).hexdigest())


def reuse_bound(factor_count, max_reuse, max_block_size):
    """Upper bound on cycles in owner-disjoint matching-clone blocks."""
    require(all(type(x) is int and x >= 0 for x in (factor_count,max_reuse,max_block_size)), 'reuse domain')
    return factor_count*max_reuse*max(0,max_block_size-1)*max(0,max_block_size-2)//3


def verify_common(case, active, known, result):
    """Independent pair-intersection census; matching dual certificate per triple."""
    adj=defaultdict(dict)
    for i in active:
        p,l=case['flags'][i];a,b=case['f'][p];x,y=case['g'][l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            adj[u][v]=i;adj[v][u]=i
    expected={}
    for u,v in combinations(sorted(adj),2):
        if any(u[j]==v[j] for j in (0,1)):continue
        common=set(adj[u])&set(adj[v])
        if len(common)<3:continue
        possible=Counter(w for x in common for w in adj[x] if w>v and all(w[j] not in (u[j],v[j]) for j in (0,1)))
        for w,count in possible.items():
            if count>=3:expected[u,v,w]=sorted(common&set(adj[w]))
    union=set();known={tuple(e) for e in known};seen=set()
    for z in result['rows']:
        C=tuple(map(tuple,z['centers']));L=list(map(tuple,z['common']));leaf=list(map(tuple,z['leaves']));m=len(leaf)
        require(C in expected and C not in seen and L==expected[C],'common triple census');seen.add(C)
        require(leaf==sorted(set(leaf)) and set(leaf)<=set(L) and all(len({v[j] for v in leaf})==m for j in (0,1)),'rainbow matching')
        X,Y=map(set,z['cover'])
        require(len(X)+len(Y)==m and all(x in X or y in Y for x,y in L),'matching dual cover')
        owners=[[adj[u][v] for v in leaf] for u in C];flat=[i for R in owners for i in R]
        require(z['owners']==owners and len(flat)==len(set(flat)) and all(len({case['flags'][i][j] for i in flat})==3*m for j in (0,1)),'factor matching')
        cycles=set()
        for j,k,l in combinations(range(m),3):
            for x,y,w in permutations((j,k,l)):
                cycles.add(tuple(sorted((owners[0][x],owners[1][x],owners[1][y],owners[2][y],owners[2][w],owners[0][w]))))
        require(len(cycles)==m*(m-1)*(m-2) and cycles<=known and z['cycles']==[list(e) for e in sorted(cycles)],'block D6 census');union.update(cycles)
    require(seen==set(expected) and result['raw_triples']==len(seen) and result['rainbow_triples']==sum(len(z['leaves'])>=3 for z in result['rows']) and result['cycle_union']==[list(e) for e in sorted(union)],'common triple totals')
    return True
