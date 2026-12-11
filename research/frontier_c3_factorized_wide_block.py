"""Wide exact sparse relation compiler with independent qualification."""
from math import comb,prod
from pathlib import Path
import shutil
import subprocess
from frontier_c3_guarded_recoloring import verify_old,geo,digest
from frontier_c3_forbidden_spectrum import spectrum
from frontier_c3_marginal_geometry import geometry_bounds
HERE=Path(__file__).resolve().parent

def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:raise RuntimeError("g++ required")
    name="frontier_c3_factorized_wide_block"
    out=Path(directory)/name
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),
                    "-o",str(out)],check=True,timeout=60,capture_output=True,text=True)
    return out


def _compile(program,dim,split,S,I,B,target,census_cap,event_cap,work_cap,search_cap,target_cap,tuple_cap,timeout):
    n=len(I);k=len(B)
    data=[f"{len(S)} {dim} {split} {k} {len(target)}",
          *(" ".join(map(str,s)) for s in S)," ".join(map(str,I)),
          *(" ".join(map(str,(i,len(D),*D))) for i,D in B)," ".join(map(str,target))]
    try:z=subprocess.run([str(program),str(census_cap),str(event_cap),str(work_cap),str(search_cap),str(target_cap),str(tuple_cap)],
                        input="\n".join(data)+"\n",check=True,timeout=timeout,capture_output=True,text=True)
    except subprocess.TimeoutExpired:return dict(status="UNKNOWN",assignment=None,rows=None)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",assignment=None,rows=None)
    h=lines[0].split() if lines else []
    if len(h)!=25 or h[0]!="COMPLETE" or len(lines)!=4+k:raise ArithmeticError("wide header")
    nodes,scans,o4,o6,a4,a6,h4,h6,old,anchor,work,search,found,targets,joins,matched,private_probes,private_rejects,half_rows,checks,prunes,tuples,peak_half,dfs_nodes=map(int,h[1:])
    f=tuple(map(int,lines[1].split()));values=tuple(map(int,lines[2].split()))
    roots=tuple(tuple(map(int,l.split())) for l in lines[3:3+k])
    components=tuple(map(int,lines[-1].split()))
    if (min(nodes,scans,o4,o6,a4,a6,h4,h6,old,anchor,work,search,targets,joins,matched,private_probes,private_rejects,half_rows,checks,prunes,tuples,peak_half,dfs_nodes,*f)<0
            or targets>target_cap or tuples>tuple_cap or peak_half>125000 or tuples!=sum(f[1:])
            or private_rejects>targets or checks+dfs_nodes>search
            or nodes+scans>census_cap or old+anchor>event_cap or work>work_cap or search>search_cap
            or old!=3*o4+10*o6 or anchor!=3*a4+10*a6 or h4>a4 or h6>a6
            or o4>comb(n,4) or o6>comb(n,6) or a4>comb(n,3) or a6>comb(n,5)
            or len(f)!=256 or any(f[1<<k:]) or any(f[m] for m in range(1<<k) if m.bit_count()>6) or any(f[m]>prod(len(D) for j,(_,D) in enumerate(B) if m&(1<<j)) for m in range(1<<k))
            or len(roots)!=k or any(len(x)!=2 or min(x)<0 for x in roots)
            or tuple(sum(x[j] for x in roots) for j in (0,1))!=(o4,o6)
            or found not in (0,1) or len(values)!=(k if found else 0)
            or (found and f[0]) or (f[0] and search)):
        raise ArithmeticError("local ledger")
    # Independently validate component partition from nonempty exact scopes.
    todo=(1<<k)-1;expected=[]
    if not f[0]:
        while todo:
            C=todo&-todo
            while True:
                x=C
                for m,v in enumerate(f[1:1<<k],1):
                    if v and m&C:x|=m
                if x==C:break
                C=x
            if C&~todo:raise ArithmeticError("component overlap")
            expected.append(C);todo^=C
    if tuple(expected)!=components:raise ArithmeticError("component ledger")
    A=None
    if found:
        A=list(I)
        for (i,D),v in zip(B,values):
            if v not in D:raise ArithmeticError("domain")
            A[i]=v
        A=tuple(A)
    return dict(status="COMPLETE" if found else "NO_FEASIBLE",assignment=A,
                old_motifs=(o4,o6),anchor_motifs=(a4,a6),affected_anchor=(h4,h6),
                root_counts=roots,old_events=old,anchor_events=anchor,nodes=nodes,scans=scans,
                work=work,search=search,targets=targets,joins=joins,matched=matched,
                forbidden=f,values=values,components=components,private_probes=private_probes,
                private_rejects=private_rejects,half_rows=half_rows,relation_checks=checks,
                forward_prunes=prunes,tuples=tuples,peak_half=peak_half,dfs_nodes=dfs_nodes,
                arity_counts=tuple(sum(v for m,v in enumerate(f) if m.bit_count()==j) for j in range(9)))


