"""Three free supports: exact signed obstruction tensor and certified product bounds."""
from collections import Counter
from functools import lru_cache
from itertools import product
from math import comb,prod
from pathlib import Path
from subprocess import run,TimeoutExpired
import shutil

from frontier_c3_guarded_recoloring import P,verify_old,geo,digest
from frontier_c3_marginal_geometry import geometry_bounds
from frontier_c3_anchored_motif_census import census
from frontier_c3_exceptional_mass import signs
from frontier_c3_forbidden_spectrum import spectrum
from frontier_c3_multi_anchor_reserve import rectangle

HERE=Path(__file__).resolve().parent
FULL=(1<<51)-1


def bits(m):
    while m:
        b=m&-m;yield b.bit_length()-1;m^=b


def classes():
    return tuple((m,s,t) for m in range(1,8) for s in range(1,8)
                 if s&m==s and s&(m&-m) for t in (2,3)
                 if max(s.bit_count(),(m^s).bit_count())<=t)


def prepare(dim,split,S,I):
    S=tuple(map(tuple,S));I=tuple(I)
    geometry_bounds(dim,split,S)
    if len(S)!=len(I)+3 or len(I)>765 or dim>84 or any(type(p) is not int or not 0<=p<51 for p in I):
        raise ValueError("three distinct anchors required")
    return S,I


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:raise RuntimeError("g++ required")
    name="frontier_c3_three_anchor_obstruction";exe=Path(directory)/name
    run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),"-o",str(exe)],
        check=True,timeout=60,capture_output=True,text=True)
    return exe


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
    if len(lines)!=1+len(classes()) or len(h)!=7 or h[0]!="COMPLETE":raise ArithmeticError("projection header")
    fixed,work,joins,projections,disjoint,matched=map(int,h[1:]);C=[]
    for key,line in zip(classes(),lines[1:]):
        m,s,t,*v=map(int,line.split());pairs=tuple(zip(v[::2],v[1::2]))
        if ((m,s,t)!=key or len(v)%2 or tuple(sorted(set(i for i,c in pairs)))!=tuple(i for i,c in pairs)
                or any(not 0<=i<51**m.bit_count() or c<=0 for i,c in pairs)):
            raise ArithmeticError("projection class")
        C.append((key,pairs))
    if (fixed!=sum(comb(len(I),k) for k in range(4)) or fixed>sum_cap or not 0<=disjoint<=joins<=join_cap
            or not fixed+projections+joins+matched<=work<=work_cap or matched!=sum(c for k,v in C for i,c in v)):
        raise ArithmeticError("projection ledger")
    return dict(status="COMPLETE",counts=tuple(C),fixed=fixed,work=work,joins=joins,
                projections=projections,disjoint=disjoint,matched=matched)


