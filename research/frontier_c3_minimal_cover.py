"""Minimum universal triple covers and bounded exact weighted optimization."""
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_quotient_energy import aggregate
from frontier_c3_marginal_codegrees import joint_bounds, girth8_edge_envelope, gq_bounds

HERE=Path(__file__).resolve().parent


from frontier_c3_marginal_high_cover import high_bounds, no_c4_second_envelope

TRIPLES=tuple(sum(1<<i for i in c) for c in combinations(range(8),3)
              if c[0]<4<=c[-1])
ALL=(1<<48)-1
STARS=tuple(sum(1<<j for j,t in enumerate(TRIPLES) if not t&(1<<i)) for i in range(8))
PAIRS=tuple((1<<i)|(1<<j) for i,t in enumerate(TRIPLES)
            for j in range(i+1,48) if not t&TRIPLES[j])
QUADS=tuple(sum(1<<j for j,t in enumerate(TRIPLES) if t&q==t)
            for p in combinations(range(4),2) for l in combinations(range(4,8),2)
            for q in (sum(1<<i for i in p+l),))
CLAUSES=PAIRS+QUADS


def ids(mask):
    while mask:
        b=mask&-mask;yield b.bit_length()-1;mask-=b


def valid_cover(mask):
    return type(mask) is int and 0<=mask<=ALL and all(mask&c for c in CLAUSES)


def cardinality_certificate():
    """Enumerate maximal intersecting families by exact Bron-Kerbosch."""
    adj=tuple(sum(1<<j for j,u in enumerate(TRIPLES) if i!=j and t&u)
              for i,t in enumerate(TRIPLES))
    hist=Counter();maxima=[];calls=0
    def visit(R,P,X):
        nonlocal calls
        calls+=1
        if not (P|X):
            size=R.bit_count();hist[size]+=1
            if size>=18:maxima.append(R)
            return
        pivot=max(ids(P|X),key=lambda j:(P&adj[j]).bit_count())
        for j in ids(P&~adj[pivot]):
            b=1<<j;visit(R|b,P&adj[j],X&adj[j]);P^=b;X|=b
    visit(0,ALL,0)
    expected={6:48,9:2400,10:2280,11:720,12:872,13:96,14:192,18:8}
    if (hist!=expected or set(maxima)!={ALL^s for s in STARS}
            or not all(valid_cover(s) and s.bit_count()==30 for s in STARS)):
        raise ArithmeticError("cardinality certificate")
    return dict(minimum=30,maximal_hist=dict(hist),calls=calls,maximal_count=sum(hist.values()))


def best_star(weights):
    w=tuple(weights)
    if len(w)!=48 or any(type(x) is not int or x<0 for x in w):
        raise ValueError("48 nonnegative integer weights required")
    total=sum(w)
    removed=[0]*8
    for t,x in zip(TRIPLES,w):
        for i in ids(t):removed[i]+=x
    i=max(range(8),key=removed.__getitem__)
    cost=total-removed[i]
    if 8*cost>5*total:raise ArithmeticError("star averaging")
    return dict(mask=STARS[i],cost=cost,omit=i,total=total)


