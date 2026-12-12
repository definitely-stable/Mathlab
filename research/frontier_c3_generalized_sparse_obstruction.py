"""Exact sparse signed relations of rank <=6, up to eight free supports.
No dense 51**k tensor, no probabilistic equality keys.
"""
from collections import Counter,defaultdict
from itertools import product,combinations,permutations
import random
from math import comb,prod
from subprocess import TimeoutExpired
from frontier_c3_guarded_recoloring import P,verify_old,geo,digest
from frontier_c3_marginal_geometry import geometry_bounds
from frontier_c3_anchored_motif_census import census
from frontier_c3_exceptional_mass import signs
from frontier_c3_three_anchor_obstruction import encode,decode,bits
from frontier_c3_forbidden_spectrum import spectrum

MAX_K=8
MAX_EVENTS=4_000_000
MAX_WORK=60_000_000
MAX_TARGETS=500_000
MAX_TUPLES=2_000_000


def classes(k):
    if type(k) is not int or not 1<=k<=MAX_K:raise ValueError("anchor count")
    out=[]
    for m in range(1,1<<k):
        if m.bit_count()>6:continue
        s=m
        while s:
            if s&(m&-m):
                for t in (2,3):
                    if max(s.bit_count(),(m^s).bit_count())<=t:out.append((m,s,t))
            s=(s-1)&m
    return tuple(sorted(out))


def prepare(dim,split,S,I):
    S=tuple(map(tuple,S));I=tuple(I);k=len(S)-len(I)
    geometry_bounds(dim,split,S);classes(k)
    if len(I)>768 or any(type(p) is not int or not 0<=p<51 for p in I):
        raise ValueError("fixed assignment")
    return S,I,k


class Limit(Exception):pass


class GF:
    def __init__(self,d):
        self.three=sum(3<<(4*c) for c in range(d))
        self.high=sum(8<<(4*c) for c in range(d))
        self.five=sum(5<<(4*c) for c in range(d))
    def add(self,a,b):
        z=a+b;return z-5*(((z+self.three)&self.high)>>3)
    def neg(self,a):return self.add(self.five-a,0)
    def sub(self,a,b):return self.add(a,self.neg(b))
    def vec(self,S,p):return sum(a<<(4*c) for c,a in zip(S,P[p]))


