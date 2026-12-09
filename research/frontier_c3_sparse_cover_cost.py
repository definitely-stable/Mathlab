"""Sparse pencil intersection; same star policy with explicit selection cap."""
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

def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"sparse_cover_cost"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",
                    str(HERE/"frontier_c3_sparse_cover_cost.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def census(program,dim,split,supports,indices,pair_cap=600_000,
           work_cap=2_000_000_000,matched_cap=10_000_000,timeout=180,force_triple=False,selection_cap=100_000_000):
    S=tuple(tuple(s) for s in supports);I=tuple(indices);n=len(I)
    bound=high_bounds(dim,split,S)
    if (type(force_triple) is not bool or n!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in I)
            or any(type(b) is not int or not 0<=b<2**64 for b in (pair_cap,work_cap,matched_cap,selection_cap))):
        raise ValueError("bounded literal certified prefix required")
    data=f"{len(S)} {dim} {split}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    z=subprocess.run([str(program),str(pair_cap),str(work_cap),str(matched_cap),str(int(force_triple)),str(selection_cap)],
                     input=data,check=True,timeout=timeout,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:
        return dict(status="UNKNOWN",exact_mass=None,upper=None,guaranteed_allowed=None)
    head=lines[0].split() if lines else []
    if len(head)!=39 or head[0]!="COMPLETE":
        raise ArithmeticError("invalid typed marginal header")
    a,b,c,keys,fibre,hits,f2,f3,D,K,high,low,zero,visits,lookups,joined,M,baseline,low_visits,mixed,improved,parent_visits,hh,hh_visits,hh_parent,triple_visits,triple_chosen,T2,old_adaptive,star_visits,star_chosen,selection_probes,selection_adds,selection_nonzero,mask_ands,rank_queries,selected_nonempty,nonempty_keys=map(int,head[1:])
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
            and selection_probes==12*hh and mask_ands==24*hh
            and 0<=selection_nonzero<=min(48*hh,triple_visits)
            and rank_queries==selection_nonzero and selection_adds==4*selection_nonzero
            and selection_probes+selection_nonzero<=selection_cap
            and 0<=selected_nonempty<=min(30*star_chosen,selection_nonzero)
            and nonempty_keys==bound["triple_keys"]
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
                selection_probes=selection_probes,selection_adds=selection_adds,
                selection_nonzero=selection_nonzero,mask_ands=mask_ands,rank_queries=rank_queries,
                selected_nonempty=selected_nonempty,nonempty_keys=nonempty_keys,
                selection_work=selection_probes+selection_nonzero)