def structural(exe,dim,split,S,I,event_cap=2_000_000,timeout=180):
    """Root at largest anchor; canonical sign at smallest active anchor.
    Independent Python literal nibble sums, exact residual histograms.
    """
    S,I=prepare(dim,split,S,I);n=len(I)
    if type(event_cap) is not int or not 0<=event_cap<=2_000_000:raise ValueError("event cap")
    three=sum(3<<(4*c) for c in range(dim));high=sum(8<<(4*c) for c in range(dim));five=sum(5<<(4*c) for c in range(dim))
    def add(a,b):
        z=a+b;return z-5*(((z+three)&high)>>3)
    def neg(a):return add(five-a,0)
    def vec(i,p):return sum(a<<(4*c) for c,a in zip(S[i],P[p]))
    V=[vec(i,p) for i,p in enumerate(I)];NV=list(map(neg,V))
    A=tuple(tuple(vec(n+j,p) for p in range(51)) for j in range(3));NA=tuple(tuple(map(neg,v)) for v in A)
    targets={k:Counter() for k in classes()};examples={k:{} for k in classes()}
    events=0;ledger=[]
    for end in range(n,n+3):
        try:z=census(exe,dim,split,S[:end+1],weighted=False,timeout=timeout)
        except TimeoutExpired:return dict(status="UNKNOWN",counts=None)
        if z["status"]!="COMPLETE":return dict(status="UNKNOWN",counts=None)
        ledger.append(dict(motifs=z["counts"],work=z["charged_work"]))
        for ids in z["motifs"]:
            active=tuple(i for i in ids if i>=n);m=sum(1<<(i-n) for i in active);t=len(ids)//2
            for sg in signs(len(ids)):
                if events==event_cap:return dict(status="UNKNOWN",counts=None)
                events+=1;pos=ids.index(active[0]) in sg;s=0;v=0;left=[];right=[]
                for j,i in enumerate(ids):
                    plus=(j in sg)==pos
                    (left if plus else right).append(i)
                    if i>=n:
                        if plus:s|=1<<(i-n)
                    else:v=add(v,NV[i] if plus else V[i])
                key=(m,s,t)
                targets[key][v]+=1
                if m==7:examples[key].setdefault(v,(tuple(left),tuple(right)))
    C=[];W={};probes=matched=0
    for m,s,t in classes():
        row=[];T=targets[m,s,t]
        if T:
            active=tuple(bits(m))
            for idx,ps in enumerate(product(range(51),repeat=len(active))):
                probes+=1;v=0
                for j,p in zip(active,ps):v=add(v,(A if s&(1<<j) else NA)[j][p])
                c=T.get(v,0)
                if c:
                    row.append((idx,c));matched+=c
                    if m==7:W.setdefault(idx,(examples[m,s,t][v],(m,s,t)))
        C.append(((m,s,t),tuple(row)))
    return dict(status="COMPLETE",counts=tuple(C),events=events,probes=probes,matched=matched,
                targets=sum(map(len,targets.values())),census=tuple(ledger),witnesses=W)


def encode(ps):
    x=0
    for p in ps:x=51*x+p
    return x


def decode(x,k):
    out=[]
    for _ in range(k):out.append(x%51);x//=51
    return tuple(reversed(out))


def tables(C):
    """Aggregate orientations by active mask and order; no multiplicity loss."""
    out={(m,t):Counter() for m in range(1,8) for t in (2,3)}
    for (m,s,t),row in C:out[m,t].update(dict(row))
    return out


def analyze(C):
    T=tables(C);bad={m:set(T[m,2])|set(T[m,3]) for m in range(1,8)}
    D=tuple(tuple(p for p in range(51) if p not in bad[1<<i]) for i in range(3))
    pairs={};edges=[]
    for i,j in ((0,1),(0,2),(1,2)):
        m=(1<<i)|(1<<j);R=[]
        for p in range(51):
            row=0
            if p in D[i]:
                for q in D[j]:
                    if 51*p+q not in bad[m]:row|=1<<q
                    else:edges.append((51*i+p,51*j+q))
            R.append(row)
        pairs[i,j]=tuple(R)
    essential=[];compatible=0;pairwise=0
    for p in D[0]:
        for q in bits(pairs[0,1][p]):
            for z in bits(pairs[0,2][p]&pairs[1,2][q]):
                pairwise+=1;idx=encode((p,q,z))
                if idx in bad[7]:
                    essential.append(idx);edges.append((p,51+q,102+z))
                else:compatible+=1
    return dict(domains=D,pairs=pairs,essential=tuple(essential),compatible=compatible,pairwise=pairwise,
                edges=tuple(sorted(set(edges),key=lambda e:(len(e),e))),bad_counts=tuple(len(bad[m]) for m in range(1,8)))


