"""Exact projected fixed-sum compiler and bounded target qualification."""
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
    name="frontier_c3_projected_fixed_sums"
    out=Path(directory)/name
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),
                    "-o",str(out)],check=True,timeout=60,capture_output=True,text=True)
    return out


def compile_blocks(program,dim,split,S,I,blocks,target=tuple(range(51)),
                   sum_cap=700_000,join_cap=50_000_000,work_cap=400_000_000,
                   search_cap=100_000_000,key_cap=1_000_000,timeout=180):
    S=tuple(map(tuple,S));I=tuple(I);n=len(I)
    geometry_bounds(dim,split,S)
    blocks=tuple(tuple((i,tuple(D)) for i,D in B) for B in blocks)
    target=tuple(target)
    if (len(S)!=n+1 or not 0<=n<=160 or dim>84 or not 1<=len(blocks)<=200
            or target!=tuple(sorted(set(target))) or any(type(v) is not int or not 0<=v<51 for v in target)
            or any(type(v) is not int or not 0<=v<51 for v in I)
            or any(len(B)>4 or tuple(i for i,D in B)!=tuple(sorted(set(i for i,D in B)))
                   or any(type(i) is not int or not 0<=i<n or not D or D!=tuple(sorted(set(D)))
                          or any(type(v) is not int or not 0<=v<51 or v==I[i] for v in D) for i,D in B)
                   for B in blocks)
            or any(type(v) is not int or not 0<=v<=cap for v,cap in
                   zip((sum_cap,join_cap,work_cap,search_cap,key_cap),(700_000,50_000_000,400_000_000,100_000_000,1_000_000)))):
        raise ValueError("bounded projected block compiler")
    data=[f"{len(S)} {dim} {split} {len(blocks)} {len(target)}",
          *(" ".join(map(str,s)) for s in S)," ".join(map(str,I))," ".join(map(str,target))]
    for B in blocks:data.extend([str(len(B)),*(" ".join(map(str,(i,len(D),*D))) for i,D in B)])
    try:z=subprocess.run([str(program),str(sum_cap),str(join_cap),str(work_cap),str(search_cap),str(key_cap)],
                        input="\n".join(data)+"\n",check=True,timeout=timeout,capture_output=True,text=True)
    except subprocess.TimeoutExpired:return dict(status="UNKNOWN",assignment=None,rows=None)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",assignment=None,rows=None)
    h=lines[0].split() if lines else []
    if len(h)!=5 or h[0]!="COMPLETE":raise ArithmeticError("projection header")
    joins,work,search,size=map(int,h[1:])
    if not (0<=joins<=join_cap and 0<=work<=work_cap and 0<=search<=search_cap and
            1<=size<=len(blocks) and len(lines)==size+1):raise ArithmeticError("projection ledger")
    rows=[];assignment=None;block=None
    for i,line in enumerate(lines[1:]):
        idx,found,fixed,projection,j,t,p,m,nodes,w,peak,rejected,*a=map(int,line.split())
        B=blocks[i];k=len(B);f=tuple(a[:16]);values=tuple(a[16:])
        if (idx!=i or found not in (0,1) or len(f)!=16 or min(projection,j,t,p,m,nodes,w,peak,rejected,*f)<0
                or peak>key_cap or t>key_cap or peak>j or rejected>w
                or fixed!=sum(comb(n-k,h) for h in range(4)) or fixed>sum_cap
                or fixed+projection+j+p+m>w or f[0]>1
                or any(x>prod(len(D) for v,(_,D) in enumerate(B) if mask&(1<<v))
                       for mask,x in enumerate(f) if mask<1<<k) or any(f[1<<k:])
                or len(values)!=(k if found else 0) or (found and (i!=size-1 or f[0]))
                or (f[0] and nodes)):
            raise ArithmeticError("block ledger")
        if found:
            A=list(I)
            for (owner,D),v in zip(B,values):
                if v not in D:raise ArithmeticError("solution domain")
                A[owner]=v
            assignment=tuple(A);block=tuple(owner for owner,D in B)
        rows.append(dict(block=tuple(owner for owner,D in B),found=bool(found),fixed=fixed,
                         projection=projection,joins=j,targets=t,probes=p,matched=m,
                         nodes=nodes,work=w,peak_differences=peak,marginal_rejections=rejected,forbidden=f,values=values))
    if ((assignment is None and size!=len(blocks)) or sum(x["nodes"] for x in rows)!=search
            or sum(x["joins"] for x in rows)!=joins or sum(x["work"] for x in rows)!=work):
        raise ArithmeticError("incomplete projection ledger")
    return dict(status="COMPLETE",assignment=assignment,block=block,rows=tuple(rows),
                joins=joins,work=work,search=search,target=target)


def qualify(program,verify_program,spectrum_program,work,dim,split,S,I,blocks,target=tuple(range(51)),**caps):
    S=tuple(map(tuple,S));I=tuple(I)
    blocks=tuple(tuple((i,tuple(D)) for i,D in B) for B in blocks)
    initial=verify_old(verify_program,work,dim,S[:-1],I)
    z=spectrum(spectrum_program,dim,S,I)
    if z["status"]!="COMPLETE":return dict(status="UNKNOWN",assignment=None)
    q=compile_blocks(program,dim,split,S,I,blocks,target=target,**caps)
    if q["status"]!="COMPLETE":return q
    out=dict(q,initial=initial,initial_assignment=I,initial_counts=z["counts"],
             supports=S,dim=dim,split=split,domains=blocks,source_sha256=digest(geo(S,dim)))
    if q["assignment"] is None:return dict(out,status="NO_FEASIBLE")
    A=q["assignment"];final=verify_old(verify_program,work,dim,S[:-1],A)
    y=spectrum(spectrum_program,dim,S,A)
    if y["status"]!="COMPLETE":return dict(status="UNKNOWN",assignment=None)
    if not set(target)<=set(y["allowed"]):raise ArithmeticError("independent target spectrum")
    return dict(out,qualification="EXACT_PROJECTED_BLOCK",final=final,final_counts=y["counts"],allowed=y["allowed"])
