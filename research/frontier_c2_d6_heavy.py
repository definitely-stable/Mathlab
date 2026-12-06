"""C2-D6: literal one-edge owner blocks and exact adaptive container gates."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations
from math import comb

from hyp105_aa4_branch_a_integrated_referee import actual_edges, source_d6, canonical_cycle


def _integer(x,lo=0):
    return type(x) is int and x>=lo


def _ids(model,ids):
    ids=tuple(ids)
    if any(not _integer(i) or i>=len(model["flags"]) for i in ids) or len(set(ids))!=len(ids):
        raise ValueError("distinct original owner IDs required")
    return set(ids)


def freeze_heavy(model,threshold):
    if not _integer(threshold):
        raise ValueError("nonnegative integer heavy threshold required")
    adj,owner=actual_edges(model,range(len(model["flags"])))
    corners=frozenset(v for v,nb in adj.items() if len(nb)>threshold)
    edges={e:i for e,i in owner.items() if set(e)&corners}
    return dict(corners=corners,edges=edges,threshold=threshold)


def conflict_graph(model,ids):
    ids=_ids(model,ids)
    fibres=defaultdict(list)
    for i in ids:
        p,l=model["flags"][i]
        for y in model["g"][l]:
            fibres[0,p,y].append(i)
        for x in model["f"][p]:
            fibres[1,l,x].append(i)
    adj={i:set() for i in ids}
    for group in fibres.values():
        for i,j in combinations(group,2):
            adj[i].add(j)
            adj[j].add(i)
    return adj


def independent_owners(model,ids):
    adj=conflict_graph(model,ids)
    live=set(adj)
    chosen=[]
    cw=sum((Q(1,len(a)+1) for a in adj.values()),Q(0))
    while live:
        i=min(live,key=lambda i:(len(adj[i]&live),i))
        chosen.append(i)
        live-={i}|adj[i]
    if len(chosen)<cw:
        raise ArithmeticError("Caro-Wei lower bound failed")
    return tuple(chosen),cw,sum(map(len,adj.values()))//2


def coherent_cuts(model,ids):
    ids=sorted(_ids(model,ids))
    pairs=[(model["f"][model["flags"][i][0]],model["g"][model["flags"][i][1]]) for i in ids]
    bits={}
    def cross(axis,pair):
        a,b=((axis,x) for x in pair)
        return 2*int(bits[a]!=bits[b]) if a in bits and b in bits else 1
    def score():
        return sum(cross(0,p)*cross(1,l) for p,l in pairs)
    for key in sorted({(axis,x) for row in pairs for axis,pair in enumerate(row) for x in pair}):
        before=score()
        bits[key]=0
        s0=score()
        bits[key]=1
        s1=score()
        if s0+s1!=2*before:
            raise ArithmeticError("conditional expectation identity failed")
        bits[key]=int(s1>s0)
    kept=tuple(i for i,(p,l) in zip(ids,pairs) if cross(0,p)==2 and cross(1,l)==2)
    if 4*len(kept)<len(ids):
        raise ArithmeticError("coherent cut lower bound failed")
    return bits,kept


def heavy_block(model,frozen,available):
    A=_ids(model,available)
    Q0=frozen["corners"]
    # Reconstruct the frozen full graph rather than accepting arbitrary edge labels.
    if frozen!=freeze_heavy(model,frozen["threshold"]):
        raise ValueError("changed or invalid frozen heavy mask")
    eligible={i for i in frozen["edges"].values() if i in A}
    if not eligible:
        raise ValueError("no available heavy owner")
    independent,cw,j_edges=independent_owners(model,eligible)
    bits,kept=coherent_cuts(model,independent)
    representative={}
    for e,i in sorted(frozen["edges"].items()):
        if i not in kept or i in representative:
            continue
        u=min(set(e)&Q0)
        v=e[1] if u==e[0] else e[0]
        representative[i]=(u,v)
    groups=[[i for i,(u,v) in representative.items() if bits[0,u[0]]==bit]
            for bit in (0,1)]
    picked=max(groups,key=lambda g:(len(g),tuple(g)))
    U={representative[i][0] for i in picked}
    Y={representative[i][1] for i in picked}
    if not U or U&Y:
        raise ArithmeticError("invalid cut-side partition")
    load=Counter(representative[i][1] for i in picked)
    top=set(sorted(Y,key=lambda v:(-load[v],v))[:len(U)])
    edge_owner={tuple(sorted(representative[i])):i for i in picked if representative[i][1] in top}
    n=len(U|top)
    m=len(edge_owner)
    owners=tuple(sorted(edge_owner.values()))
    alphabet=model["aP"]*model["aL"]
    if (len(representative)!=len(kept) or 8*len(picked)<len(independent) or
            len(owners)!=len(set(owners)) or m*alphabet<len(picked)*len(U) or
            n>2*len(U) or Q(m,n)<Q(len(independent),16*alphabet)):
        raise ArithmeticError("heavy block ledger failed")
    return dict(vertices=tuple(sorted(U|top)),edge_owner=edge_owner,owners=owners,
                n=n,m=m,density=Q(m,n),eligible=tuple(sorted(eligible)),independent=independent,
                cw=cw,conflict_edges=j_edges,bits=bits,cut_kept=kept,
                U=tuple(sorted(U)),Y=tuple(sorted(top)))


def cycle_lift(model,block):
    """Bounded literal ordinary-cycle DFS; only reference-size graphs."""
    _,full=actual_edges(model,block["owners"])
    own=block["edge_owner"]
    if (set(own.values())!=set(block["owners"]) or len(set(own.values()))!=len(own)
            or any(full.get(e)!=i for e,i in own.items())):
        raise ValueError("not a literal one-edge owner graph")
    adj=defaultdict(set)
    for (u,v),i in own.items():
        adj[u].add(v)
        adj[v].add(u)
        if any(block["bits"][axis,u[axis]]==block["bits"][axis,v[axis]] for axis in (0,1)):
            raise ValueError("incoherent typed cut")
    if any(conflict_graph(model,block["owners"]).values()):
        raise ValueError("original owner conflicts")
    out={}
    for root in sorted(adj):
        def dfs(path):
            if len(path)==6:
                if root in adj[path[-1]] and path[1]<path[-1]:
                    edge_set=tuple(sorted(own[tuple(sorted((a,b)))]
                                          for a,b in zip(path,path[1:]+path[:1])))
                    cycle=canonical_cycle(path)
                    if edge_set in out or source_d6(model,edge_set)!=cycle:
                        raise ArithmeticError("ordinary C6 did not lift injectively")
                    out[edge_set]=cycle
                return
            for v in sorted(adj[path[-1]]):
                if v>root and v not in path:
                    dfs(path+(v,))
        dfs((root,))
    return out


def disjoint_blocks(model,frozen,q,initial_deleted=()):
    if not _integer(q):
        raise ValueError("integer deletion budget required")
    Z0=_ids(model,initial_deleted)
    if len(Z0)>q or len(set(frozen["edges"].values()))<=q:
        raise ValueError("insufficient frozen owner mass or initial deletion budget")
    I=set(range(len(model["flags"])))
    used=set(Z0)
    blocks=[]
    while len(used)<=q:
        block=heavy_block(model,frozen,I-used)
        new=set(block["owners"])
        if not new or used&new:
            raise ArithmeticError("non-disjoint block")
        blocks.append(block)
        used.update(new)
    return dict(blocks=tuple(blocks),initial=tuple(sorted(Z0)),
                harvested=tuple(sorted(used-Z0)),untouched=tuple(sorted(I-used)))


def _ceil(x):
    x=Q(x)
    return -(-x.numerator//x.denominator)


def _root_floor(x,k):
    x=Q(x)
    if x<0:
        raise ValueError("nonnegative radicand required")
    lo,hi=0,1
    while hi**k<=x:
        hi*=2
    while hi-lo>1:
        mid=(lo+hi)//2
        if mid**k<=x:
            lo=mid
        else:
            hi=mid
    return lo


def local_gate(n,m,C,delta,alpha0):
    """Formal exact sufficient input for two external theorems, not a builder."""
    if not _integer(n,2) or not _integer(m,1) or m>comb(n,2):
        raise ValueError("valid nonempty simple graph counts required")
    if any(type(x) not in (int,Q) or x<=0 for x in (C,delta,alpha0)):
        raise ValueError("positive exact supplied theorem constants required")
    C,delta,alpha0=map(Q,(C,delta,alpha0))
    root=_root_floor(n,3)
    ceiling=root+int(root**3<n)
    alpha_lower=Q(m,n*ceiling)
    D=Q(m,n)
    B=max(6,_ceil(C/delta))
    h_lower=_ceil(delta*D**6)
    if alpha_lower<alpha0:
        return dict(admissible=False,reason="density",alpha_lower=alpha_lower,B=B)
    if h_lower>comb(m,6):
        return dict(admissible=False,reason="inconsistent_constants",alpha_lower=alpha_lower,B=B)
    u=min(_root_floor(alpha_lower**3,2),_root_floor(Q(h_lower,m),5))
    tau=Q(1152*B,u) if u else None
    ok=tau is not None and 0<tau<1
    return dict(admissible=ok,reason="ok" if ok else "tau",alpha_lower=alpha_lower,
                B=B,h_lower=h_lower,u=u,tau=tau,
                fingerprint_size=(tau*m).__floor__() if ok else None,
                local_container_size=(Q(m)*(1-Q(1,2*B))).__floor__() if ok else None)


def product_ledger(vertices,blocks,B):
    """Exact shrink arithmetic; coverage relies on certified local families."""
    vertices=tuple(vertices)
    V=set(vertices)
    if len(V)!=len(vertices) or not _integer(B,6):
        raise ValueError("unique vertices and integer B>=6 required")
    used=set()
    budgets=[]
    for block in blocks:
        owners=tuple(block)
        S=set(owners)
        if not S or len(S)!=len(owners) or not S<=V or S&used:
            raise ValueError("nonempty disjoint owner blocks required")
        used.update(S)
        budgets.append((Q(len(S))*(1-Q(1,2*B))).__floor__())
    return dict(harvested=len(used),untouched=len(V-used),
                local_size_bounds=tuple(budgets),global_size_bound=len(V-used)+sum(budgets),
                omitted_lower=len(used)-sum(budgets))