def compile_sparse(exe,dim,split,S,I,*,event_cap=MAX_EVENTS,work_cap=MAX_WORK,
                   target_cap=MAX_TARGETS,tuple_cap=MAX_TUPLES,
                   census_cap=100_000_000,motif_cap=200_000,timeout=180):
    S,I,k=prepare(dim,split,S,I);n=len(I)
    if any(type(x) is not int or not 0<=x<=cap for x,cap in zip(
            (event_cap,work_cap,target_cap,tuple_cap,census_cap,motif_cap),
            (MAX_EVENTS,MAX_WORK,MAX_TARGETS,MAX_TUPLES,200_000_000,300_000))):
        raise ValueError("sparse compiler cap")
    gf=GF(dim);V=tuple(gf.vec(s,p) for s,p in zip(S,I));NV=tuple(map(gf.neg,V))
    A=tuple(tuple(gf.vec(s,p) for p in range(51)) for s in S[n:])
    NA=tuple(tuple(map(gf.neg,a)) for a in A)
    masks=tuple(sum(15<<(4*c) for c in s) for s in S[n:])
    targets={};examples={};groups={};C=[];W=[];ledgers=[]
    work=events=distinct=tuples=matched=outside_reject=private_reject=half_rows=probes=peak=0
    def tick(q=1):
        nonlocal work
        if q>work_cap-work:raise Limit()
        work+=q
    def group(m,s):
        key=m,s
        if key in groups:return groups[key]
        active=tuple(bits(m));u=0
        for j in active:u|=masks[j]
        Pst=[]
        for j in active:
            other=0
            for h in active:
                if h!=j:other|=masks[h]
            private=masks[j]&~other
            vals=(A if s&(1<<j) else NA)[j];post=defaultdict(list)
            for p,v in enumerate(vals):
                tick();post[v&private].append(p)
            Pst.append((private,post,vals))
        groups[key]=(active,u,tuple(Pst))
        return groups[key]
    try:
        # Each connected no-singleton motif rooted exactly once at its
        # largest active anchor. The fixed prefix is not enumerated.
        for end in range(n,n+k):
            z=census(exe,dim,split,S[:end+1],work_cap=census_cap,
                     motif_cap=motif_cap,weighted=False,timeout=timeout)
            if z["status"]!="COMPLETE":raise Limit()
            ledgers.append(dict(motifs=z["counts"],work=z["charged_work"]))
            for ids in z["motifs"]:
                active=tuple(i for i in ids if i>=n)
                m=sum(1<<(i-n) for i in active);t=len(ids)//2
                for sg in signs(len(ids)):
                    if events==event_cap:raise Limit()
                    events+=1;tick();positive=ids.index(active[0]) in sg;s=0;v=0
                    left=[];right=[]
                    for j,i in enumerate(ids):
                        plus=(j in sg)==positive
                        (left if plus else right).append(i)
                        if i>=n:
                            if plus:s|=1<<(i-n)
                        else:v=gf.add(v,NV[i] if plus else V[i])
                    a,u,posts=group(m,s)
                    if v&~u:outside_reject+=1;continue
                    if any((v&private) not in post for private,post,vals in posts):
                        private_reject+=1;continue
                    key=(m,s,t);T=targets.setdefault(key,Counter())
                    if v not in T:
                        if distinct==target_cap:raise Limit()
                        distinct+=1
                        examples.setdefault(key,{})[v]=(tuple(left),tuple(right))
                    T[v]+=1
        for key in classes(k):
            m,s,t=key;out=Counter();witness={}
            if key in targets:
                active,u,posts=group(m,s);h=len(active)
                for target,count in sorted(targets[key].items()):
                    D=tuple(post[target&private] for private,post,vals in posts)
                    # Exact minimum maximum half Cartesian size; no
                    # half contains >3 variables. Index uses base51.
                    choices=[]
                    for x in range(1,1<<h,2):
                        tick()
                        if x.bit_count()>3 or (h-x.bit_count())>3:continue
                        l=prod(len(D[j]) for j in range(h) if x>>j&1)
                        q=prod(len(D[j]) for j in range(h) if not x>>j&1)
                        choices.append((max(l,q),l+q,x))
                    size,_,cut=min(choices);peak=max(peak,size)
                    if size>51**3:raise ArithmeticError("half envelope")
                    def half(which):
                        nonlocal half_rows
                        H=[(0,0)]
                        for j in range(h):
                            if which>>j&1:
                                vals=posts[j][2];step=51**(h-j-1)
                                tick(len(H)*len(D[j]));half_rows+=len(H)*len(D[j])
                                H=[(gf.add(v,vals[p]),i+step*p) for v,i in H for p in D[j]]
                        return H
                    L=half(cut);R=half(((1<<h)-1)^cut)
                    if len(L)>len(R):L,R=R,L
                    index=defaultdict(list)
                    for v,i in R:tick();index[v].append(i)
                    for v,i in L:
                        tick();probes+=1
                        for j in index.get(gf.sub(target,v),()):
                            tick();idx=i+j
                            if idx not in out:
                                if tuples==tuple_cap:raise Limit()
                                tuples+=1;witness[idx]=examples[key][target]
                            out[idx]+=count;matched+=count
            C.append((key,tuple(sorted(out.items()))))
            # All realized class/tuple cells carry one literal witness;
            # exact multiplicity is separately counted.
            W.append((key,tuple((i,*witness[i]) for i in sorted(witness))))
    except (Limit,TimeoutExpired):
        return dict(status="UNKNOWN",counts=None,witnesses=None)
    if matched!=sum(c for key,row in C for i,c in row) or tuples!=sum(len(row) for key,row in C):
        raise ArithmeticError("sparse ledger")
    return dict(status="COMPLETE",counts=tuple(C),witnesses=tuple(W),
                events=events,work=work,targets=distinct,tuples=tuples,matched=matched,
                outside_reject=outside_reject,private_reject=private_reject,half_rows=half_rows,
                probes=probes,peak_half=peak,census=tuple(ledgers))


