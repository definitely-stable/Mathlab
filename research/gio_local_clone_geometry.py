"""Finite local clone embeddings inside genuine GQ; no global obstruction claim."""
from collections import defaultdict
from functools import lru_cache
from itertools import combinations
from pathlib import Path
import argparse, json, random

PARENT = 'e30888d2f85a67d8c6daca6d6a090b1e2f825b4b'


def alphabet(v):
    a = 2
    while a * (a - 1) // 2 < v:
        a += 1
    return a


def injective_completion(n, a, fixed, forbidden):
    """Bipartite augmenting paths; None means no completion for THIS fixed set."""
    pool = sorted(set(combinations(range(a), 2)) - set(fixed.values()))
    allowed = {i: [p for p in pool if not set(p) & forbidden.get(i, set())]
               for i in range(n) if i not in fixed}
    match = {}
    def augment(i, seen):
        for p in allowed[i]:
            if p in seen:
                continue
            seen.add(p)
            if p not in match or augment(match[p], seen):
                match[p] = i
                return True
        return False
    for i in sorted(allowed, key=lambda i: (len(allowed[i]), i)):
        if not augment(i, set()):
            return None
    out = dict(fixed)
    out.update({i: p for p, i in match.items()})
    return [list(out[i]) for i in range(n)]


def build(case, m, attempts=150):
    F = [tuple(z) for z in case['flags']]
    np, nl = len(case['f']), len(case['g'])
    ap, al = alphabet(np), alphabet(nl)
    if m < 3 or m + 3 > min(ap, al):
        return None
    on, through = defaultdict(set), defaultdict(set)
    for p, l in F:
        on[p].add(l)
        through[l].add(p)
    for seed in range(attempts):
        E = list(range(len(F)))
        random.Random(seed).shuffle(E)
        chosen, P, L = [], set(), set()
        for i in E:
            p, l = F[i]
            if p in P or l in L:
                continue
            chosen.append(i)
            P.update(through[l])
            L.update(on[p])
            if len(chosen) == 3*m:
                break
        if len(chosen) != 3*m:
            continue
        fp, gl = {}, {}
        bp, bl = defaultdict(set), defaultdict(set)
        for k, i in enumerate(chosen):
            p, l = F[i]
            lab = (k//m, 3+k%m)
            fp[p] = gl[l] = lab
            for q in through[l]-{p}:
                bp[q].update(lab)
            for h in on[p]-{l}:
                bl[h].update(lab)
        f = injective_completion(np, ap, fp, bp)
        g = injective_completion(nl, al, gl, bl)
        if f is None or g is None:
            continue
        return dict(kind=case['kind'], s=case['s'], t=case['t'], flags=case['flags'],
                    f=f, g=g, owners=chosen, m=m, seed=seed)
    return None


def common_triples(case, active, known):
    """Literal rainbow K3,m contexts, exact bipartite neighbor matching + cover."""
    adj=defaultdict(dict)
    for i in active:
        p,l=case['flags'][i]; a,b=case['f'][p]; x,y=case['g'][l]
        for u,v in (((a,x),(b,y)),((a,y),(b,x))):
            adj[u][v]=i;adj[v][u]=i
    posting=defaultdict(list)
    for w,nb in adj.items():
        for C in combinations(sorted(nb),3):
            if all(len({u[j] for u in C})==3 for j in (0,1)):
                posting[C].append(w)
    rows=[];union=set(); known={tuple(e) for e in known}
    for C,L in sorted(posting.items()):
        if len(L)<3:continue
        G=defaultdict(list)
        for x,y in sorted(L):G[x].append(y)
        M={}
        def augment(x,seen):
            for y in G[x]:
                if y in seen:continue
                seen.add(y)
                if y not in M or augment(M[y],seen):M[y]=x;return True
            return False
        for x in sorted(G):augment(x,set())
        X=set(G)-set(M.values());Y=set();todo=sorted(X)
        for x in todo:
            for y in G[x]:
                if M.get(y)==x or y in Y:continue
                Y.add(y)
                if y in M and M[y] not in X:X.add(M[y]);todo.append(M[y])
        leaf=sorted((x,y) for y,x in M.items());m=len(leaf)
        owners=[[adj[u][v] for v in leaf] for u in C]
        flat=[i for R in owners for i in R]
        assert len(flat)==len(set(flat)) and all(len({case['flags'][i][j] for i in flat})==3*m for j in (0,1))
        cycles=[]
        from itertools import permutations
        for J in combinations(range(m),3):
            for omit in permutations(range(3)):
                cycles.append(tuple(sorted(owners[i][j] for j,o in zip(J,omit) for i in range(3) if i!=o)))
        assert len(cycles)==len(set(cycles)) and set(cycles)<=known
        union.update(cycles)
        rows.append(dict(centers=[list(x) for x in C], common=[list(x) for x in sorted(L)],
                         leaves=[list(x) for x in leaf],cover=[sorted(set(G)-X),sorted(Y)],
                         owners=owners,cycles=[list(x) for x in sorted(cycles)]))
    return dict(raw_triples=len(rows),rainbow_triples=sum(len(z['leaves'])>=3 for z in rows),
                cycle_union=[list(e) for e in sorted(union)],rows=rows)


@lru_cache(maxsize=1)
def certificate(parent_path=None):
    from gio_local_clone_geometry_verify import verify, verify_geometry, verify_common
    if parent_path is None:
        from gio_dense_neighborhood import certificate as parent
        cases = parent()['cases']
    else:
        cases = json.loads(Path(parent_path).read_text())['cases']
    records, failures, seen, censuses = [], [], set(), []
    for case in cases:
        profiles=case.get('sparse_profiles')
        if profiles is None:
            profiles=[dict(h=r['h'],active=r['active'],remaining_D6=r['remaining_D6']) for r in case['receipts'] if r['tail'] is not None]
        scopes=[dict(h=None,active=case['core'],remaining_D6=[e for k,e in case['edges'] if k=='D6'])]+profiles
        for z in scopes:
            result=common_triples(case,z['active'],z['remaining_D6']);verify_common(case,z['active'],z['remaining_D6'],result)
            censuses.append(dict(kind=case['kind'],scheme=case['scheme'],mask=case['mask'],h=z['h'],**result))
        if case['kind'] in seen:
            continue
        seen.add(case['kind'])
        verify_geometry(case)
        a = min(alphabet(len(case['f'])), alphabet(len(case['g'])))
        for m in range(3, min(6, a-3)+1):
            row = build(case, m)
            if row is None:
                failures.append(dict(kind=case['kind'], m=m, attempts=150, status='NOT_FOUND'))
            else:
                row['metrics'] = verify(row)
                records.append(row)
    return dict(schema='mathlab.gio002.local-clone.v1', parent=PARENT,
                records=records, search_shortfalls=failures, common_censuses=censuses,
                local_obstruction=True, global_gio_counterexample=False,
                full_heavy_survival_claimed=False, finite_checks_not_asymptotic=True)


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--parent', default=None, help='JSON parent certificate; omit inside Mathlab')
    ap.add_argument('--out', default='gio-local-clone.json')
    args = ap.parse_args()
    c = certificate(args.parent)
    Path(args.out).write_text(json.dumps(c, sort_keys=True, separators=(',', ':'))+'\n')
    for row in c['records']:
        print(row['kind'], row['m'], row['metrics'])
    print('NOT_FOUND (bounded search only):', c['search_shortfalls'])
