"""Exact exceptional profiles and all-multiplicity finite GF5 flow weights."""
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, product
from math import comb, prod
from pathlib import Path
import shutil
import subprocess

from frontier_c3_geometric_mass import prepare, saturation
from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector

HERE=Path(__file__).resolve().parent
CLASSES=("E","P","L","HH")


def profile(S,split):
    """Typed descending multiplicity partitions."""
    return tuple(tuple(sorted(Counter(c for s in S for c in s if (c>=split)==side).values(),
                              reverse=True)) for side in (False,True))


def incidence_masks(S):
    S=tuple(tuple(s) for s in S);m=len(S)
    if (m not in (4,6) or any(len(s)!=4 or len(set(s))!=4 for s in S)
            or len(set(map(frozenset,S)))!=m):
        raise ValueError("four or six distinct weight-four supports")
    occ=defaultdict(int)
    for i,s in enumerate(S):
        for c in s:occ[c]|=1<<i
    return tuple(sorted(occ.values()))


def components(m,masks):
    """Owner components; each coordinate attaches to exactly one."""
    remaining=(1<<m)-1;out=[]
    while remaining:
        c=remaining&-remaining
        while True:
            d=c
            for mask in masks:
                if mask&c:d|=mask
            if c==d:break
            c=d
        out.append(c);remaining^=c
    return tuple(out)


def signs(m):
    if m not in (4,6):raise ValueError("order")
    return tuple((0,)+tail for tail in combinations(range(1,m),m//2-1))


def zero_sum_count(h):
    if type(h) is not int or h<1:raise ValueError("positive incidence")
    return (4**h+4*(-1)**h)//5


@lru_cache(maxsize=4096)
def local_character(values):
    """Fourier transform of nonzero currents with zero coordinate sum."""
    counts=Counter(values);h=len(values)
    z=sum(4**counts[t]*(-1)**(h-counts[t]) for t in range(5))
    if z%5:raise ArithmeticError("local character integrality")
    return z//5


@lru_cache(maxsize=512)
def _flow_table(m,masks):
    sig=signs(m);q=len(masks);comps=components(m,masks)
    occ=tuple(tuple(i for i in range(m) if mask&(1<<i)) for mask in masks)
    if any(len(x)==1 for x in occ):
        return (0,)*len(sig)
    # Gauge fix lambda_{m-1}=0, since both balance vectors have sum zero.
    hist=[[0]*5 for _ in sig]
    demands=tuple(tuple(-4 if i in s else 4 for i in range(m)) for s in sig)
    for u in product(range(5),repeat=m-1):
        a=u+(0,)
        w=1
        for ids in occ:
            w*=local_character(tuple(sorted(a[i] for i in ids)))
            if not w:break
        if not w:continue
        for h,b in zip(hist,demands):
            h[sum(x*y for x,y in zip(a,b))%5]+=w
    bound=min(4**(3*m-q+len(comps)),prod(zero_sum_count(len(x)) for x in occ))
    result=[]
    for h,s in zip(hist,sig):
        if len(set(h[1:]))!=1 or (h[0]-h[1])%5**(m-1):
            raise ArithmeticError("cyclotomic orbit/integer certificate")
        z=(h[0]-h[1])//5**(m-1)
        if not 0<=z<=bound:raise ArithmeticError("flow bound")
        p=sum(1<<i for i in s)
        if any(2*(c&p).bit_count()!=c.bit_count() for c in comps) and z:
            raise ArithmeticError("component balance")
        result.append(z)
    return tuple(result)


def flow_table(S):
    """Exact counts for every balanced sign split, global reversal identified.

    These are counts of assignments to ALL participating owners, not
    probabilities under the dependent coefficient construction.
    """
    S=tuple(tuple(s) for s in S);m=len(S);masks=incidence_masks(S)
    comps=components(m,masks);q=len(masks)
    dim=3*m-q+len(comps)
    local=prod(zero_sum_count(x.bit_count()) for x in masks)
    return dict(counts=dict(zip(signs(m),_flow_table(m,masks))),
                coordinates=q,components=len(comps),affine_dimension=dim,
                forest_upper=4**dim,local_upper=local,upper=min(4**dim,local),
                degree_two=all(x.bit_count()==2 for x in masks),denominator=51**m)


def canonical_sign(m,left):
    left=tuple(sorted(left))
    if len(left)!=m//2 or len(set(left))!=len(left) or any(not 0<=i<m for i in left):
        raise ValueError("balanced sign")
    return left if 0 in left else tuple(i for i in range(m) if i not in left)


def motif_table(S,split):
    """Crosswalk of all sign splits and exact GF5 flow counts."""
    S=tuple(tuple(s) for s in S);m=len(S);f=flow_table(S)
    classes=Counter();sign_classes=Counter();defects=Counter();rows=[]
    for plus,z in f["counts"].items():
        minus=tuple(i for i in range(m) if i not in plus)
        A=[S[i] for i in plus];B=[S[i] for i in minus]
        t=saturation(A,split);u=saturation(B,split)
        ap=profile(A,split);bp=profile(B,split)
        if f["degree_two"] and (t!=u or ap!=bp):
            raise ArithmeticError("degree-two balanced profile symmetry")
        classes[CLASSES[t]]+=z;sign_classes[CLASSES[t]]+=1
        if f["degree_two"]:
            defects[tuple(sum(x==2 for x in side) for side in ap)]+=z
        rows.append((plus,CLASSES[t],ap,bp,z))
    return dict(f,rows=tuple(rows),class_weights=dict(classes),
                sign_classes=dict(sign_classes),defect_weights=dict(defects),
                total=sum(f["counts"].values()))


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:raise RuntimeError("g++ required")
    name="frontier_c3_exceptional_mass"
    exe=Path(directory)/name
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/(name+".cpp")),
                    "-o",str(exe)],check=True,timeout=60,capture_output=True,text=True)
    return exe