def audit_witnesses(dim,S,I,C,W):
    """Literal equality and serialization validation.
    A witness proves positivity, not exact multiplicity or completeness.
    """
    S=tuple(map(tuple,S));I=tuple(I);n=len(I);k=len(S)-n
    keys=classes(k);checked=0
    if tuple(tuple(key) for key,row in C)!=keys or tuple(tuple(key) for key,row in W)!=keys:
        raise ArithmeticError("witness class")
    for ((m,s,t),row),(_,wrow) in zip(C,W):
        active=tuple(bits(m));a0=t-s.bit_count();b0=t-(m^s).bit_count()
        cap=comb(n,a0)*comb(n-a0,b0) if n>=a0+b0 else 0
        ids=tuple(i for i,c in row)
        if (ids!=tuple(sorted(set(ids))) or tuple(i for i,a,b in wrow)!=ids or
                any(type(i) is not int or type(c) is not int or not 0<=i<51**len(active) or not 0<c<=cap
                    for i,c in row)):
            raise ArithmeticError("witness index/count envelope")
        for (idx,c),(_,a,b) in zip(row,wrow):
            a=tuple(a);b=tuple(b);ps=dict(zip((n+j for j in active),decode(idx,len(active))))
            if (len(a)!=t or len(b)!=t or len(set(a+b))!=2*t or
                    any(type(i) is not int or not 0<=i<len(S) for i in a+b) or
                    set(i for i in a+b if i>=n)!=set(ps) or
                    set(i for i in a if i>=n)!={n+j for j in active if s>>j&1}):
                raise ArithmeticError("witness scope")
            v=[0]*dim
            for ids,sign in ((a,1),(b,-1)):
                for i in ids:
                    for co,p in zip(S[i],P[I[i] if i<n else ps[i]]):v[co]=(v[co]+sign*p)%5
            if any(v):raise ArithmeticError("witness literal")
            checked+=1
    return checked


def project_classes(C,subset):
    """Drop anchors (not fix/marginalize); relabel the surviving masks."""
    scope=sum(1<<j for j in subset)
    def remap(m):return sum(1<<i for i,j in enumerate(subset) if m>>j&1)
    return tuple(sorted(((remap(m),remap(s),t),row) for (m,s,t),row in C if m&scope==m))


