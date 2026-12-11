"""Localized exact block compilation and finite witness-cover lower bounds."""
from collections import Counter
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


def cover_minimum(edges,max_size=16,node_cap=2_000_000):
    """Exact minimum hitting set, branching on an uncovered edge.

    Memoize residual edge mask and remaining cardinality. A cover
    bound ceil(uncovered/max_degree) is sound even if selected owners
    are counted (their residual degree is zero). No partial answer.
    """
    H=tuple(sorted(set(tuple(sorted(set(e))) for e in edges)))
    if type(max_size) is not int or not 0<=max_size<=16 or type(node_cap) is not int or not 0<=node_cap<=2_000_000:
        raise ValueError("bounded transversal search")
    if len(H)>256:raise ValueError("edge envelope")
    U=tuple(sorted(set().union(*map(set,H)))) if H else ()
    C={i:sum(1<<j for j,e in enumerate(H) if i in e) for i in U}
    if any(not e for e in H):return dict(status="NO_FEASIBLE",minimum=None,cover=None,rounds=(),nodes=0)
    full=(1<<len(H))-1;memo={};nodes=0;rounds=[]
    class Limit(Exception):pass
    def visit(mask,k):
        nonlocal nodes
        if nodes>=node_cap:raise Limit()
        nodes+=1
        if not mask:return ()
        if not k:return None
        key=(mask,k)
        if key in memo:return memo[key]
        degrees={i:(m&mask).bit_count() for i,m in C.items()}
        if max(degrees.values(),default=0)*k<mask.bit_count():
            memo[key]=None;return None
        e=min((e for j,e in enumerate(H) if mask&(1<<j)),
              key=lambda e:(sum(degrees[i] for i in e),len(e),e))
        for i in sorted(e,key=lambda i:(-degrees[i],i)):
            a=visit(mask&~C[i],k-1)
            if a is not None:
                memo[key]=(i,)+a;return memo[key]
        memo[key]=None;return None
    try:
        for k in range(min(max_size,len(U))+1):
            start=nodes;a=visit(full,k);rounds.append((k,nodes-start,a is not None))
            if a is not None:
                a=tuple(sorted(a))
                if len(a)!=k or not all(set(a).intersection(e) for e in H):raise ArithmeticError("cover")
                return dict(status="COMPLETE",minimum=k,cover=a,rounds=tuple(rounds),nodes=nodes)
    except Limit:return dict(status="UNKNOWN",minimum=None,cover=None,rounds=None,nodes=nodes)
    return dict(status="NO_FEASIBLE",minimum=None,cover=None,rounds=tuple(rounds),nodes=nodes)


def audit_cover_certificate(dim,split,S,I,W,groups,cover):
    """Literal baseline lower certificate: disjoint subfamilies add their tau.

    Each group has one edge (bound1) or three edges with empty common
    intersection (bound2). No census/search trust needed: actual
    equalities suffice for necessity. A covering set of all supplied
    witnesses gives structural upper only, not a coefficient assignment.
    """
    S=tuple(map(tuple,S));I=tuple(I);n=len(I)
    geometry_bounds(dim,split,S)
    if len(S)!=n+1 or any(type(v) is not int or not 0<=v<51 for v in I):
        raise ValueError("certificate domain")
    edges=set()
    for a,b,p in W:
        a,b=tuple(a),tuple(b)
        if (len(a) not in (2,3) or len(a)!=len(b) or a!=tuple(sorted(set(a)))
                or b!=tuple(sorted(set(b))) or a>=b or set(a)&set(b) or n not in a+b
                or any(type(i) is not int or not 0<=i<=n for i in a+b)
                or type(p) is not int or not 0<=p<51 or not live(S,I,(a,b,p))):
            raise ArithmeticError("invalid literal cover witness")
        edges.add(tuple(sorted(set(a+b)-{n})))
    occupied=set();lower=0
    for group in groups:
        G=tuple(tuple(e) for e in group)
        if len(G) not in (1,3) or len(set(G))!=len(G) or not set(G)<=edges:
            raise ArithmeticError("invalid cover subfamily")
        sets=tuple(map(set,G));u=set().union(*sets)
        if occupied&u:raise ArithmeticError("overlapping cover subfamilies")
        occupied.update(u)
        if len(G)==1:lower+=1
        else:
            if set.intersection(*sets):raise ArithmeticError("nonempty common vertex")
            lower+=2
    C=tuple(cover)
    if (C!=tuple(sorted(set(C))) or any(type(i) is not int or not 0<=i<n for i in C)
            or len(C)!=lower or not all(set(C).intersection(e) for e in edges)):
        raise ArithmeticError("cover upper certificate")
    return dict(status="VALID_STRUCTURAL_MINIMUM",minimum=lower,witnesses=len(edges),
                groups=len(groups),group_bounds=tuple(1 if len(G)==1 else 2 for G in groups),
                covered_group_vertices=len(occupied))


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:raise RuntimeError("g++ required")
    name="frontier_c3_block_local_constraint_census"
    out=Path(directory)/name
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),
                    "-o",str(out)],check=True,timeout=60,capture_output=True,text=True)
    return out


