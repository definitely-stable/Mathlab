"""Portable completion census and factorial two-view work receipt."""
import hashlib
import json
from collections import Counter
from dataclasses import asdict
from itertools import combinations,combinations_with_replacement
from math import comb

from app_gio02c2e1_catalog import catalog
from app_gio02c2e2_completion import profile,completions,common_strata
from test_app_gio02c2e2_completion import cases,literal_strata,literal_completion


PARENT_CATALOG_SHA256="c64f3e1b67bbec4652b0867ce519a5d5a8454221f69bcc6dc86064f5eded86ed"


def digest(value):
    return hashlib.sha256(json.dumps(value,sort_keys=True,
                          separators=(",",":")).encode()).hexdigest()


def report():
    # Parent catalog receipt uses the same canonical representation.
    records=[]
    for k in range(2,7):
        for i,p in enumerate(catalog(k)):
            records.append(dict(id=f"K{k}-V{p.vertices}-T{i+1:02d}",**asdict(p),
                stabilizers=[p.automorphisms//len(block) for block in p.edge_orbits]))
    assert digest(records)==PARENT_CATALOG_SHA256
    census=[]
    for k in range(2,7):
        # If a prefix has >k used vertices, no single completion can work.
        for n in range(2,k+1):
            supports=tuple(combinations(range(n),2))
            hist=Counter()
            minima=Counter()
            profiles=Counter()
            for partial in combinations_with_replacement(supports,k-1):
                p=profile(partial)
                if len(p.vertices)!=n:
                    continue
                actual=completions(partial)
                assert actual==literal_completion(partial,range(n+1))
                hist[len(actual)]+=1
                minima[p.minimum_edges]+=1
                profiles[(len(p.components),len(p.leaves),p.minimum_edges,len(actual))]+=1
            total=sum(x*count for x,count in hist.items())
            expected=sum(p.labeled_count*len(p.edges) for p in catalog(k) if p.vertices==n)
            assert total==expected
            census.append(dict(k=k,vertices=n,prefixes=sum(hist.values()),
                histogram=sorted(hist.items()),minimum_histogram=sorted(minima.items()),
                profile_histogram=[[*key,count] for key,count in sorted(profiles.items())],
                completions=total,catalog_deletion_incidence=expected))
        assert max(x for row in census if row["k"]==k for x,count in row["histogram"])==(
            1 if k==2 else comb(k-1,2))
    evidence={}
    for name,cells in cases().items():
        rows=[]
        for k in range(2,7):
            expected=((0,)*(k-1)+(comb(10**9,k),) if name=="large_capacity"
                      else literal_strata(cells,k))
            variants={mode:asdict(common_strata(cells,k,mode))
                      for mode in ("none","view","joint")}
            assert all(x["strata"]==expected for x in variants.values())
            rows.append(dict(k=k,expected=expected,variants=variants))
        evidence[name]=dict(cells=[[g,h,n] for (g,h),n in sorted(cells.items())],rows=rows)
    return dict(schema="rank2-completion-v1",parent_catalog_sha256=PARENT_CATALOG_SHA256,
        scope="rank2 K2..6 bounded reference, counters not timing",
        census=census,census_sha256=digest(census),
        evidence=evidence,evidence_sha256=digest(evidence))


if __name__=="__main__":
    print(json.dumps(report(),sort_keys=True,indent=2))