def wide_block(program,verify_program,spectrum_program,work,dim,split,S,I,B,
                target=tuple(range(51)),census_cap=300_000_000,event_cap=10_000_000,
                work_cap=500_000_000,search_cap=100_000_000,target_cap=1_000_000,
                tuple_cap=2_000_000,timeout=300):
    """Exact scoped satisfiability, certified input and independent output.

    No old-only constraint outside block is needed by heredity of the
    certified fixed assignment. For a proper target subset, other bins
    may worsen; full final spectrum always reported.
    """
    S=tuple(map(tuple,S));I=tuple(I);B=tuple((i,tuple(D)) for i,D in B);target=tuple(target);n=len(I)
    geometry_bounds(dim,split,S)
    if (len(S)!=n+1 or not 1<=n<=768 or dim>84 or any(type(v) is not int or not 0<=v<51 for v in I)
            or len(B)>8 or tuple(i for i,D in B)!=tuple(sorted(set(i for i,D in B)))
            or any(type(i) is not int or not 0<=i<n or not D or D!=tuple(sorted(set(D))) or
                   any(type(v) is not int or not 0<=v<51 or v==I[i] for v in D) for i,D in B)
            or target!=tuple(sorted(set(target))) or any(type(p) is not int or not 0<=p<51 for p in target)
            or any(type(v) is not int or not 0<=v<=cap for v,cap in zip(
                (census_cap,event_cap,work_cap,search_cap,target_cap,tuple_cap),(300_000_000,10_000_000,500_000_000,100_000_000,1_000_000,2_000_000)))):
        raise ValueError("bounded local block")
    initial=verify_old(verify_program,work,dim,S[:-1],I)
    z=spectrum(spectrum_program,dim,S,I)
    if z["status"]!="COMPLETE":return dict(status="UNKNOWN",assignment=None,reason="INITIAL_SPECTRUM")
    q=_compile(program,dim,split,S,I,B,target,census_cap,event_cap,work_cap,search_cap,target_cap,tuple_cap,timeout)
    if q["status"]=="UNKNOWN":return q
    q.update(initial=initial,initial_assignment=I,block=B,target=target,
             source_sha256=digest(geo(S,dim)),initial_counts=z["counts"],supports=S,dim=dim,split=split)
    if q["assignment"] is None:return q
    A=q["assignment"]
    final=verify_old(verify_program,work,dim,S[:-1],A)
    v=spectrum(spectrum_program,dim,S,A)
    if v["status"]!="COMPLETE":return dict(status="UNKNOWN",assignment=None,reason="FINAL_SPECTRUM")
    if not set(target)<=set(v["allowed"]):raise ArithmeticError("target verification")
    return dict(q,qualification="EXACT_SPARSE_WIDE_BLOCK_TARGET",final=final,final_counts=v["counts"],allowed=v["allowed"])

