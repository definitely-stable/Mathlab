"""Exact minimum transversal and bounded literal block satisfiability."""
from itertools import combinations
from math import comb,prod
from pathlib import Path
import shutil
import subprocess

from frontier_c3_guarded_recoloring import P,verify_old,anchor_pattern,geo,digest
from frontier_c3_conflict_directed_block import witness,live
from frontier_c3_anchored_motif_census import census
from frontier_c3_exceptional_mass import signs
from frontier_c3_forbidden_spectrum import spectrum
from frontier_c3_marginal_geometry import geometry_bounds

HERE=Path(__file__).resolve().parent


def transversals(edges,max_size=4,subset_cap=200_000):
    """Complete minimum hitting sets through max_size; explicit refusal."""
    H=tuple(sorted(set(tuple(sorted(set(e))) for e in edges)))
    if type(max_size) is not int or not 0<=max_size<=4 or type(subset_cap) is not int or subset_cap<0:
        raise ValueError("transversal bound")
    U=tuple(sorted(set().union(*(set(e) for e in H)))) if H else ()
    if any(not e for e in H):
        return dict(status="NO_FEASIBLE",minimum=None,blocks=(),checked=0,rounds=())
    count=0;rounds=[]
    for k in range(min(max_size,len(U))+1):
        hits=[]
        for a in combinations(U,k):
            if count>=subset_cap:return dict(status="UNKNOWN",minimum=None,blocks=None,checked=count,rounds=None)
            count+=1
            if all(set(a).intersection(e) for e in H):hits.append(a)
        rounds.append((k,comb(len(U),k),len(hits)))
        if hits:return dict(status="COMPLETE",minimum=k,blocks=tuple(hits),checked=count,rounds=tuple(rounds))
    return dict(status="NO_FEASIBLE",minimum=None,blocks=(),checked=count,rounds=tuple(rounds))


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:raise RuntimeError("g++ required")
    name="frontier_c3_exact_transversal_block"
    out=Path(directory)/name
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),
                    "-o",str(out)],check=True,timeout=60,capture_output=True,text=True)
    return out


def compile_blocks(program,dim,split,S,I,blocks,subset_cap=20_000_000,event_cap=5_000_000,
                   work_cap=400_000_000,search_cap=100_000_000,timeout=180):
    """Exact finite constraints over a list of specified nonbaseline domains.

    Stops on first satisfiable block. COMPLETE with no solution certifies
    all supplied blocks exhausted. UNKNOWN yields no partial proof.
    """
    S=tuple(map(tuple,S));I=tuple(I);n=len(I)
    geometry_bounds(dim,split,S)
    blocks=tuple(tuple((i,tuple(D)) for i,D in B) for B in blocks)
    if (len(S)!=n+1 or not 0<=n<=48 or dim>15 or not 1<=len(blocks)<=200
            or any(type(v) is not int or not 0<=v<51 for v in I)
            or any(len(B)>4 or tuple(i for i,D in B)!=tuple(sorted(set(i for i,D in B)))
                   or any(type(i) is not int or not 0<=i<n or not D or D!=tuple(sorted(set(D)))
                          or any(type(v) is not int or not 0<=v<51 or v==I[i] for v in D) for i,D in B)
                   for B in blocks)
            or any(type(v) is not int or not 0<=v<=cap for v,cap in
                   zip((subset_cap,event_cap,work_cap,search_cap),(20_000_000,5_000_000,400_000_000,100_000_000)))):
        raise ValueError("bounded exact block compiler")
    data=[f"{len(S)} {dim} {split} {len(blocks)}",*(" ".join(map(str,s)) for s in S)," ".join(map(str,I))]
    for B in blocks:data.extend([str(len(B)),*(" ".join(map(str,(i,len(D),*D))) for i,D in B)])
    try:z=subprocess.run([str(program),str(subset_cap),str(event_cap),str(work_cap),str(search_cap)],
                        input="\n".join(data)+"\n",check=True,timeout=timeout,capture_output=True,text=True)
    except subprocess.TimeoutExpired:return dict(status="UNKNOWN",assignment=None,rows=None)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",assignment=None,rows=None)
    h=lines[0].split() if lines else []
    if len(h)!=9 or h[0]!="COMPLETE":raise ArithmeticError("compiler header")
    subsets,m4,m6,old,anchor,work,search,size=map(int,h[1:])
    if not (0<=subsets<=subset_cap and 0<=old+anchor<=event_cap and old+anchor==3*m4+10*m6
            and min(m4,m6,old,anchor)>=0 and m4<=comb(n+1,4) and m6<=comb(n+1,6)
            and 0<=work<=work_cap and 0<=search<=search_cap and 1<=size<=len(blocks) and len(lines)==size+1):
        raise ArithmeticError("compiler ledger")
    rows=[];assignment=None;block=None
    for i,line in enumerate(lines[1:]):
        idx,found,scanned,targets,joins,matched,nodes,*a=map(int,line.split())
        B=blocks[i];k=len(B);f=tuple(a[:16]);values=tuple(a[16:])
        if (idx!=i or found not in (0,1) or len(f)!=16 or min(scanned,targets,joins,matched,nodes,*f)<0
                or scanned>old+anchor or any(x>prod(len(D) for j,(_,D) in enumerate(B) if m&(1<<j))
                   for m,x in enumerate(f) if m<1<<k) or any(f[1<<k:])
                or (not f[0] and scanned!=old+anchor)
                or len(values)!=(k if found else 0) or (found and (i!=size-1 or f[0]))):
            raise ArithmeticError("block ledger")
        if found:
            A=list(I)
            for (j,D),v in zip(B,values):
                if v not in D:raise ArithmeticError("solution domain")
                A[j]=v
            assignment=tuple(A);block=tuple(j for j,D in B)
        rows.append(dict(block=tuple(j for j,D in B),found=bool(found),scanned=scanned,
                         targets=targets,joins=joins,matched=matched,nodes=nodes,forbidden=f,values=values))
    if (assignment is None and size!=len(blocks)) or sum(x["nodes"] for x in rows)!=search:
        raise ArithmeticError("incomplete search ledger")
    return dict(status="COMPLETE",assignment=assignment,block=block,rows=tuple(rows),
                subsets=subsets,motifs=(m4,m6),old_events=old,anchor_events=anchor,
                work=work,search=search)