def high_rank_oracle(dim,split,S,I,C,work_cap=30_000_000):
    """Independent fixed-subset sums and unfiltered 3+3 joins for rank>=4.
    Only <=2 fixed owners total remain; no structural census or private filter.
    Dense-coordinate encoding uses base5 digit tuples (packed nibble arithmetic
    not reused). Enumeration of both halves is independent of targets.
    """
    S,I,k=prepare(dim,split,S,I);n=len(I)
    if type(work_cap) is not int or not 0<=work_cap<=30_000_000:raise ValueError("oracle cap")
    # Compact dense bytes, exact keys. Precompute signed sparse vectors
    # and use integer base5 coordinate digits through independent unpack/add.
    # Python bigint nibble representation with per-digit carry correction
    # is intentionally not used in this oracle.
    # Use sparse tuples as fixed residuals; active equations need only
    # union of active coordinates (<=24), represented by dense tuples.
    work=0;out=[]
    def tick(q=1):
        nonlocal work
        if q>work_cap-work:raise Limit()
        work+=q
    try:
        for (m,s,t),expected in C:
            h=m.bit_count()
            if h<4:continue
            active=tuple(bits(m));u=tuple(sorted({c for j in active for c in S[n+j]}));us=set(u)
            a=t-s.bit_count();b=t-(m^s).bit_count()
            # Filter fixed subsets by literal outside-support equality.
            # At rank>=4, a+b<=2 so each combination is at most quadratic.
            targets=Counter()
            for L in combinations(range(n),a):
                for R in combinations(range(n),b):
                    tick()
                    if set(L)&set(R):continue
                    v={}
                    for ids,sg in ((L,-1),(R,1)):
                        for i in ids:
                            for c,p in zip(S[i],P[I[i]]):v[c]=(v.get(c,0)+sg*p)%5
                    if any(p and c not in us for c,p in v.items()):continue
                    targets[tuple(v.get(c,0) for c in u)]+=1
            if not targets:
                if expected:raise ArithmeticError("independent empty targets")
                out.append(((m,s,t),()));continue
            vals=[]
            for j in active:
                val=[];sg=1 if s>>j&1 else -1
                for p in range(51):
                    x=dict(zip(S[n+j],P[p]));val.append(tuple(sg*x.get(c,0)%5 for c in u))
                vals.append(val)
            def half(lo,hi):
                H=[((0,)*len(u),0)]
                for j in range(lo,hi):
                    tick(len(H)*51)
                    H=[(tuple((x+y)%5 for x,y in zip(v,w)),idx+p*51**(h-j-1))
                       for v,idx in H for p,w in enumerate(vals[j])]
                return H
            L=half(0,h//2);R=half(h//2,h)
            if len(L)>len(R):L,R=R,L
            index=defaultdict(list)
            for v,j in R:tick();index[v].append(j)
            hits=Counter()
            for target,c in targets.items():
                for v,i in L:
                    tick();key=tuple((a-b)%5 for a,b in zip(target,v))
                    for j in index.get(key,()):tick();hits[i+j]+=c
            row=tuple(sorted(hits.items()))
            if row!=expected:raise ArithmeticError("independent high-rank counts")
            out.append(((m,s,t),row))
    except Limit:return dict(status="UNKNOWN",classes=None)
    return dict(status="COMPLETE",classes=len(out),work=work,matched=sum(c for k,v in out for i,c in v))


def essential(C,k):
    """Remove redundant forbidden tuples with a forbidden proper subtuple."""
    raw=defaultdict(set)
    for (m,s,t),row in C:
        raw[m].update(decode(i,m.bit_count()) for i,c in row)
    E=[];keep={}
    for m in sorted(raw,key=lambda m:(m.bit_count(),m)):
        active=tuple(bits(m));sub=[(p,tuple(i for i,j in enumerate(active) if p>>j&1))
                                  for p in keep if p!=m and p&m==p]
        K=set()
        for v in sorted(raw[m]):
            if any(tuple(v[i] for i in ids) in keep[p] for p,ids in sub):continue
            K.add(v);E.append(tuple(51*j+p for j,p in zip(active,v)))
        if K:keep[m]=K
    return tuple(sorted(E,key=lambda e:(len(e),e))),tuple(sum(len(v) for m,v in raw.items() if m.bit_count()==h) for h in range(1,7))


def four_counts(E):
    """Exact counts for max allowed obstruction rank1..4 via bitset last axis.
    Each prefix tested once; final-axis forbidden values combined by OR.
    """
    prefix=[[] for _ in range(5)];last=[defaultdict(int) for _ in range(5)]
    for e in E:
        rank=len(e);p=tuple(v for v in e if v<153)
        if e[-1]>=153:last[rank][p]|=1<<(e[-1]-153)
        else:prefix[rank].append(p)
    # Precompute each prefix rank set, use the seven nonempty subtuples.
    pref=[set(v) for v in prefix];counts=[0]*4;first=None;witness=None
    full=(1<<51)-1
    for p,q,z in product(range(51),repeat=3):
        v=(p,51+q,102+z);subs=[tuple(v[j] for j in range(3) if m>>j&1) for m in range(8)]
        bad=0;dead=False
        for rank in range(1,5):
            if not dead:
                dead=any(s in pref[rank] for s in subs)
                if not dead:
                    old=bad
                    for s in subs:bad|=last[rank].get(s,0)
                    counts[rank-1]+=51-bad.bit_count()
                    if rank==4:
                        if first is None and bad!=full:first=(p,q,z,next(bits(full&~bad)))
                        if witness is None and bad!=old:witness=(p,q,z,next(bits(bad&~old)))
    return dict(counts=tuple(counts),first=first,essential_four_witness=witness)


def greedy_box(E,k,first):
    """A safe, not necessarily maximum, product reserve."""
    if first is None:return tuple(() for _ in range(k))
    A=(1<<(51*k))-1;em=tuple(sum(1<<v for v in e) for e in E)
    inc=[0]*(51*k)
    for i,e in enumerate(E):
        for v in e:inc[v]|=1<<i
    M=A;rest=(1<<len(E))-1
    def sizes(m):return tuple((m>>51*j&((1<<51)-1)).bit_count() for j in range(k))
    while rest:
        ns=sizes(M);cand=[v for v in bits(M) if ns[v//51]>1 and inc[v]&rest]
        if not cand:
            M=sum(1<<(51*j+p) for j,p in enumerate(first));break
        v=max(cand,key=lambda v:((inc[v]&rest).bit_count()*ns[v//51],-v))
        M^=1<<v;rest&=~inc[v]
    for v in bits(A&~M):
        z=M|1<<v
        if not any(em[i]&z==em[i] for i in bits(inc[v])):M=z
    if any(e&M==e for e in em):raise ArithmeticError("unsafe box")
    return tuple(tuple(bits(M>>51*j&((1<<51)-1))) for j in range(k))


def improve_box(E,k,initial,seeds=(),attempts=600):
    """Exact safe coordinate maximization, bounded heuristic perturbation.
    Each edge has at most one vertex in each owner group, so all feasible
    values in one group may be added simultaneously while others fixed.
    No optimality claim. All seeds must be safe (empty groups permitted).
    """
    if k!=4 or type(attempts) is not int or not 0<=attempts<=600 or len(seeds)>4:
        raise ValueError("box improvement envelope")
    G=tuple(((1<<51)-1)<<(51*j) for j in range(k))
    em=tuple(sorted(sum(1<<v for v in e) for e in E));inc=[[] for _ in G]
    for e in em:
        if e<=0 or e>>(51*k) or any((e&g).bit_count()>1 for g in G):
            raise ValueError("edge envelope")
        for j,g in enumerate(G):
            if e&g:inc[j].append((e&g,e&~g))
    def mask(D):
        if len(D)!=k or any(tuple(d)!=tuple(sorted(set(d))) or
                any(type(p) is not int or not 0<=p<51 for p in d) for d in D):
            raise ValueError("seed domains")
        m=sum(1<<(51*j+p) for j,d in enumerate(D) for p in d)
        if any(e&m==e for e in em):raise ValueError("unsafe seed")
        return m
    def volume(m):return prod((m&g).bit_count() for g in G)
    def sweep(m,order):
        for j in order:
            bad=0
            for v,e in inc[j]:
                if m&e==e:bad|=v
            m=(m&~G[j])|(G[j]&~bad)
        return m
    best=mask(initial);rng=random.Random(932)
    for m in (best,)+tuple(map(mask,seeds)):
        for order in permutations(range(k)):
            q=sweep(m,order)
            if volume(q)>volume(best):best=q
    current=best
    for it in range(attempts):
        if it%15==0:current=best
        m=current;j=rng.randrange(k);V=list(bits(m&G[j]))
        a=rng.randint(1,min(10,len(V))) if V else 0
        for v in rng.sample(V,a):m^=1<<v
        order=list(range(k));rng.shuffle(order);order.remove(j);order.append(j)
        m=sweep(m,order);rng.shuffle(order);m=sweep(m,order)
        if volume(m)>volume(best):best=m
        if volume(m)>=volume(current) or (volume(m)>0 and rng.random()<.2):current=m
    if any(e&best==e for e in em):raise ArithmeticError("unsafe improved box")
    return tuple(tuple(bits(best>>51*j&((1<<51)-1))) for j in range(k))


def sequential_samples(exe,dim,S,I,C,patterns):
    """Check all four successive complete spectra on certified prefixes.
    Each sample has an admissible first three values; its fourth may
    be forbidden (intentional essential-rank witness).
    """
    n=len(I);tables=defaultdict(Counter)
    for (m,s,t),row in C:tables[m,t].update(dict(row))
    samples=[]
    for ps in tuple(dict.fromkeys(tuple(p) for p in patterns)):
        if len(ps)!=4 or any(not 0<=p<51 for p in ps):raise ValueError("sample")
        rows=[];cost=0
        for j in range(4):
            q=spectrum(exe,dim,S[:n+j+1],I+ps[:j])
            if q["status"]!="COMPLETE":return dict(status="UNKNOWN",samples=None)
            expected=[]
            for p in range(51):
                v=[0,0];A=ps[:j]+(p,)
                for m in range(1,1<<(j+1)):
                    if not m>>j&1:continue
                    idx=encode(tuple(A[i] for i in bits(m)))
                    for t in (2,3):v[t-2]+=tables[m,t][idx]
                expected.append(tuple(v))
            if q["counts"]!=tuple(expected):raise ArithmeticError("sequential spectrum")
            if j<3 and ps[j] not in q["allowed"]:raise ArithmeticError("uncertified sample prefix")
            rows.append(q["counts"]);cost+=q["posting_visits"]+q["fibre_rows"]
        samples.append(dict(patterns=ps,counts=tuple(rows),work=cost))
    return dict(status="COMPLETE",samples=tuple(samples))


def qualify(cens,ver,work,dim,split,S,I,**caps):
    S,I,k=prepare(dim,split,S,I)
    old=verify_old(ver,work,dim,S[:len(I)],I)
    q=compile_sparse(cens,dim,split,S,I,**caps)
    if q["status"]!="COMPLETE":return q
    checked=audit_witnesses(dim,S,I,q["counts"],q["witnesses"])
    E,raw=essential(q["counts"],k)
    out=dict(q,qualification="EXACT_SPARSE_OBSTRUCTION",old=old,supports=S,assignment=I,
             dim=dim,split=split,source_sha256=digest(geo(S,dim)),anchors=k,
             witness_checks=checked,raw_by_rank=raw,essential_by_rank=tuple(sum(len(e)==h for e in E) for h in range(1,7)))
    if k==4:
        a=four_counts(E);D=greedy_box(E,k,a["first"])
        out.update(analysis=a,box=dict(domains=D,lower=prod(map(len,D)),upper=a["counts"][-1]))
    return out
