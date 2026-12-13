"""D6 fourth-path moments, deterministic proportional thinning and HEAVY lift."""
from collections import Counter, defaultdict
from functools import lru_cache
from fractions import Fraction as Q
from itertools import combinations
from math import comb
from pathlib import Path
import argparse
import json

PARENT="5b808e5eff7f87b648291bbe6af8196920ed4b3e"
RANKS=(1,2,3,4)
THRESHOLDS=(1,2,4,8)


def edge(u,v):
    return tuple(sorted((u,v)))


def canonical_cycle(cycle):
    c=tuple(cycle)
    assert len(c)==len(set(c))==6
    i=c.index(min(c));c=c[i:]+c[:i]
    return min(c,c[:1]+c[:0:-1])


def physical(case):
    adj=defaultdict(set);owners={}
    for i in case["core"]:
        p,l=case["flags"][i];a,b=case["f"][p];c,d=case["g"][l]
        for u,v in (((a,c),(b,d)),((a,d),(b,c))):
            assert edge(u,v) not in owners
            owners[edge(u,v)]=i;adj[u].add(v);adj[v].add(u)
    return adj,owners


def cycles_from_parent(case,adj,owners):
    out={}
    for row in case["rows"]:
        if row["kind"]!="D6":
            continue
        path=tuple(map(tuple,row["path"]));u,v=path[0],path[-1]
        for pair in row["completions"]:
            matches=[z for z in adj[u]&adj[v]
                     if {owners[edge(u,z)],owners[edge(z,v)]}==set(pair)]
            assert len(matches)==1
            key=tuple(sorted(row["four"]+pair))
            cycle=canonical_cycle(path+(matches[0],))
            if key in out:
                assert out[key]==cycle
            out[key]=cycle
    assert set(out)=={tuple(e) for k,e in case["edges"] if k=="D6"}
    return out


def moments(case,adj,owners,cycles):
    two={u:Counter(w for v in nb for w in adj[v]) for u,nb in adj.items()}
    common={edge(u,v):c for u,nb in two.items() for v,c in nb.items()
            if u<v and u[0]!=v[0] and u[1]!=v[1]}
    contexts=Counter();inc=Counter();by_four={}
    bad={h:set() for h in THRESHOLDS}
    for ids,cycle in cycles.items():
        for i in range(6):
            path=tuple(cycle[(i+j)%6] for j in range(5))
            ep=edge(path[0],path[-1])
            T=tuple(sorted(owners[edge(u,v)] for u,v in zip(path,path[1:])))
            if T in by_four:
                assert by_four[T]==ep
            by_four[T]=ep
            inc[ep]+=1
            for h in THRESHOLDS:
                if common[ep]>h:
                    bad[h].add(ids)
    contexts.update(by_four.values())
    assert sum(inc.values())==6*len(cycles)
    assert len(by_four)==sum(row["kind"]=="D6" for row in case["rows"])
    rows=[]
    for (u,v),c in sorted(common.items()):
        w4=sum(a*two[v].get(z,0) for z,a in two[u].items())
        k=contexts[u,v];mass=inc[u,v]
        assert k<=w4 and mass<=c*k
        rows.append(dict(endpoints=[list(u),list(v)],gamma=c,walk4=w4,contexts=k,incidences=mass))
    E2=sum(x["gamma"]**2 for x in rows)
    E3=sum(x["gamma"]**3 for x in rows)
    E4=sum(x["walk4"]**2 for x in rows)
    assert E2==case["energy"]
    tails=[]
    for h in THRESHOLDS:
        high=[x for x in rows if x["gamma"]>h]
        mass=sum(x["incidences"] for x in high)
        raw=sum(x["gamma"]*x["walk4"] for x in high)
        a=sum(x["gamma"]**2 for x in high);b=sum(x["walk4"]**2 for x in high)
        assert len(bad[h])<=mass<=raw and raw*raw<=a*b
        assert (h+1)*raw*raw<=E3*E4
        prior=next(x for x in case["tails"] if x["h"]==h)
        assert len(bad[h])==prior["D6_removed"] and mass==prior["D6_incidences"]
        tails.append(dict(h=h,removed=len(bad[h]),incidences=mass,raw_upper=raw,
                          tail_gamma2=a,tail_walk4_squared=b,
                          global_squared_numerator=E3*E4,global_squared_denominator=h+1))
    return dict(E2=E2,E3=E3,E4=E4,rows=rows,tails=tails)


