"""Portable canonical catalog receipt with independently checked census."""
import hashlib
import json
from dataclasses import asdict
from collections import Counter
from itertools import combinations
from math import comb

from app_gio02c2e1_catalog import catalog,weighted_counts,rooted_delta
from test_app_gio02c2e1_catalog import independent,code,literal


def digest(obj):
    return hashlib.sha256(json.dumps(obj,sort_keys=True,
                          separators=(",",":")).encode()).hexdigest()


def report():
    records=[]
    census=[]
    for k in range(2,7):
        patterns=catalog(k)
        for n in range(2,k+1):
            subset=[p for p in patterns if p.vertices==n]
            counts=independent(k,n)
            assert counts=={code(p.edges,n):p.labeled_count for p in subset}
            census.append(dict(k=k,vertices=n,types=len(subset),
                labeled=sum(counts.values()),edge_orbits=sum(len(p.edge_orbits) for p in subset)))
        for i,p in enumerate(patterns):
            records.append(dict(id=f"K{k}-V{p.vertices}-T{i+1:02d}",**asdict(p),
                stabilizers=[p.automorphisms//len(block) for block in p.edge_orbits]))
    cases={
        "doubled_triangle":{(0,1):2,(0,2):2,(1,2):2},
        "chorded_cycle":{e:1 for e in combinations(range(4),2)},
        "two_triangles_bridge":{(0,1):1,(0,2):1,(1,2):1,(2,3):1,(3,4):1,(3,5):1,(4,5):1},
        "mixed_multiplicities":{(0,1):3,(1,2):2,(2,3):1,(0,3):1,(1,3):1},
        "new_vertex":{(0,1):2,(0,2):2,(1,2):1},
        "large_capacity":{(0,1):10**9},
    }
    evidence={}
    for name,counts in cases.items():
        edits=[((0,1),counts[(0,1)]+1),((0,1),0),((0,6),2)]
        if name=="large_capacity":
            edits=edits[:2]
        rows=[]
        for k in range(2,7):
            a=weighted_counts(counts,k)
            if name!="large_capacity":
                assert a==literal(counts,k)
            else:
                assert sum(a)==comb(10**9,k)
            for e,n in edits:
                target={**counts,e:n}
                b=weighted_counts(target,k)
                if name!="large_capacity":
                    assert b==literal(target,k)
                d=rooted_delta(counts,k,e,n)
                assert d==tuple(y-x for x,y in zip(a,b))
                rows.append(dict(k=k,edge=e,new_count=n,before=a,after=b,delta=d))
        evidence[name]=dict(counts=[(*e,n) for e,n in sorted(counts.items())],rows=rows)
    return dict(schema="rank2-catalog-v1",scope="bounded static and rooted reference; no dynamic performance claim",
        catalog=records,census=census,catalog_sha256=digest(records),evidence=evidence)


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