def box(A,cap=2_000_000,state_cap=30_000):
    """Exact minimal deletion Pareto DP, or certified lower/upper interval.
    Edges already stripped of unary/binary redundant obstructions.
    """
    if type(cap) is not int or not 0<=cap<=2_000_000 or type(state_cap) is not int or not 0<=state_cap<=30_000:
        raise ValueError("box cap")
    D=A["domains"];E=A["edges"];N=tuple(map(len,D))
    avail=sum(1<<(51*i+p) for i,d in enumerate(D) for p in d)
    if not A["compatible"]:return dict(status="COMPLETE",lower=0,upper=0,domains=((),(),()),work=0,states=0,splits=0,frontier=())
    em=tuple(sum(1<<v for v in e) for e in E);inc=[0]*153
    for i,e in enumerate(E):
        for v in e:inc[v]|=1<<i
    whole=(1<<len(E))-1
    groups=tuple(FULL<<(51*i) for i in range(3))
    def sizes(m):return tuple((m&g).bit_count() for g in groups)
    def domains(m):return tuple(tuple(v-51*i for v in bits(m&g)) for i,g in enumerate(groups))
    # Deterministic greedy cover, never remove last available group member.
    rest=whole;removed=0
    while rest:
        ns=sizes(avail^removed)
        candidates=[v for v in bits(avail^removed) if ns[v//51]>1 and inc[v]&rest]
        if not candidates:break
        v=max(candidates,key=lambda v:((inc[v]&rest).bit_count()*ns[v//51],-v))
        removed|=1<<v;rest&=~inc[v]
    M=avail^removed
    if rest:
        essential=set(A["essential"])
        p,q,z=next((p,q,z) for p in D[0] for q in bits(A["pairs"][0,1][p])
                   for z in bits(A["pairs"][0,2][p]&A["pairs"][1,2][q]) if encode((p,q,z)) not in essential)
        M=(1<<p)|(1<<(51+q))|(1<<(102+z))
    for v in bits(avail&~M):
        m=M|1<<v
        if not any(em[i]&m==em[i] for i in bits(inc[v])):M=m
    if any(e&M==e for e in em):raise ArithmeticError("greedy box")
    lower=prod(sizes(M));upper=A["compatible"];front={}
    # Necessary pairwise cardinality feasibility yields independently
    # computed upper bound, even if exact ternary DP exhausts.
    pairfront={}
    for (i,j),R in A["pairs"].items():
        z=rectangle(R,cap=200_000)
        if z["status"]=="COMPLETE":pairfront[i,j]=z["frontier"]
    bound=max((a*b*c for a,b,c in product(*(range(1,k+1) for k in N))
               for v in ((a,b,c),)
               if all(any(v[i]<=x and v[j]<=y for x,y in F)
                      for (i,j),F in pairfront.items())),default=0)
    upper=min(upper,bound)
    if lower>upper:raise ArithmeticError("upper bound")
    work=states=splits=0
    class Limit(Exception):pass
    def tick():
        nonlocal work
        if work==cap:raise Limit()
        work+=1
    def put(out,m):
        tick();k=sizes(m)
        if k not in out or m<out[k]:out[k]=m
    def prune(out):
        best=[154]*52;keep={}
        for (a,b,c),m in sorted(out.items()):
            tick()
            if min(best[:b+1])<=c:continue
            keep[a,b,c]=m;best[b]=min(best[b],c)
        return keep
    @lru_cache(None)
    def solve(mask):
        nonlocal states,splits
        tick()
        if states==state_cap:raise Limit()
        states+=1
        if not mask:return {(0,0,0):0}
        # Connected component of first surviving edge in incidence graph.
        component=0;todo=mask&-mask;vertices=0
        while todo:
            bit=todo&-todo;todo^=bit;component|=bit;tick()
            for v in E[bit.bit_length()-1]:
                if vertices&(1<<v):continue
                vertices|=1<<v;todo|=inc[v]&mask&~component
        if component!=mask:
            splits+=1;out={}
            for a in solve(component).values():
                for b in solve(mask^component).values():put(out,a|b)
            return prune(out)
        edge=E[(mask&-mask).bit_length()-1];out={}
        for v in edge:
            for a in solve(mask&~inc[v]).values():put(out,a|1<<v)
        return prune(out)
    try:
        # Even equality of greedy and pairwise bounds is a complete
        # area proof, but not a full cardinality frontier proof.
        if lower!=upper:
            front=solve(whole)
            best=max(front.values(),key=lambda m:(prod(sizes(avail^m)),-m))
            M=avail^best;lower=upper=prod(sizes(M))
    except Limit:
        pass
    if any(e&M==e for e in em):raise ArithmeticError("terminal box")
    if lower!=prod(sizes(M)) or lower>upper:raise ArithmeticError("box ledger")
    return dict(status="COMPLETE" if lower==upper else "BOUNDED",lower=lower,upper=upper,domains=domains(M),
                work=work,states=states,splits=splits,frontier=tuple(sorted(sizes(avail^m) for m in front.values())),
                pair_frontiers=tuple((ij,F) for ij,F in sorted(pairfront.items())),edges=len(E))


def sequential(exe,dim,S,I,C,A,sample_cap=16):
    """Deterministic certified pair samples; exact third-anchor spectrum."""
    T=tables(C);n=len(I);pairs=A["pairs"][0,1]
    # Include first essential triple's pair, and spread samples across rows.
    candidates=[(p,q) for p in range(51) for q in bits(pairs[p])]
    chosen=[]
    if A["essential"]:chosen.append(decode(A["essential"][0],3)[:2])
    if candidates:
        chosen.extend(candidates[i*(len(candidates)-1)//max(1,sample_cap-1)] for i in range(sample_cap))
    chosen=tuple(dict.fromkeys(chosen));used=0;receipts=[]
    x=spectrum(exe,dim,S[:-2],I)
    if x["status"]!="COMPLETE":return None
    if x["counts"]!=tuple((T[1,2][p],T[1,3][p]) for p in range(51)):raise ArithmeticError("single x")
    for p,q in chosen:
        y=spectrum(exe,dim,S[:-1],I+(p,))
        if y["status"]!="COMPLETE":return None
        if q not in y["allowed"]:raise ArithmeticError("invalid pair")
        if y["counts"]!=tuple(tuple(T[2,t][j]+T[3,t][51*p+j] for t in (2,3)) for j in range(51)):
            raise ArithmeticError("pair spectrum")
        z=spectrum(exe,dim,S,I+(p,q))
        if z["status"]!="COMPLETE":return None
        expected=tuple(tuple(T[4,t][j]+T[5,t][51*p+j]+T[6,t][51*q+j]+T[7,t][encode((p,q,j))]
                             for t in (2,3)) for j in range(51))
        if z["counts"]!=expected:raise ArithmeticError("third spectrum")
        used+=y["posting_visits"]+y["fibre_rows"]+z["posting_visits"]+z["fibre_rows"]
        receipts.append((p,q,z["counts"]))
    return dict(samples=tuple(receipts),work=used+x["posting_visits"]+x["fibre_rows"])


def qualify(proj,cens,sp,ver,work,dim,split,S,I,box_cap=2_000_000):
    S,I=prepare(dim,split,S,I)
    old=verify_old(ver,work,dim,S[:-3],I)
    a=structural(cens,dim,split,S,I)
    if a["status"]!="COMPLETE":return dict(status="UNKNOWN",counts=None)
    C=a["counts"];b=None
    if len(I)<=160:
        b=projected(proj,dim,split,S,I)
        if b["status"]!="COMPLETE":return dict(status="UNKNOWN",counts=None)
        if b["counts"]!=C:raise ArithmeticError("projected tensor disagreement")
    A=analyze(C);z=box(A,cap=box_cap)
    v=sequential(sp,dim,S,I,C,A)
    if v is None:return dict(status="UNKNOWN",counts=None)
    witness=None
    if A["essential"]:
        idx=A["essential"][0];ps=decode(idx,3);(left,right),key=a["witnesses"][idx]
        vals=I+ps
        def total(ids):
            r=[0]*dim
            for i in ids:
                for c,p in zip(S[i],P[vals[i]]):r[c]=(r[c]+p)%5
            return r
        if total(left)!=total(right) or len(left)!=len(right) or set(left)&set(right):
            raise ArithmeticError("literal essential witness")
        witness=dict(patterns=ps,left=left,right=right,kind=key)
    return dict(status="COMPLETE",qualification="EXACT_THREE_ANCHOR_TENSOR",supports=S,dim=dim,split=split,
                assignment=I,source_sha256=digest(geo(S,dim)),old=old,counts=C,
                analysis={k:v for k,v in A.items() if k not in ("pairs","edges")},
                box=z,witness=witness,structural={k:v for k,v in a.items() if k not in ("counts","witnesses")},
                projected=None if b is None else {k:v for k,v in b.items() if k!="counts"},sequential=v)