def event_census(program,dim,split,supports,indices,budget=2_000_000_000,
                 event_cap=200_000,timeout=180):
    S,I,n,bound,data=prepare(dim,split,supports,indices,(budget,event_cap))
    z=subprocess.run([str(program),str(budget),str(event_cap)],input=data,check=True,
                     timeout=timeout,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:return dict(status="UNKNOWN",events=None,counts=None,profiles=None)
    h=lines[0].split() if lines else []
    if len(h)!=8 or h[0]!="COMPLETE":raise ArithmeticError("event header")
    size,bad,keys,fibre,visits,lookups,joined=map(int,h[1:])
    if not (0<=size<=event_cap and 0<=bad<=51 and 0<=keys<=comb(n,2) and 0<=fibre<=125
            and 0<=lookups<=visits and 0<=joined and visits+joined<=budget and len(lines)==size+1):
        raise ArithmeticError("event work ledger")
    P=palette();cols=[_vector(dim,s,P[j]) for s,j in zip(S,I)]
    counts=[[0,0] for _ in P];classes=[[[0]*4 for _ in range(2)] for _ in P]
    events=set();profiles=Counter();coarse=Counter();degree_two=Counter()
    for line in lines[1:]:
        j,k,*ids=map(int,line.split())
        if not (0<=j<51 and k in (2,3) and len(ids)==2*k-1 and len(set(ids))==len(ids)
                and all(0<=i<n for i in ids)):
            raise ArithmeticError("literal event")
        a=tuple(ids[:k-1]);b=tuple(ids[k-1:]);event=(j,k,a,b)
        if a!=tuple(sorted(a)) or b!=tuple(sorted(b)) or event in events:
            raise ArithmeticError("canonical event")
        events.add(event);x=_vector(dim,S[-1],P[j])
        if any((sum(cols[i][c] for i in b)-sum(cols[i][c] for i in a)-x[c])%5 for c in range(dim)):
            raise ArithmeticError("event GF5 equality")
        A=[S[i] for i in a]+[S[-1]];B=[S[i] for i in b];U=A+B
        t=saturation(A,split);u=saturation(B,split)
        lp=profile(A,split);rp=profile(B,split);both=profile(U,split)
        masks=incidence_masks(U)
        if any(v.bit_count()<2 for v in masks) or len(components(2*k,masks))!=1 or t!=u:
            raise ArithmeticError("realized support connectivity/saturation")
        d2=all(v.bit_count()==2 for v in masks)
        if d2 and lp!=rp:raise ArithmeticError("degree-two profile symmetry")
        counts[j][k-2]+=1;classes[j][k-2][t]+=1
        profiles[k,lp,rp,both]+=1;coarse[k,CLASSES[t]]+=1
        degree_two[k,CLASSES[t],d2]+=1
    if sum(bool(a+b) for a,b in counts)!=bad or any(a>4 or b+max(0,n-3)*a>comb(n,2) for a,b in counts):
        raise ArithmeticError("certified prefix mass bound")
    return dict(status="COMPLETE",events=tuple(sorted(events)),counts=tuple(map(tuple,counts)),
                classes=tuple(tuple(map(tuple,c)) for c in classes),
                profiles=dict(profiles),coarse=dict(coarse),degree_two=dict(degree_two),
                exact_mass=size,allowed=tuple(j for j,(a,b) in enumerate(counts) if not a+b),
                charged_work=visits+joined)


def classify_historical(model,ids):
    """Actual original owner IDs, not inferred solely from occupancy."""
    from hyp105_aa4_branch_a_integrated_referee import source_d6, historical_bbo
    if len(ids)!=6:return "ORDER2"
    if source_d6(model,ids) is not None:return "D6"
    if historical_bbo(model,ids):return "HISTORICAL_BBO"
    return "OTHER"


def audit_event_weights(model,S,split,events):
    """Exact iid per-sign assignment counts for realized structural rows.

    The census is selected by the current assignment; never use its
    weighted sum as a global iid expectation over all potential motifs.
    """
    types=Counter();weights=Counter();profiles=Counter()
    for j,k,a,b in events:
        ids=tuple(sorted(a+b+(len(S)-1,)))
        U=[S[i] for i in ids]
        s=canonical_sign(2*k,[ids.index(i) for i in a+(len(S)-1,)])
        z=flow_table(U)
        count=z["counts"][s]
        if count<=0:raise ArithmeticError("realized event has zero structural weight")
        label=classify_historical(model,ids)
        t=CLASSES[saturation([S[i] for i in a]+[S[-1]],split)]
        types[k,t,label]+=1;weights[k,t,label]+=count
        profiles[k,t,z["coordinates"],z["degree_two"]]+=1
    return dict(types=dict(types),weights=dict(weights),profiles=dict(profiles))
