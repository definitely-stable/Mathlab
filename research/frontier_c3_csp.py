"""C3-CSP: exact degree-two circuits and bounded lazy restricted-domain search."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb

from frontier_c3_conflict_palette import palette
from gio_resilience import source_first_d6, source_first_bbo

P0=(3,2,2,2)
P1=(2,3,2,2)


def _supports(supports):
    S=tuple(tuple(s) for s in supports)
    if any(len(s)!=4 or len(set(s))!=4 or any(
            type(c) is not tuple or len(c)!=2 or c[0] not in (0,1)
            or type(c[1]) is not int or c[1]<0 for c in s)
           or tuple(c[0] for c in s)!=(0,0,1,1) for s in S):
        raise ValueError("four distinct ordered typed slots per owner required")
    if len(set(map(frozenset,S)))!=len(S):
        raise ValueError("distinct original column supports required")
    return S


def actual_supports(model,ids):
    ids=tuple(ids)
    if len(set(ids))!=len(ids) or any(type(i) is not int or not 0<=i<len(model["flags"]) for i in ids):
        raise ValueError("distinct original flag IDs required")
    return _supports(tuple(tuple((0,x) for x in sorted(model["f"][model["flags"][i][0]]))+
                           tuple((1,y) for y in sorted(model["g"][model["flags"][i][1]]))
                           for i in ids))


def _mag(a):
    return min(a,5-a)


def _neg(a):
    return int(a>2)


def magnitude_profiles():
    out=defaultdict(list)
    for p in palette():
        out[tuple(map(_mag,p))].append(p)
    return {k:tuple(v) for k,v in sorted(out.items())}


def _parity(n):
    return n.bit_count()&1


def _reduce(basis,mask,rhs):
    for p,(m,b) in sorted(basis.items(),reverse=True):
        if mask&(1<<p):
            mask^=m;rhs^=b
    return mask,rhs


def _add(basis,mask,rhs):
    m,b=_reduce(basis,mask,rhs)
    if not m:
        return None if b else dict(basis)
    out=dict(basis)
    out[m.bit_length()-1]=(m,b)
    return out


def _basis(rows):
    out={}
    for m,b in rows:
        out=_add(out,m,b)
        if out is None:
            return None
    return out


def cycle_program(supports):
    """Literal degree-two dual; rows act on raw slot sign bits."""
    S=_supports(supports)
    n=len(S)
    if n not in (4,6):
        raise ValueError("four or six owners required")
    fibres=defaultdict(list)
    for i,s in enumerate(S):
        for j,c in enumerate(s):
            fibres[c].append(4*i+j)
    if any(len(v)!=2 for v in fibres.values()):
        raise ValueError("not a degree-two coordinate set")
    pairs=tuple(tuple(v) for _,v in sorted(fibres.items()))
    adj=defaultdict(list)
    for a,b in pairs:
        i,j=a//4,b//4
        m=(1<<a)|(1<<b)
        adj[i].append((j,m));adj[j].append((i,m))
    potentials={}
    components=0
    for root in range(n):
        if root in potentials:
            continue
        components+=1
        potentials[root]=(0,0)
        queue=[root]
        for i in queue:
            m,b=potentials[i]
            for j,e in adj[i]:
                if j not in potentials:
                    potentials[j]=(m^e,b^1);queue.append(j)
    rows=[]
    for a,b in pairs:
        m1,z1=potentials[a//4];m2,z2=potentials[b//4]
        m=m1^m2^(1<<a)^(1<<b)
        z=z1^z2^1
        if m:
            rows.append((m,z))
        elif z:
            raise ArithmeticError("invalid forest")
    B=_basis(rows)
    if B is None or len(rows)!=n+components or len(B)!=len(rows):
        raise ArithmeticError("fundamental cycle rank failed")
    return dict(n=n,pairs=pairs,rows=tuple(rows),components=components)


def _patterns(patterns,n):
    P=tuple(tuple(p) for p in patterns)
    valid=set(palette())
    if len(P)!=n or any(p not in valid for p in P):
        raise ValueError("one valid checksum-four palette pattern per owner")
    return P


def collision(program,patterns):
    P=_patterns(patterns,program["n"])
    flat=tuple(a for p in P for a in p)
    if any(_mag(flat[a])!=_mag(flat[b]) for a,b in program["pairs"]):
        return False
    z=sum(_neg(a)<<i for i,a in enumerate(flat))
    return all(_parity(m&z)==b for m,b in program["rows"])


def _domains(domains,n):
    D=tuple(tuple(tuple(p) for p in d) for d in domains)
    if len(D)!=n:
        raise ValueError("one two-pattern domain per owner")
    for d in D:
        if len(d)!=2 or d[0]==d[1] or any(p not in palette() for p in d):
            raise ValueError("two distinct valid patterns required")
        if tuple(map(_mag,d[0]))!=tuple(map(_mag,d[1])):
            raise ValueError("two patterns must share fixed magnitudes")
    return D


def compile_flat(program,domains):
    """None is empty forbidden set; () is the whole forbidden cube."""
    n=program["n"]
    D=_domains(domains,n)
    flat=tuple(a for d in D for a in d[0])
    if any(_mag(flat[a])!=_mag(flat[b]) for a,b in program["pairs"]):
        return None
    base=sum(_neg(a)<<i for i,a in enumerate(flat))
    toggle=tuple(sum((_neg(a)^_neg(b))<<(4*i+j)
                     for j,(a,b) in enumerate(zip(d[0],d[1])))
                 for i,d in enumerate(D))
    rows=[]
    for m,b in program["rows"]:
        row=sum(_parity(m&t)<<i for i,t in enumerate(toggle))
        rows.append((row,b^_parity(m&base)))
    B=_basis(rows)
    return None if B is None else tuple(B[p] for p in sorted(B))


def magnitude_flat(program):
    """Only a sufficient mismatch gate: no claim of sign equivalence."""
    return tuple(((1<<a)|(1<<b),0) for a,b in program["pairs"])


def in_flat(flat,x):
    return flat is not None and all(_parity(m&x)==b for m,b in flat)


def flat_probability(flat):
    return Q(0) if flat is None else Q(1,2**len(flat))


def lift_flat(flat,positions):
    if flat is None:
        return None
    positions=tuple(positions)
    if len(set(positions))!=len(positions) or any(type(i) is not int or i<0 for i in positions):
        raise ValueError("distinct global bit positions required")
    out=[]
    for m,b in flat:
        if m>>len(positions):
            raise ValueError("local mask exceeds owner positions")
        out.append((sum(((m>>i)&1)<<p for i,p in enumerate(positions)),b))
    return tuple(out)


def solve_flats(n,flats,node_budget=10000):
    """Exact finite complement-of-affine-flats search, with explicit UNKNOWN."""
    if type(n) is not int or n<0 or type(node_budget) is not int or node_budget<1:
        raise ValueError("invalid bit dimension or search budget")
    F=[]
    for flat in flats:
        if flat is None:
            continue
        rows=tuple(flat)
        if any(type(m) is not int or not 0<=m<(1<<n) or type(b) is not int or b not in (0,1)
               for m,b in rows):
            raise ValueError("invalid affine row")
        B=_basis(rows)
        if B is not None:
            F.append(tuple(B[p] for p in sorted(B)))
    stack=[{}]
    nodes=0
    while stack and nodes<node_budget:
        B=stack.pop();nodes+=1
        chosen=None
        dead=False
        for flat in F:
            rows=[_reduce(B,m,b) for m,b in flat]
            if any(not m and b for m,b in rows):
                continue
            active=[(m,b) for m,b in rows if m]
            if not active:
                dead=True;break
            if chosen is None or len(active)<len(chosen):
                chosen=active
        if dead:
            continue
        if chosen is None:
            x=0
            for p,(m,b) in sorted(B.items()):
                x|=(b^_parity(m&x))<<p
            if any(in_flat(f,x) for f in F):
                raise ArithmeticError("invalid affine search witness")
            return dict(status="SAT",bits=x,nodes=nodes,rank=len(B))
        prefix=B
        children=[]
        for m,b in chosen:
            child=_add(prefix,m,b^1)
            if child is not None:
                if len(child)<=len(B):
                    raise ArithmeticError("nonprogressing branch")
                children.append(child)
            prefix=_add(prefix,m,b)
            if prefix is None:
                break
        stack.extend(reversed(children))
    return dict(status="UNKNOWN" if stack else "UNSAT",bits=None,nodes=nodes,rank=None)


def _sparse_sum(S,P,indices):
    c=Counter()
    for i in indices:
        for a,b in zip(S[i],P[i]):
            c[a]+=b
    return tuple((a,v%5) for a,v in sorted(c.items()) if v%5)


def trade_census(supports,patterns,max_subsets=100000,max_pairs=1000000):
    """Independent literal all disjoint 2v2 and 3v3 signs, or UNKNOWN."""
    S=_supports(supports)
    P=_patterns(patterns,len(S))
    if any(type(v) is not int or v<0 for v in (max_subsets,max_pairs)):
        raise ValueError("explicit nonnegative census budgets required")
    n=len(S)
    subsets=sum(comb(n,k) for k in (2,3) if n>=k)
    if subsets>max_subsets:
        return dict(status="UNKNOWN",reason="subset_budget",counts=None,witness=None)
    counts={}
    witness=None
    pairs=0
    for k in (2,3):
        groups=defaultdict(list)
        for a in combinations(range(n),k):
            groups[_sparse_sum(S,P,a)].append(a)
        counts[k]=0
        for group in groups.values():
            for a,b in combinations(group,2):
                pairs+=1
                if pairs>max_pairs:
                    return dict(status="UNKNOWN",reason="pair_budget",counts=None,witness=None)
                if set(a).isdisjoint(b):
                    counts[k]+=1
                    if witness is None:
                        witness=(a,b)
    return dict(status="COMPLETE",counts=counts,witness=witness,subsets=subsets,pairs=pairs)


def _degree_two(S):
    return all(n==2 for n in Counter(c for s in S for c in s).values())


def solve_trades(supports,domains,seed_sets=(),node_budget=10000,round_budget=100,
                 max_subsets=100000,max_pairs=1000000):
    """Complete finite in the two-pattern domain with unbounded budgets only."""
    S=_supports(supports)
    n=len(S)
    D=_domains(domains,n)
    if type(round_budget) is not int or round_budget<1 or type(node_budget) is not int or node_budget<1:
        raise ValueError("positive solver budgets required")
    flats=[]
    for e in seed_sets:
        e=tuple(e)
        if len(e) not in (4,6) or len(set(e))!=len(e) or any(type(i) is not int or not 0<=i<n for i in e):
            raise ValueError("valid degree-two local owner set required")
        f=compile_flat(cycle_program([S[i] for i in e]),[D[i] for i in e])
        if f is not None:
            flats.append(lift_flat(f,e))
    nodes=0
    lazy=Counter()
    for k in range(1,round_budget+1):
        if nodes>=node_budget:
            return dict(status="UNKNOWN",reason="node_budget",rounds=k-1,nodes=nodes,
                        lazy=dict(lazy),patterns=None,census=None)
        result=solve_flats(n,flats,node_budget-nodes)
        nodes+=result["nodes"]
        if result["status"]!="SAT":
            return dict(status=result["status"],reason="affine_search",rounds=k,nodes=nodes,
                        lazy=dict(lazy),patterns=None,census=None)
        x=result["bits"]
        P=tuple(d[(x>>i)&1] for i,d in enumerate(D))
        census=trade_census(S,P,max_subsets,max_pairs)
        if census["status"]!="COMPLETE":
            return dict(status="UNKNOWN",reason=census["reason"],rounds=k,nodes=nodes,
                        lazy=dict(lazy),patterns=None,census=census)
        if census["witness"] is None:
            return dict(status="SAT",reason="literal_verified",rounds=k,nodes=nodes,
                        lazy=dict(lazy),patterns=P,bits=x,census=census)
        a,b=census["witness"]
        e=tuple(sorted(a+b))
        sub=[S[i] for i in e]
        if _degree_two(sub):
            f=lift_flat(compile_flat(cycle_program(sub),[D[i] for i in e]),e)
            lazy["degree_two"]+=1
        else:
            f=tuple((1<<i,(x>>i)&1) for i in e)
            lazy["singleton_nogood"]+=1
        if not in_flat(f,x) or f in flats:
            raise ArithmeticError("literal witness not excluded by new constraint")
        flats.append(f)
    return dict(status="UNKNOWN",reason="round_budget",rounds=round_budget,nodes=nodes,
                lazy=dict(lazy),patterns=None,census=None)


def actual_csp(model,ids,domains=None,seed_motifs=True,**budgets):
    ids=tuple(ids)
    S=actual_supports(model,ids)
    pos={i:j for j,i in enumerate(ids)}
    A=set(ids)
    E=()
    if seed_motifs:
        d=source_first_d6(model,A);b=source_first_bbo(model,A)
        if set(d)&set(b):
            raise ArithmeticError("historical classes overlap")
        E=tuple(tuple(pos[i] for i in e) for e in sorted(set(d)|set(b)))
    if domains is None:
        domains=((P0,P1),)*len(ids)
    z=solve_trades(S,domains,E,**budgets)
    z["original_ids"]=ids
    z["seed_motifs"]=len(E)
    return z