def _compile(program,dim,split,S,I,B,target,census_cap,event_cap,work_cap,search_cap,timeout):
    n=len(I);k=len(B)
    data=[f"{len(S)} {dim} {split} {k} {len(target)}",
          *(" ".join(map(str,s)) for s in S)," ".join(map(str,I)),
          *(" ".join(map(str,(i,len(D),*D))) for i,D in B)," ".join(map(str,target))]
    try:z=subprocess.run([str(program),str(census_cap),str(event_cap),str(work_cap),str(search_cap)],
                        input="\n".join(data)+"\n",check=True,timeout=timeout,capture_output=True,text=True)
    except subprocess.TimeoutExpired:return dict(status="UNKNOWN",assignment=None,rows=None)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",assignment=None,rows=None)
    h=lines[0].split() if lines else []
    if len(h)!=17 or h[0]!="COMPLETE" or len(lines)!=3+k:raise ArithmeticError("local header")
    nodes,scans,o4,o6,a4,a6,h4,h6,old,anchor,work,search,found,targets,joins,matched=map(int,h[1:])
    f=tuple(map(int,lines[1].split()));values=tuple(map(int,lines[2].split()))
    roots=tuple(tuple(map(int,l.split())) for l in lines[3:])
    if (min(nodes,scans,o4,o6,a4,a6,h4,h6,old,anchor,work,search,targets,joins,matched,*f)<0
            or nodes+scans>census_cap or old+anchor>event_cap or work>work_cap or search>search_cap
            or old!=3*o4+10*o6 or anchor!=3*a4+10*a6 or h4>a4 or h6>a6
            or o4>comb(n,4) or o6>comb(n,6) or a4>comb(n,3) or a6>comb(n,5)
            or len(f)!=16 or any(f[1<<k:]) or any(f[m]>prod(len(D) for j,(_,D) in enumerate(B) if m&(1<<j)) for m in range(1<<k))
            or len(roots)!=k or any(len(x)!=2 or min(x)<0 for x in roots)
            or tuple(sum(x[j] for x in roots) for j in (0,1))!=(o4,o6)
            or found not in (0,1) or len(values)!=(k if found else 0)
            or (found and f[0]) or (f[0] and search)):
        raise ArithmeticError("local ledger")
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
                forbidden=f,values=values)


def local_block(program,verify_program,spectrum_program,work,dim,split,S,I,B,
                target=tuple(range(51)),census_cap=200_000_000,event_cap=5_000_000,
                work_cap=400_000_000,search_cap=100_000_000,timeout=180):
    """Exact scoped satisfiability, certified input and independent output.

    No old-only constraint outside block is needed by heredity of the
    certified fixed assignment. For a proper target subset, other bins
    may worsen; full final spectrum always reported.
    """
    S=tuple(map(tuple,S));I=tuple(I);B=tuple((i,tuple(D)) for i,D in B);target=tuple(target);n=len(I)
    geometry_bounds(dim,split,S)
    if (len(S)!=n+1 or not 1<=n<=768 or dim>84 or any(type(v) is not int or not 0<=v<51 for v in I)
            or len(B)>4 or tuple(i for i,D in B)!=tuple(sorted(set(i for i,D in B)))
            or any(type(i) is not int or not 0<=i<n or not D or D!=tuple(sorted(set(D))) or
                   any(type(v) is not int or not 0<=v<51 or v==I[i] for v in D) for i,D in B)
            or target!=tuple(sorted(set(target))) or any(type(p) is not int or not 0<=p<51 for p in target)
            or any(type(v) is not int or not 0<=v<=cap for v,cap in zip(
                (census_cap,event_cap,work_cap,search_cap),(200_000_000,5_000_000,400_000_000,100_000_000)))):
        raise ValueError("bounded local block")
    initial=verify_old(verify_program,work,dim,S[:-1],I)
    z=spectrum(spectrum_program,dim,S,I)
    if z["status"]!="COMPLETE":return dict(status="UNKNOWN",assignment=None,reason="INITIAL_SPECTRUM")
    q=_compile(program,dim,split,S,I,B,target,census_cap,event_cap,work_cap,search_cap,timeout)
    if q["status"]=="UNKNOWN":return q
    q.update(initial=initial,initial_assignment=I,block=B,target=target,
             source_sha256=digest(geo(S,dim)),initial_counts=z["counts"])
    if q["assignment"] is None:return q
    A=q["assignment"]
    final=verify_old(verify_program,work,dim,S[:-1],A)
    v=spectrum(spectrum_program,dim,S,A)
    if v["status"]!="COMPLETE":return dict(status="UNKNOWN",assignment=None,reason="FINAL_SPECTRUM")
    if not set(target)<=set(v["allowed"]):raise ArithmeticError("target verification")
    return dict(q,qualification="EXACT_LOCAL_BLOCK_TARGET",final=final,final_counts=v["counts"],allowed=v["allowed"])


def baseline_witnesses(census_program,spectrum_program,dim,split,S,I):
    """Complete literal baseline witness list, compare independent spectrum."""
    n=len(I);q=census(census_program,dim,split,S,weighted=False)
    if q["status"]!="COMPLETE":return None
    W=[]
    for ids in q["motifs"]:
        for s in signs(len(ids)):
            p=anchor_pattern(S,(ids,s,0),I,n)
            if p is not None:
                w=witness((ids[j] for j in s),(i for j,i in enumerate(ids) if j not in s),p)
                if not live(S,I,w):raise ArithmeticError("literal witness")
                W.append(w)
    row=tuple(sum(w[2]==p for w in W) for p in range(51))
    z=spectrum(spectrum_program,dim,S,I)
    if z["status"]!="COMPLETE":return None
    if tuple(sum(v) for v in z["counts"])!=row:raise ArithmeticError("baseline spectrum")
    return dict(witnesses=tuple(sorted(W)),row=row,motifs=q["counts"])


def greedy_block(W,n,k=4):
    edges=[set(a+b)-{n} for a,b,p in W];R=[]
    for _ in range(k):
        c=Counter(i for e in edges if not set(R)&e for i in e)
        if not c:break
        R.append(min(c,key=lambda i:(-c[i],i)))
    R=tuple(sorted(R))
    target=tuple(p for p in sorted(set(w[2] for w in W)) if all(set(R)&e for e,w in zip(edges,W) if w[2]==p))
    return R,target
