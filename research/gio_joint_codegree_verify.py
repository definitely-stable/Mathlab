"""Independent exact checker for joint saturation/cover certificates."""
from collections import Counter
from itertools import combinations


def verify(n,edges,row):
    if type(n) is not int or n<0:
        raise ValueError("invalid n")
    edges=[tuple(e) for e in edges]
    if edges!=sorted(set(edges)) or any(len(e)!=6 or tuple(sorted(set(e)))!=e or
            any(type(i) is not int or not 0<=i<n for i in e) for e in edges):
        raise ValueError("invalid family")
    if not isinstance(row["caps"],dict) or not row["caps"] or any(
            k not in ("1","2","3","4") or type(v) is not int or v<1 for k,v in row["caps"].items()):
        raise ValueError("invalid caps")
    caps={int(k):v for k,v in row["caps"].items()}
    target=row["target"];ids=row["selected"];cover=row["cover"]
    if (type(target) is not int or target<0 or not isinstance(ids,list) or
            any(type(i) is not int or not 0<=i<len(edges) for i in ids)
            or ids!=sorted(set(ids)) or len(ids)>target or not isinstance(cover,list)
            or any(type(i) is not int or not 0<=i<n for i in cover)
            or cover!=sorted(set(cover))):
        raise ValueError("invalid selected or cover")
    chosen=[set(edges[i]) for i in ids]
    saturated={}
    for j,L in caps.items():
        load=Counter(t for e in chosen for t in combinations(sorted(e),j))
        maximum=max(load.values(),default=0)
        if maximum>L or row["max_codegrees"][str(j)]!=maximum:
            raise ValueError("codegree capacity")
        sat={t for t,v in load.items() if v==L}
        if row["saturated"][str(j)]!=[list(t) for t in sorted(sat)]:
            raise ValueError("false saturation")
        saturated[j]=sat
        if any(not set(t).intersection(cover) for t in sat):
            raise ValueError("uncovered saturated subset")
    status="TARGET_REACHED" if len(ids)==target else "MAXIMAL_SHORTFALL"
    if row["status"]!=status:
        raise ValueError("false status")
    if status=="MAXIMAL_SHORTFALL":
        selected=set(ids)
        for i,e in enumerate(edges):
            if i not in selected and not any(t in saturated[j] for j in caps for t in combinations(e,j)):
                raise ValueError("nonmaximal shortfall")
        if sum(not set(e).intersection(cover) for e in edges)>len(ids):
            raise ValueError("false deletion witness")
    return len(ids)
