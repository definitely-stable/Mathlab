"""Real multi-owner reserve growth and exact conditional pair optimization.

All upper certificates come from #933; local optimization is only a
lower-bound proposal. No dense assignment tensor for k>=5.
"""
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import combinations
from math import prod
import json
import random

from frontier_c3_generalized_product_certificate import (
    FULL,bits,domain_mask,domains,graph,groups,mask,sizes,validate)
from frontier_c3_multi_anchor_reserve import rectangle
from frontier_c3_forbidden_spectrum import spectrum
from frontier_c3_three_anchor_obstruction import encode

MAX_PAIR_CALLS=60
MAX_PAIR_WORK=200_000
MAX_SWEEPS=160


def digest(obj):
    return sha256(json.dumps(obj,separators=(",",":"),sort_keys=True).encode()).hexdigest()


def safe(A,em,M):
    return not M&~A and not any(e&M==e for e in em)


def conditional_matrix(D,E,current,i,j):
    """All allowed pairs of values conditional on entire other domains.

    An edge with all external vertices present either forbids a
    single value or a pair. A purely external edge is impossible
    for a safe incumbent. Empty external domains are allowed.
    """
    A,em=validate(D,E);k=len(D);G=groups(k);M=domain_mask(current)
    if len(current)!=k or not safe(A,em,M) or not 0<=i<j<k:
        raise ValueError("conditional incumbent/scope")
    return _matrix(A,em,M,G,i,j)


def _matrix(A,em,M,G,i,j):
    U=G[i]|G[j];L=A&G[i];R=A&G[j];B=[]
    for e in em:
        ext=e&~U
        if M&ext!=ext:continue
        f=e&U
        if not f:raise ArithmeticError("unsafe external domains")
        if f.bit_count()==1:
            L&=~f;R&=~f
        else:B.append(f)
    right=R>>(51*j);rows=[right if L>>(51*i+p)&1 else 0 for p in range(51)]
    for e in B:
        p=(e&G[i]).bit_length()-1-51*i;q=(e&G[j]).bit_length()-1-51*j
        rows[p]&=~(1<<q)
    return tuple(rows)


def extend(D,E,prior):
    """Largest new last domain with every earlier domain held fixed."""
    A,em=validate(D,E);k=len(D)
    if len(prior)!=k-1:raise ValueError("prior length")
    M=domain_mask(tuple(prior)+((),))
    if not safe(A,em,M):raise ValueError("unsafe prior")
    G=groups(k)[-1];bad=0
    for e in em:
        if e&G and M&(e&~G)==e&~G:bad|=e&G
    out=domains(M|(A&G&~bad),k)
    if not safe(A,em,domain_mask(out)):raise ArithmeticError("extension")
    return out


def extension_receipt(D,E,prior):
    """Explain every new value, including exact blocking-edge counts.

    Each individually allowed value with a blocker has one literal
    essential edge wholly contained in the old box plus that value.
    All blocking edges are counted by rank. No optimal repair claim.
    """
    q=extend(D,E,prior);k=len(D);M=domain_mask(tuple(prior)+((),))
    blocked=[];allowed=[]
    for p in D[-1]:
        v=51*(k-1)+p
        es=tuple(e for e in E if v in e and all(M>>j&1 for j in e if j!=v))
        if es:blocked.append((p,tuple(sum(len(e)==h for e in es) for h in range(2,7)),es[0]))
        else:allowed.append(p)
    if tuple(allowed)!=q[-1]:raise ArithmeticError("extension receipt")
    return dict(allowed=tuple(allowed),unary_forbidden=tuple(p for p in range(51) if p not in D[-1]),
                blocked=tuple(blocked),blockers=sum(sum(a) for p,a,e in blocked))