def solve(program,verify_program,census_program,spectrum_program,work,dim,split,S,I,
          transversal_cap=200_000,block_cap=200,**caps):
    """Minimum-Hamming all-palette repair if a minimum transversal works.

    No solution in all minimum blocks proves strictly greater lower bound;
    not global UNSAT. Incomplete block or census refuses certification.
    """
    S=tuple(map(tuple,S));I=tuple(I);n=len(I)
    geometry_bounds(dim,split,S)
    if not 1<=n<=48 or dim>15 or type(block_cap) is not int or not 1<=block_cap<=200:
        raise ValueError("small complete experiment")
    initial=verify_old(verify_program,work,dim,S[:-1],I)
    q=census(census_program,dim,split,S,weighted=False)
    if q["status"]!="COMPLETE":return dict(status="UNKNOWN",reason="CENSUS",assignment=None)
    W=[]
    for ids in q["motifs"]:
        for s in signs(len(ids)):
            p=anchor_pattern(S,(ids,s,0),I,n)
            if p is not None:
                w=witness((ids[j] for j in s),(i for j,i in enumerate(ids) if j not in s),p)
                if not live(S,I,w):raise ArithmeticError("baseline witness")
                W.append(w)
    W=tuple(sorted(W));E=tuple(tuple(i for i in a+b if i<n) for a,b,p in W)
    initial_row=tuple(sum(w[2]==p for w in W) for p in range(51))
    z=spectrum(spectrum_program,dim,S,I)
    if z["status"]!="COMPLETE" or tuple(sum(v) for v in z["counts"])!=initial_row:
        raise ArithmeticError("independent initial spectrum")
    T=transversals(E,subset_cap=transversal_cap)
    receipt=dict(initial=initial,initial_assignment=I,source_sha256=digest(geo(S,dim)),supports=S,
                 initial_row=initial_row,witnesses=W,transversal=T,assignment=None,minimum_changes=None)
    if T["status"]!="COMPLETE":return dict(receipt,status=T["status"],reason="TRANSVERSAL")
    if len(T["blocks"])>block_cap:return dict(receipt,status="UNKNOWN",reason="BLOCK_CAP")
    B=tuple(tuple((i,tuple(v for v in range(51) if v!=I[i])) for i in R) for R in T["blocks"])
    h=compile_blocks(program,dim,split,S,I,B,**caps)
    if h["status"]!="COMPLETE":return dict(receipt,status="UNKNOWN",reason="COMPILER")
    if h["anchor_events"]!=sum(3 if len(ids)==4 else 10 for ids in q["motifs"]):
        raise ArithmeticError("independent anchor structural count")
    if h["assignment"] is None:
        return dict(receipt,status="NO_MINIMUM_BLOCK",reason="ALL_MINIMUM_BLOCKS_EXHAUSTED",
                    compiler=h,lower_bound=T["minimum"]+1)
    A=h["assignment"]
    if sum(a!=b for a,b in zip(A,I))!=T["minimum"]:raise ArithmeticError("minimum distance")
    final=verify_old(verify_program,work,dim,S[:-1],A)
    z=spectrum(spectrum_program,dim,S,A)
    if z["status"]!="COMPLETE" or z["allowed"]!=tuple(range(51)):raise ArithmeticError("independent final spectrum")
    return dict(receipt,status="COMPLETE",reason="NONE",qualification="EXACT_MINIMUM_TRANSVERSAL_REPAIR",
                assignment=A,minimum_changes=T["minimum"],compiler=h,final=final,final_counts=z["counts"],
                allowed=z["allowed"])