def rank_max(edges):
    return {j:max(Counter(t for e in edges for t in combinations(e,j)).values(),default=0)
            for j in RANKS}


def proportional_caps(M,T,delta):
    """Integer cap guarantee for any given explicit family of M sixsets."""
    if (type(M) is not int or type(T) is not int or not 1<=T<=M//2
            or not isinstance(delta,dict) or not delta
            or any(type(j) is not int or j not in RANKS or type(d) is not int or not 1<=d<=M
                   for j,d in delta.items())):
        raise ValueError("invalid proportional thinning domain")
    q=len(delta)
    return {j:max(1,(2*q*comb(6,j)*T*d+M-1)//M) for j,d in delta.items()}


def thin(n,edges,T):
    from gio_joint_codegrees import joint_extract
    from gio_joint_codegree_verify import verify
    E=tuple(tuple(e) for e in edges)
    M=len(E);delta=rank_max(E)
    if M<2:
        assert T==M
        return dict(target=T,selected=list(range(M)),caps={str(j):max(1,d) for j,d in delta.items()},
                    delta={str(j):d for j,d in delta.items()},trivial=True)
    caps=proportional_caps(M,T,delta)
    row=joint_extract(n,E,caps,T)
    assert verify(n,E,row)==T and row["status"]=="TARGET_REACHED"
    return dict(target=T,selected=row["selected"],caps=row["caps"],
                delta={str(j):d for j,d in delta.items()},trivial=False)


def conflict(case,i,j):
    p,l=case["flags"][i];q,k=case["flags"][j]
    return (p==q and bool(set(case["g"][l])&set(case["g"][k]))) or (
            l==k and bool(set(case["f"][p])&set(case["f"][q])))


def coherent_seed(case,owners,cycles):
    """Finite witness, not a numerical test of asymptotic HEAVY mass."""
    if not cycles:
        return None
    ids=min(cycles);cycle=cycles[ids];seed={}
    bits=[{},{}]
    for i,u in enumerate(cycle):
        for j in (0,1):
            bits[j][u[j]]=i%2
        e=edge(u,cycle[(i+1)%6]);seed[owners[e]]=e
    for j,key in enumerate(("f","g")):
        for pair in case[key]:
            for x in pair:
                bits[j].setdefault(x,x%2)
    chosen=[];by_owner=defaultdict(list)
    for e,i in owners.items():
        by_owner[i].append(e)
    picked=[]
    for i in list(sorted(seed))+sorted(set(case["core"])-set(seed)):
        p,l=case["flags"][i]
        if any(bits[j][pair[0]]==bits[j][pair[1]]
               for j,pair in enumerate((case["f"][p],case["g"][l]))):
            continue
        if any(conflict(case,i,k) for k in chosen):
            continue
        chosen.append(i)
        u,v=seed[i] if i in seed else min(by_owner[i])
        if bits[0][u[0]]!=0:
            u,v=v,u
        picked.append((u,v,i))
    assert set(seed)<=set(chosen)
    U=sorted({u for u,v,i in picked});Y={v for u,v,i in picked}
    first={u for u in cycle if bits[0][u[0]]==1}
    Y=sorted(first)+sorted(Y-first)
    return picked,U,Y,bits


def partition_right(U,Y):
    U=tuple(U);Y=tuple(Y)
    if not U or len(set(U))!=len(U) or len(set(Y))!=len(Y) or set(U)&set(Y):
        raise ValueError("disjoint nonempty left and distinct right required")
    return [Y[i:i+len(U)] for i in range(0,len(Y),len(U))]


def ordinary_cycles(picked):
    adj=defaultdict(set);own={}
    for u,v,i in picked:
        adj[u].add(v);adj[v].add(u);own[edge(u,v)]=i
    out={}
    for start in sorted(adj):
        def visit(path):
            if len(path)==6:
                if start in adj[path[-1]] and path[1]<path[-1]:
                    e=tuple(sorted(own[edge(u,v)] for u,v in zip(path,path[1:]+path[:1])))
                    assert len(set(e))==6 and e not in out
                    out[e]=canonical_cycle(path)
                return
            for v in sorted(adj[path[-1]]):
                if v>start and v not in path:
                    visit(path+(v,))
        visit((start,))
    return out


def partition_receipt(case,owners,cycles):
    graph=coherent_seed(case,owners,cycles)
    if graph is None:
        return None
    picked,U,Y,bits=graph
    blocks=[];all_edges=[];selected=[];n=case["n"]
    for right in partition_right(U,Y):
        R=set(right);part=[(u,v,i) for u,v,i in picked if v in R]
        found=ordinary_cycles(part)
        assert all(cycles[e]==c for e,c in found.items())
        E=sorted(found);M=len(E)
        t=M//2 if M>=2 else M
        rec=thin(n,E,t)
        blocks.append(dict(right=[list(y) for y in right],m=len(part),v=len(U)+len(right),
                           cycles=[list(e) for e in E],thinning=rec))
        all_edges.extend(E);selected.extend(E[j] for j in rec["selected"])
    assert len(set(all_edges))==len(all_edges) and len(set(selected))==len(selected)
    assert all_edges and sum(x["m"] for x in blocks)==len(picked)
    assert sum(x["v"] for x in blocks)<=len(U)+2*len(Y)
    delta=rank_max(selected)
    assert all(delta[j]<=max(x["thinning"]["caps"][str(j)] for x in blocks) for j in RANKS)
    return dict(edges=[[list(u),list(v),i] for u,v,i in picked],left=[list(u) for u in U],
                right=[list(y) for y in Y],bits=[{str(k):v for k,v in x.items()} for x in bits],
                blocks=blocks,selected_total=len(selected),cycles_total=len(all_edges),
                selected_delta={str(j):d for j,d in delta.items()})


@lru_cache(maxsize=1)
def certificate():
    from gio_double_path import certificate as parent
    from gio_d6_balance_verify import verify
    cases=[]
    for p in parent()["cases"]:
        adj,own=physical(p)
        cycles=cycles_from_parent(p,adj,own)
        mass=moments(p,adj,own,cycles)
        part=partition_receipt(p,own,cycles)
        E=sorted(cycles);M=len(E)
        rec=thin(p["n"],E,M//2 if M>=2 else M)
        c={k:p[k] for k in ("kind","scheme","mask","n","available","core","flags","f","g","edges","graph_sha256")}
        c.update(d6_cycles=[[list(e),[list(u) for u in cycles[e]]] for e in E],
                 moments=mass,partition=part,full_family_thinning=rec)
        verify(c)
        cases.append(c)
    return dict(schema="mathlab.gio002.d6-balanced-transfer.v1",parent=PARENT,cases=cases,
                claim="D6_MOMENT_AND_SUPERHEAVY_BALANCED_TRANSFER_PROOF_CANDIDATE",
                finite_checks_not_all_order_proof=True,external_cycle_theorem_used=True,
                general_ASET_exponent=False,container_theorem=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser()
    ap.add_argument("--out",default="gio-d6-balanced-transfer.json")
    args=ap.parse_args()
    c=certificate()
    Path(args.out).write_text(json.dumps(c,indent=2,sort_keys=True)+"\n",encoding="utf-8")
    for x in c["cases"]:
        m=x["moments"];p=x["partition"]
        print("D6_BALANCE",x["kind"],x["scheme"],x["mask"],"D6",len(x["d6_cycles"]),
              "moments",(m["E2"],m["E3"],m["E4"]),
              "tails",[(z["h"],z["removed"],z["incidences"],z["raw_upper"]) for z in m["tails"]],
              "partition",None if p is None else (len(p["edges"]),len(p["blocks"]),p["cycles_total"],p["selected_total"]))
