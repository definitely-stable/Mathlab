"""Exact two-anchor reserve: disjoint trade tensor and maximum safe rectangle."""
from math import comb
from pathlib import Path
from subprocess import run,TimeoutExpired
import shutil
from frontier_c3_guarded_recoloring import P,verify_old,geo,digest
from frontier_c3_marginal_geometry import geometry_bounds
from frontier_c3_forbidden_spectrum import spectrum
from frontier_c3_anchored_motif_census import census
from frontier_c3_exceptional_mass import signs

FULL=(1<<51)-1
HERE=Path(__file__).resolve().parent


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:raise RuntimeError("g++ required")
    name="frontier_c3_multi_anchor_reserve"
    exe=Path(directory)/name
    run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),"-o",str(exe)],
        check=True,timeout=60,capture_output=True,text=True)
    return exe


def prepare(dim,split,S,I):
    S=tuple(map(tuple,S));I=tuple(I)
    geometry_bounds(dim,split,S)
    if len(S)!=len(I)+2 or len(I)>766 or dim>84 or any(type(p) is not int or not 0<=p<51 for p in I):
        raise ValueError("two distinct anchors required")
    return S,I


def projected(exe,dim,split,S,I,sum_cap=700_000,work_cap=100_000_000,join_cap=10_000_000,timeout=180):
    S,I=prepare(dim,split,S,I)
    if len(I)>160 or any(type(x) is not int or not 0<=x<=cap for x,cap in zip(
            (sum_cap,work_cap,join_cap),(700_000,100_000_000,10_000_000))):
        raise ValueError("projection envelope")
    data=f"{len(S)} {dim} {split}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    try:z=run([str(exe),str(sum_cap),str(work_cap),str(join_cap)],input=data,text=True,
              capture_output=True,check=True,timeout=timeout)
    except TimeoutExpired:return dict(status="UNKNOWN",counts=None)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",counts=None)
    h=lines[0].split()
    if len(lines)!=9 or len(h)!=7 or h[0]!="COMPLETE":raise ArithmeticError("projection header")
    fixed,work,joins,projections,disjoint,matched=map(int,h[1:])
    counts=tuple(tuple(map(int,l.split())) for l in lines[1:])
    if (fixed!=sum(comb(len(I),k) for k in range(4)) or fixed>sum_cap
            or not 0<=disjoint<=joins<=join_cap or not fixed+projections+joins+matched<=work<=work_cap
            or tuple(map(len,counts))!=(51,51,51,51,2601,2601,2601,2601)
            or any(v<0 for row in counts for v in row) or matched!=sum(map(sum,counts))):
        raise ArithmeticError("projection ledger")
    return dict(status="COMPLETE",counts=counts,fixed=fixed,work=work,joins=joins,
                projections=projections,disjoint=disjoint,matched=matched)