def first_tuple(D,E,cap=100_000):
    """Bounded literal backtracking for one admissible assignment."""
    if type(cap) is not int or not 0<=cap<=100_000:raise ValueError("first tuple cap")
    A,em=validate(D,E);k=len(D);work=0;by=[[] for _ in D]
    for e in em:by[(e.bit_length()-1)//51].append(e)
    class Stop(Exception):pass
    def visit(j,M):
        nonlocal work
        if j==k:return M
        for p in D[j]:
            if work==cap:raise Stop()
            work+=1;z=M|1<<(51*j+p)
            if any(e&z==e for e in by[j]):continue
            q=visit(j+1,z)
            if q is not None:return q
        return None
    try:M=visit(0,0)
    except Stop:return dict(status="UNKNOWN",domains=None,work=work)
    return dict(status="COMPLETE",domains=None if M is None else domains(M,k),work=work)


def optimize(D,E,initial,*,attempts=120,pair_calls=MAX_PAIR_CALLS,pair_cap=MAX_PAIR_WORK):
    """One-coordinate exact sweeps, bounded perturbations, exact pair solves.

    Each successful pair solve maximizes the pair area holding all
    other domains fixed. UNKNOWN never changes the incumbent. Only
    strictly improving pairs are accepted. Receipts make every
    proposal replayable; no global optimality claim.
    """
    if any(type(x) is not int or not 0<=x<=cap for x,cap in zip(
            (attempts,pair_calls,pair_cap),(MAX_SWEEPS,MAX_PAIR_CALLS,MAX_PAIR_WORK))):
        raise ValueError("optimization cap")
    A,em=validate(D,E);k=len(D);G=groups(k);M=domain_mask(initial)
    if len(initial)!=k or not safe(A,em,M):raise ValueError("unsafe seed")
    def vol(m):return prod(sizes(m,k))
    inc=[[] for _ in D]
    for e in em:
        for j,g in enumerate(G):
            if e&g:inc[j].append((e&g,e&~g))
    def sweep(m,order):
        for j in order:
            bad=0
            for v,e in inc[j]:
                if m&e==e:bad|=v
            m=(m&~G[j])|(A&G[j]&~bad)
        if not safe(A,em,m):raise ArithmeticError("sweep")
        return m
    initial_volume=vol(M);first=first_tuple(D,E)
    if not initial_volume:
        if first["status"]!="COMPLETE" or first["domains"] is None:
            return dict(status="UNKNOWN",domains=None)
        M=domain_mask(first["domains"])
    rng=random.Random(934+k);order=list(range(k));best=M
    for o in (order,order[::-1]):
        m=sweep(M,o)
        if vol(m)>vol(best):best=m
    cur=best
    for t in range(attempts):
        if t%12==0:cur=best
        m=cur;j=rng.randrange(k);V=list(bits(m&G[j]))
        for v in rng.sample(V,rng.randint(1,min(10,len(V))) if V else 0):m^=1<<v
        rng.shuffle(order);order.remove(j);order.append(j);m=sweep(m,order)
        rng.shuffle(order);m=sweep(m,order)
        if vol(m)>vol(best):best=m
        if vol(m)>=vol(cur) or (vol(m)>0 and rng.random()<.2):cur=m
    coordinate_volume=vol(best);pair_seed=domains(best,k);receipts=[]
    pairs=tuple(combinations(range(k),2))
    while len(receipts)<pair_calls:
        change=False
        for i,j in pairs:
            if len(receipts)==pair_calls:break
            before=vol(best);rows=_matrix(A,em,best,G,i,j)
            q=rectangle(rows,cap=pair_cap)
            rec=dict(pair=(i,j),matrix_sha256=digest(rows),before=before,
                     status=q["status"],after=before,area=q["area"])
            if q["status"]=="COMPLETE":
                area=q["area"];old=sizes(best,k)
                if area<old[i]*old[j]:raise ArithmeticError("pair optimum below incumbent")
                rec.update(work=q["work"],states=q["states"],left=q["left"],right=q["right"])
                if area>old[i]*old[j]:
                    m=(best&~(G[i]|G[j]))|mask(51*i+p for p in q["left"])|mask(51*j+p for p in q["right"])
                    if not safe(A,em,m) or vol(m)<=before:raise ArithmeticError("pair proposal")
                    best=m;change=True;rec["after"]=vol(best)
            receipts.append(rec)
        if not change:break
    return dict(status="COMPLETE",domains=domains(best,k),lower=vol(best),
                initial=initial_volume,coordinate=coordinate_volume,
                pair_seed=pair_seed,attempts=attempts,pair_cap=pair_cap,
                pair_calls=pair_calls,receipts=tuple(receipts),first_work=first["work"])


def audit_pairs(D,E,q):
    """Reconstruct each conditional matrix and replay exact rectangle DP.
    This checks conditional optima, not global optimality.
    """
    A,em=validate(D,E);k=len(D);G=groups(k);M=domain_mask(q["pair_seed"])
    if not safe(A,em,M) or prod(sizes(M,k))!=q["coordinate"]:raise ArithmeticError("pair seed")
    if len(q["receipts"])>q["pair_calls"] or q["pair_calls"]>MAX_PAIR_CALLS:
        raise ArithmeticError("pair receipt cap")
    complete=improved=unknown=work=0
    for rec in q["receipts"]:
        i,j=rec["pair"];rows=conditional_matrix(D,E,domains(M,k),i,j)
        if digest(rows)!=rec["matrix_sha256"] or prod(sizes(M,k))!=rec["before"]:
            raise ArithmeticError("pair receipt identity")
        z=rectangle(rows,cap=q["pair_cap"])
        if z["status"]!=rec["status"] or z["area"]!=rec["area"]:raise ArithmeticError("pair status")
        if z["status"]=="COMPLETE":
            complete+=1;work+=z["work"]
            if (z["work"]!=rec["work"] or z["states"]!=rec["states"] or
                    z["left"]!=tuple(rec["left"]) or z["right"]!=tuple(rec["right"])):
                raise ArithmeticError("pair optimum")
            N=sizes(M,k)
            if z["area"]>N[i]*N[j]:
                M=(M&~(G[i]|G[j]))|mask(51*i+p for p in z["left"])|mask(51*j+p for p in z["right"])
                improved+=1
        else:unknown+=1
        if not safe(A,em,M) or prod(sizes(M,k))!=rec["after"]:raise ArithmeticError("pair after")
    if domains(M,k)!=tuple(map(tuple,q["domains"])) or prod(sizes(M,k))!=q["lower"]:
        raise ArithmeticError("final pair receipt")
    return dict(complete=complete,unknown=unknown,improved=improved,work=work)


def spectrum_samples(exe,dim,S,I,C,samples):
    """Independent sequential exact spectra; stop at intentional final collision."""
    n=len(I);k=len(S)-n;T=defaultdict(Counter)
    for (m,s,t),row in C:T[m,t].update(dict(row))
    out=[]
    for ps in tuple(dict.fromkeys(map(tuple,samples))):
        if len(ps)!=k or any(type(p) is not int or not 0<=p<51 for p in ps):
            raise ValueError("spectrum sample")
        counts=[];work=0
        for j in range(k):
            q=spectrum(exe,dim,S[:n+j+1],I+ps[:j])
            if q["status"]!="COMPLETE":return dict(status="UNKNOWN",samples=None)
            expected=[]
            for p in range(51):
                V=ps[:j]+(p,);r=[0,0]
                for m in range(1,1<<(j+1)):
                    if m>>j&1:
                        idx=encode(tuple(V[i] for i in bits(m)))
                        for t in (2,3):r[t-2]+=T[m,t][idx]
                expected.append(tuple(r))
            if tuple(expected)!=q["counts"] or (j<k-1 and ps[j] not in q["allowed"]):
                raise ArithmeticError("sequential differential")
            counts.append(q["counts"]);work+=q["posting_visits"]+q["fibre_rows"]
        out.append(dict(patterns=ps,counts=tuple(counts),work=work))
    return dict(status="COMPLETE",samples=tuple(out))