def weighted_optimum(weights,node_cap=100_000):
    """Exact finite hitting-set branch and bound; UNKNOWN retains only upper."""
    w=tuple(weights);star=best_star(w)
    if type(node_cap) is not int or node_cap<0:raise ValueError("node budget")
    free=sum(1<<j for j,x in enumerate(w) if x==0)
    best=star["cost"];mask=star["mask"];nodes=0;seen=set();stopped=False
    def search(chosen,cost):
        nonlocal best,mask,nodes,stopped
        if stopped or cost>=best or chosen in seen:return
        if nodes>=node_cap:stopped=True;return
        nodes+=1;seen.add(chosen)
        pending=[c for c in CLAUSES if not c&chosen]
        if not pending:best,mask=cost,chosen;return
        # Disjoint constraint packing supplies a valid weighted lower bound.
        used=0;lb=0
        for c in sorted(pending,key=lambda c:(c.bit_count(),-min(w[j] for j in ids(c)))):
            if not c&used:used|=c;lb+=min(w[j] for j in ids(c))
        if cost+lb>=best:return
        c=min(pending,key=lambda c:(c.bit_count(),-min(w[j] for j in ids(c))))
        for j in sorted(ids(c),key=lambda j:(w[j],j)):
            search(chosen|(1<<j),cost+w[j])
    search(free,0)
    if not valid_cover(mask) or sum(w[j] for j in ids(mask))!=best:
        raise ArithmeticError("invalid weighted incumbent")
    return dict(status="UNKNOWN" if stopped else "OPTIMAL",upper=best,
                optimum=None if stopped else best,mask=mask,nodes=nodes)


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"minimal_cover"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",
                    str(HERE/"frontier_c3_minimal_cover.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def census(program,dim,split,supports,indices,pair_cap=600_000,
           work_cap=2_000_000_000,matched_cap=10_000_000,timeout=180,force_triple=False):
    S=tuple(tuple(s) for s in supports);I=tuple(indices);n=len(I)
    bound=high_bounds(dim,split,S)
    if (type(force_triple) is not bool or n!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in I)
            or any(type(b) is not int or not 0<=b<2**64 for b in (pair_cap,work_cap,matched_cap))):
        raise ValueError("bounded literal certified prefix required")
    data=f"{len(S)} {dim} {split}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    z=subprocess.run([str(program),str(pair_cap),str(work_cap),str(matched_cap),str(int(force_triple))],
                     input=data,check=True,timeout=timeout,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:
        return dict(status="UNKNOWN",exact_mass=None,upper=None,guaranteed_allowed=None)
    head=lines[0].split() if lines else []
    if len(head)!=34 or head[0]!="COMPLETE":
        raise ArithmeticError("invalid typed marginal header")
    a,b,c,keys,fibre,hits,f2,f3,D,K,high,low,zero,visits,lookups,joined,M,baseline,low_visits,mixed,improved,parent_visits,hh,hh_visits,hh_parent,triple_visits,triple_chosen,T2,old_adaptive,star_visits,star_chosen,selection_probes,selection_adds=map(int,head[1:])
    if not ((a,b,c)==(n,comb(n,2),comb(n,3)) and b<=pair_cap
            and 0<=keys<=b and 0<=fibre<=125 and 0<=hits<=matched_cap
            and 0<=f2<=keys and 0<=f3<=keys and len(lines)==1+f2+f3
            and (D,K,M)==(bound["D"],bound["K"],bound["M"])
            and min(high,low,zero,visits,lookups,joined)>=0
            and high+low+zero==keys and zero<=1 and low<=bound["low_joint_cap"]
            and 0<=parent_visits<=baseline<=6*K*high+D*low+n*zero<=bound["joint_visit_cap"]
            and (force_triple or visits<=parent_visits)
            and 0<=hh<=high and high-hh<=bound["single_high_cap"]
            and 0<=triple_chosen<=hh and (not force_triple or triple_chosen==hh)
            and 0<=hh_visits<=star_visits<=triple_visits<=bound["triple_cap"]<=bound["triple_coarse_cap"]
            and 8*star_visits<=5*triple_visits and star_chosen==triple_chosen
            and 0<=old_adaptive<=parent_visits and (force_triple or visits<=old_adaptive)
            and selection_probes==48*hh and selection_adds==192*hh
            and (not force_triple or hh_visits==star_visits)
            and T2==bound["T2"] and 0<=hh_parent<=parent_visits
            and visits+hh_parent==parent_visits+hh_visits
            and 0<=visits-hh_visits-low_visits-n*zero<=6*K*(high-hh)
            and visits<=bound["high_visit_cap"]
            and 0<=low_visits<=min(visits,D*low) and 0<=mixed<=low and 0<=improved<=high+low
            and lookups<=visits and joined<=125*lookups and visits+joined<=work_cap):
        raise ArithmeticError("invalid typed coverage/work ledger")
    rows=tuple(tuple(map(int,line.split())) for line in lines[1:])
    if (any(len(row)!=7 for row in rows) or sum(row[0]==2 for row in rows)!=f2
            or sum(row[0]==3 for row in rows)!=f3
            or sum(row[1] if row[0]==2 else row[2] for row in rows)!=hits
            or sum(row[2] for row in rows if row[0]==2)>b
            or sum(row[1] for row in rows if row[0]==3)>b
            or sum(row[1] for row in rows if row[0]==2)>n
            or sum(row[2] for row in rows if row[0]==3)>c):
        raise ArithmeticError("invalid matched fibre ledger")
    return dict(aggregate(n,rows),status="COMPLETE",universe_subsets=(a,b,c),
                matched_rows=hits,projection_keys=keys,max_fibre=fibre,rows=rows,
                D=D,K=K,high=high,low=low,zero=zero,visits=visits,lookups=lookups,
                join_rows=joined,charged_work=visits+joined,visit_cap=bound["joint_visit_cap"],
                M=M,baseline_visits=baseline,low_visits=low_visits,mixed_covers=mixed,
                improved_targets=improved,joint_bounds=bound,parent_visits=parent_visits,
                double_high=hh,double_high_visits=hh_visits,double_high_parent=hh_parent,
                triple_visits=triple_visits,triple_chosen=triple_chosen,T2=T2,
                old_adaptive=old_adaptive,star_visits=star_visits,star_chosen=star_chosen,
                selection_probes=selection_probes,selection_adds=selection_adds)