def structural(exe,dim,split,S,I,event_cap=1_000_000,timeout=180):
    """Independent structural census, exact sparse-coordinate literal residuals.
    Counts all disjoint signed events, even at individually forbidden values.
    """
    S,I=prepare(dim,split,S,I);n=len(I)
    if type(event_cap) is not int or not 0<=event_cap<=1_000_000:raise ValueError("event cap")
    counts=[[0]*(51 if j<4 else 2601) for j in range(8)]
    def key(d):return tuple(sorted((c,a%5) for c,a in d.items() if a%5))
    def add(d,i,p,sg):
        for c,a in zip(S[i],P[p]):d[c]=d.get(c,0)+sg*a
    keys=[{} for _ in range(4)]
    for p in range(51):
        for j in (0,1):
            v={};add(v,n+j,p,1);keys[j].setdefault(key(v),[]).append(p)
        for q in range(51):
            for j in (2,3):
                v={};add(v,n,p,1);add(v,n+1,q,1 if j==2 else -1)
                keys[j].setdefault(key(v),[]).append(51*p+q)
    events=matches=0;ledger=[]
    for end in (n,n+1):
        try:z=census(exe,dim,split,S[:end+1],weighted=False,timeout=timeout)
        except TimeoutExpired:return dict(status="UNKNOWN",counts=None)
        if z["status"]!="COMPLETE":return dict(status="UNKNOWN",counts=None)
        ledger.append(dict(motifs=z["counts"],work=z["charged_work"]))
        for ids in z["motifs"]:
            for sg in signs(len(ids)):
                if events==event_cap:return dict(status="UNKNOWN",counts=None)
                events+=1
                active=tuple(i for i in ids if i>=n)
                positive=ids.index(active[0]) in sg
                def sign(i):return 1 if (ids.index(i) in sg)==positive else -1
                kind=(active[0]-n if len(active)==1 else 2 if sign(n+1)==1 else 3)
                v={}
                for i in ids:
                    if i<n:add(v,i,I[i],-sign(i))
                for j in keys[kind].get(key(v),()):
                    counts[2*kind+len(ids)//2-2][j]+=1;matches+=1
    return dict(status="COMPLETE",counts=tuple(map(tuple,counts)),events=events,matches=matches,census=tuple(ledger))


def matrix(C):
    """Bit row p contains all q extending the certified B."""
    x,y=tuple(tuple(C[2*j][p]+C[2*j+1][p] for p in range(51)) for j in range(2))
    return tuple(sum(1<<q for q in range(51) if not (x[p] or y[q] or
                sum(C[j][51*p+q] for j in range(4,8)))) for p in range(51))


def rectangle(rows,cap=1_000_000,width=51):
    """Exact max-area nonempty biclique via closure of row intersections.
    Deterministic tie break (larger min side, then lex smaller domains).
    No optimality claim on cap refusal.
    """
    rows=tuple(rows)
    if (type(width) is not int or not 1<=width<=51 or not 1<=len(rows)<=51
            or any(type(m) is not int or not 0<=m<1<<width for m in rows)
            or type(cap) is not int or not 0<=cap<=1_000_000):raise ValueError("rectangle domain")
    # Start with empty intersection (all columns); derive all nonempty
    # intersections, merging equal masks. Charge before each AND.
    masks={(1<<width)-1};work=0
    for row in sorted(set(rows)):
        for m in tuple(sorted(masks)):
            if work>=cap:return dict(status="UNKNOWN",area=None,left=None,right=None)
            work+=1
            q=m&row
            if q:masks.add(q)
    best=(0,0,(),());pareto=set()
    for m in masks:
        if work>=cap:return dict(status="UNKNOWN",area=None,left=None,right=None)
        work+=1
        L=tuple(i for i,row in enumerate(rows) if row&m==m)
        if not L:continue
        R=tuple(i for i in range(width) if m&(1<<i))
        a=len(L)*len(R);b=min(len(L),len(R));pareto.add((len(L),len(R)))
        if (a,b)>best[:2] or ((a,b)==best[:2] and (L,R)<best[2:]):best=(a,b,L,R)
    front=tuple(sorted((a,b) for a,b in pareto if not any(c>=a and d>=b and (c,d)!=(a,b) for c,d in pareto)))
    return dict(status="COMPLETE",area=best[0],left=best[2],right=best[3],
                frontier=front,intersections=len(masks),work=work)


def sequential(exe,dim,S,I,C,budget=2_000_000_000,timeout=180):
    """Independent sequential insertion comparison on every admissible x row."""
    used=queries=0;rows=[]
    def query(S,I):
        nonlocal used,queries
        if used>=budget:return None
        try:z=spectrum(exe,dim,S,I,budget=budget-used,timeout=timeout)
        except TimeoutExpired:return None
        queries+=1
        if z["status"]!="COMPLETE":return None
        used+=z["posting_visits"]+z["fibre_rows"]
        return z
    x=query(S[:-1],I);y=query(S[:-2]+(S[-1],),I)
    if x is None or y is None:return None
    if x["counts"]!=tuple(zip(C[0],C[1])) or y["counts"]!=tuple(zip(C[2],C[3])):
        raise ArithmeticError("single spectrum disagreement")
    for p in range(51):
        if p not in x["allowed"]:rows.append(0);continue
        z=query(S,I+(p,))
        if z is None:return None
        expect=tuple(tuple(C[2+t][q]+C[4+t][51*p+q]+C[6+t][51*p+q] for t in (0,1)) for q in range(51))
        if z["counts"]!=expect:raise ArithmeticError("joint spectrum disagreement")
        rows.append(sum(1<<q for q in z["allowed"]))
    if tuple(rows)!=matrix(C):raise ArithmeticError("matrix disagreement")
    return dict(rows=tuple(rows),queries=queries,work=used)


def qualify(proj,cens,sp,ver,work,dim,split,S,I,rectangle_cap=1_000_000):
    S,I=prepare(dim,split,S,I)
    old=verify_old(ver,work,dim,S[:-2],I)
    a=structural(cens,dim,split,S,I)
    if a["status"]!="COMPLETE":return dict(status="UNKNOWN",matrix=None)
    C=a["counts"];b=None
    if len(I)<=160:
        b=projected(proj,dim,split,S,I)
        if b["status"]!="COMPLETE":return dict(status="UNKNOWN",matrix=None)
        if b["counts"]!=C:raise ArithmeticError("independent projected counts")
    v=sequential(sp,dim,S,I,C)
    if v is None:return dict(status="UNKNOWN",matrix=None)
    rows=matrix(C);rect=rectangle(rows,cap=rectangle_cap)
    if rect["status"]!="COMPLETE":return dict(status="UNKNOWN",matrix=None)
    return dict(status="COMPLETE",qualification="EXACT_TWO_ANCHOR_RESERVE",supports=S,dim=dim,split=split,
                assignment=I,source_sha256=digest(geo(S,dim)),old=old,counts=C,matrix=rows,
                allowed=sum(x.bit_count() for x in rows),rectangle=rect,
                structural={k:v for k,v in a.items() if k!="counts"},
                projected=None if b is None else {k:v for k,v in b.items() if k!="counts"},sequential=v)
