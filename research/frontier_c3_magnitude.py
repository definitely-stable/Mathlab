"""Global magnitude relaxation and exact arbitrary-binary finite comparators.

Original owner IDs are never replaced by physical coordinates. The parent
frontier_c3_csp remains the independent sparse oracle and affine search engine.
"""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb

from frontier_c3_conflict_palette import palette
from frontier_c3_csp import actual_supports, magnitude_profiles, solve_flats

MAGNITUDE_PAIR=((1,1,1,1),(2,2,2,3))
LINE_SWAP_PAIR=((1,1,3,4),(1,1,4,3))
ORDERS=(2,3)


class BudgetExceeded(RuntimeError):
    """No incomplete certificate is returned on enumeration overflow."""


def _integer(x,minimum=0):
    return type(x) is int and x>=minimum


def _pattern(p):
    p=tuple(p)
    if p not in palette():
        raise ValueError("invalid checksum-four palette pattern")
    return p


def magnitude(p):
    return tuple(int(v in (2,3)) for v in _pattern(p))


def mask_classes():
    z={tuple(a-1 for a in m):P for m,P in magnitude_profiles().items()}
    if len(z)!=16 or any(len(P)!=(1,4,3,3,4)[sum(m)] for m,P in z.items()):
        raise ArithmeticError("incorrect magnitude partition")
    return z


def _named(supports):
    out={}
    for i,s in supports.items():
        s=tuple(s)
        if (not _integer(i) or len(s)!=4 or any(type(c) is not tuple or len(c)!=2
                or type(c[0]) is not int or c[0] not in (0,1) or not _integer(c[1]) for c in s)
                or len(set(s))!=4 or tuple(c[0] for c in s)!=(0,0,1,1)):
            raise ValueError("named original owner with four distinct typed slots required")
        out[i]=s
    if len(set(map(frozenset,out.values())))!=len(out):
        raise ValueError("distinct original column supports required")
    return dict(sorted(out.items()))


def source_supports(model,available=None):
    ids=tuple(range(len(model["flags"]))) if available is None else tuple(available)
    S=actual_supports(model,ids)
    return _named(dict(zip(ids,S)))


def _assignment(S,values):
    if set(values)!=set(S):
        raise ValueError("one valid pattern per original owner required")
    return {i:_pattern(values[i]) for i in S}


def _domains(S,domains):
    if set(domains)!=set(S):
        raise ValueError("one binary domain per original owner required")
    out={}
    for i,d in domains.items():
        d=tuple(map(_pattern,d))
        if len(d)!=2 or d[0]==d[1]:
            raise ValueError("two distinct valid patterns required")
        out[i]=d
    return out


def binary_domains(supports,pair=MAGNITUDE_PAIR):
    S=_named(supports)
    return _domains(S,{i:pair for i in S})


def _event(event,V):
    a,b=tuple(tuple(x) for x in event)
    if len(a) not in ORDERS or len(a)!=len(b) or len(set(a+b))!=2*len(a) or not set(a+b)<=set(V):
        raise ValueError("balanced disjoint named 2v2 or 3v3 event required")
    return tuple(sorted((tuple(sorted(a)),tuple(sorted(b)))))


def _incidence(S,ids):
    occ=defaultdict(list)
    for i in ids:
        for j,c in enumerate(S[i]):
            occ[c].append((i,j))
    return occ


def _double_pairs(occ):
    return tuple(sorted(tuple(sorted(4*i+j for i,j in a)) for a in occ.values() if len(a)==2))


def candidate_census(supports,max_subsets=10_000_000,max_rows=200_000):
    """Complete bounded no-singleton census; reject rather than truncate."""
    S=_named(supports)
    if not _integer(max_subsets) or not _integer(max_rows):
        raise ValueError("nonnegative exact enumeration budgets required")
    V=tuple(S)
    searched=sum(comb(len(V),2*k) for k in ORDERS)
    if searched>max_subsets:
        raise BudgetExceeded("support subset budget exceeded")
    C={c:j for j,c in enumerate(sorted({c for s in S.values() for c in s}))}
    masks=[sum(1<<C[c] for c in S[i]) for i in V]
    rows=[]
    hist={4:Counter(),6:Counter()}
    path=[]
    for k in ORDERS:
        size=2*k
        def visit(start,all_bits,repeat):
            if len(path)==size:
                if all_bits!=repeat:
                    return
                ids=tuple(V[i] for i in path)
                occ=_incidence(S,ids)
                pairs=_double_pairs(occ)
                if any(len(a)<2 for a in occ.values()) or len(pairs)>2*size:
                    raise ArithmeticError("incorrect structural support filter")
                if len(rows)>=max_rows:
                    raise BudgetExceeded("no-singleton row budget exceeded")
                rows.append((ids,pairs))
                hist[size][len(pairs)]+=1
                return
            for i in range(start,len(V)-(size-len(path))+1):
                m=masks[i]
                path.append(i)
                visit(i+1,all_bits|m,repeat|(all_bits&m))
                path.pop()
        visit(0,0,0)
    return dict(rows=tuple(rows),hist={k:dict(sorted(v.items())) for k,v in hist.items()},
                searched=searched,owners=V)


def magnitude_plan(supports,census):
    """Exact conditional expectation on supplied structural rows only."""
    S=_named(supports)
    if tuple(S)!=census["owners"]:
        raise ValueError("census owner universe mismatch")
    rows=tuple(census["rows"])
    seen=set()
    vs=set(S)
    index=defaultdict(list)
    units=[]
    for j,(ids,pairs) in enumerate(rows):
        if len(ids) not in (4,6) or ids!=tuple(sorted(set(ids))) or not set(ids)<=vs or ids in seen:
            raise ValueError("invalid original support census row")
        seen.add(ids)
        occ=_incidence(S,ids)
        if any(len(a)<2 for a in occ.values()) or pairs!=_double_pairs(occ):
            raise ValueError("invalid double-incidence ledger")
        c=comb(len(ids),len(ids)//2)//2
        units.append(c*(1<<(12-len(pairs))))
        for a,b in pairs:
            index[a].append((j,b));index[b].append((j,a))
    before=Q(sum(units),4096)
    bits={}
    for v in (4*i+j for i in S for j in range(4)):
        z=[0,0]
        for j,w in index[v]:
            if w in bits:
                z[bits[w]]+=units[j]
        b=int(z[1]<z[0])
        bits[v]=b
        for j,w in index[v]:
            if w in bits:
                units[j]=2*units[j] if b==bits[w] else 0
    hist=Counter()
    unresolved=[]
    for j,(ids,pairs) in enumerate(rows):
        yes=all(bits[a]==bits[b] for a,b in pairs)
        c=comb(len(ids),len(ids)//2)//2
        if units[j]!=4096*c*int(yes):
            raise ArithmeticError("magnitude conditional-expectation ledger failed")
        if yes:
            hist[len(ids)]+=1;unresolved.append(ids)
    after=Q(sum(units),4096)
    if after>before:
        raise ArithmeticError("magnitude objective increased")
    masks={i:tuple(bits[4*i+j] for j in range(4)) for i in S}
    P=mask_classes()
    return dict(masks=masks,assignment={i:P[m][0] for i,m in masks.items()},
                initial_upper=before,final_upper=after,
                unresolved=tuple(unresolved),unresolved_counts={k:hist[k] for k in (4,6)},
                scope="SUPPLIED_CENSUS_ONLY")


def _dense_indices(S):
    C={c:j for j,c in enumerate(sorted({c for s in S.values() for c in s}))}
    return {i:tuple(C[c] for c in s) for i,s in S.items()},len(C)


def _sum_key(S,dim,ids,patterns):
    z=[0]*dim
    for i,p in zip(ids,patterns):
        for c,v in zip(S[i],p):
            z[c]=(z[c]+v)%5
    return tuple(z)


def actual_trades(supports,assignment,max_subsets=500_000,max_pairs=2_000_000):
    """Dense GF5 equal-sum audit with literal original signed-event keys."""
    S=_named(supports)
    x=_assignment(S,assignment)
    if not _integer(max_subsets) or not _integer(max_pairs):
        raise ValueError("nonnegative audit budgets required")
    if sum(comb(len(S),k) for k in ORDERS)>max_subsets:
        raise BudgetExceeded("actual subset budget exceeded")
    D,dim=_dense_indices(S)
    out={}
    comp=0
    for k in ORDERS:
        buckets=defaultdict(list)
        for ids in combinations(S,k):
            buckets[_sum_key(D,dim,ids,tuple(x[i] for i in ids))].append(ids)
        events=[]
        for group in buckets.values():
            for a,b in combinations(group,2):
                comp+=1
                if comp>max_pairs:
                    raise BudgetExceeded("actual equal-sum join budget exceeded")
                if set(a).isdisjoint(b):
                    events.append(tuple(sorted((a,b))))
        out[k]=tuple(sorted(events))
        if len(set(out[k]))!=len(out[k]):
            raise ArithmeticError("duplicate actual signed trade")
    return out


def sign_repair(supports,assignment,max_trials=64):
    """Strict first-improvement within fixed masks; no UNSAT/optimum claim."""
    S=_named(supports)
    if not _integer(max_trials):
        raise ValueError("nonnegative exact repair budget required")
    x=_assignment(S,assignment)
    masks={i:magnitude(p) for i,p in x.items()}
    domains=mask_classes()
    initial=actual_trades(S,x)
    current=initial
    history=[]
    tried=0
    while sum(map(len,current.values())) and tried<max_trials:
        involved=sorted({i for E in current.values() for a,b in E for i in a+b})
        improved=False
        for i in involved:
            if improved or tried>=max_trials:
                break
            prev=x[i]
            for p in domains[masks[i]]:
                if p==prev:
                    continue
                if tried>=max_trials:
                    break
                tried+=1
                y=dict(x);y[i]=p
                T=actual_trades(S,y)
                if sum(map(len,T.values()))<sum(map(len,current.values())):
                    history.append((i,prev,p))
                    x,current=y,T;improved=True
                    break
        if not improved:
            break
    if any(magnitude(x[i])!=masks[i] for i in S):
        raise ArithmeticError("sign repair changed magnitude mask")
    return dict(assignment=x,before=initial,after=current,changes=tuple(history),trials=tried,
                status="ZERO_TRADES" if not any(current.values()) else "NOT_SOLVED")


def affine_event(supports,domains,event):
    """Exact FIXED-sign rank with arbitrary binary pattern pairs on degree two."""
    S=_named(supports)
    D=_domains(S,domains)
    a,b=_event(event,S)
    V=tuple(sorted(a+b))
    pos={i:j for j,i in enumerate(V)}
    plus=set(a)
    occ=_incidence(S,V)
    fail=dict(status="UNSAT",rank=None,count=0,probability=Q(0))
    if any(len(z)==1 for z in occ.values()):
        return fail
    if any(len(z)!=2 for z in occ.values()):
        return dict(status="NON_DOUBLE",rank=None,count=None,probability=None)
    equations=[]
    for (i,u),(j,v) in occ.values():
        si=1 if i in plus else -1
        sj=1 if j in plus else -1
        allowed=[(x,y) for x,y in product(range(2),repeat=2)
                 if (si*D[i][x][u]+sj*D[j][y][v])%5==0]
        I,J=1<<pos[i],1<<pos[j]
        if not allowed:
            return fail
        if len(allowed)==1:
            x,y=allowed[0];equations.extend(((I,x),(J,y)))
        elif len(allowed)==2:
            (x,y),(xx,yy)=allowed
            if x==xx:
                equations.append((I,x))
            elif y==yy:
                equations.append((J,y))
            else:
                equations.append((I|J,x^y))
        elif len(allowed)!=4:
            raise ArithmeticError("double coordinate relation not affine")
    basis={}
    for row,rhs in equations:
        while row:
            bit=row.bit_length()-1
            if bit not in basis:
                basis[bit]=(row,rhs)
                break
            other,value=basis[bit]
            row^=other;rhs^=value
        if not row and rhs:
            return fail
    rank=len(basis)
    return dict(status="SAT",rank=rank,count=1<<(len(V)-rank),probability=Q(1,1<<rank))


def compile_binary(supports,domains,max_partials=200_000,max_pairs=2_000_000,max_cubes=500_000):
    """Complete forbidden cubes across ALL occupancy types in binary domains."""
    S=_named(supports)
    D=_domains(S,domains)
    if any(not _integer(x) for x in (max_partials,max_pairs,max_cubes)):
        raise ValueError("nonnegative enumeration budgets required")
    partials=sum(comb(len(S),k)*2**k for k in ORDERS)
    if partials>max_partials:
        raise BudgetExceeded("binary partial-sum budget exceeded")
    C,dim=_dense_indices(S)
    out={};n=0;comp=0
    for k in ORDERS:
        buckets=defaultdict(list)
        for ids in combinations(S,k):
            for bits in product(range(2),repeat=k):
                P=tuple(D[i][b] for i,b in zip(ids,bits))
                buckets[_sum_key(C,dim,ids,P)].append((ids,bits))
        events=defaultdict(set)
        for group in buckets.values():
            for (a,ba),(b,bb) in combinations(group,2):
                comp+=1
                if comp>max_pairs:
                    raise BudgetExceeded("binary equal-sum join budget exceeded")
                if not set(a).isdisjoint(b):
                    continue
                E=tuple(sorted((a,b)))
                z=dict(zip(a+b,ba+bb))
                cube=tuple(z[i] for i in sorted(z))
                if cube in events[E]:
                    raise ArithmeticError("duplicate forbidden event cube")
                n+=1
                if n>max_cubes:
                    raise BudgetExceeded("binary forbidden cube budget exceeded")
                events[E].add(cube)
        out[k]={E:tuple(sorted(c)) for E,c in sorted(events.items())}
    return dict(owners=tuple(S),events=out,partials=partials,comparisons=comp,
                cubes={k:sum(map(len,out[k].values())) for k in ORDERS})


def _compiled_rows(compiled):
    V=tuple(compiled["owners"])
    if len(set(V))!=len(V) or any(not _integer(i) for i in V) or set(compiled["events"])!=set(ORDERS):
        raise ValueError("invalid binary original universe")
    vs=set(V)
    out=[]
    for k,events in compiled["events"].items():
        for E,cubes in events.items():
            a,b=_event(E,vs)
            if (a,b)!=E or len(a)!=k:
                raise ValueError("invalid signed event key")
            ids=tuple(sorted(a+b))
            seen=set()
            for row in cubes:
                row=tuple(row)
                if len(row)!=2*k or any(type(x) is not int or x not in (0,1) for x in row) or row in seen:
                    raise ValueError("invalid binary event cube")
                seen.add(row);out.append((k,E,tuple(zip(ids,row))))
    return tuple(sorted(V)),tuple(out)


def binary_derandomize(compiled,weights=None):
    V,rows=_compiled_rows(compiled)
    weights={2:1,3:1} if weights is None else dict(weights)
    if set(weights)!=set(ORDERS) or any(not _integer(x,1) for x in weights.values()):
        raise ValueError("positive integer weight for both orders required")
    index=defaultdict(list)
    units=[]
    initial=Counter()
    for j,(k,E,row) in enumerate(rows):
        initial[k]+=Q(1,1<<(2*k))
        units.append(weights[k]*(1<<(6-2*k)))
        for i,b in row:
            index[i].append((j,b))
    before=Q(sum(units),64)
    x={}
    for i in V:
        z=[0,0]
        for j,b in index[i]:
            z[b]+=units[j]
        x[i]=int(z[1]<z[0])
        for j,b in index[i]:
            units[j]=2*units[j] if x[i]==b else 0
    actual=Counter()
    for j,(k,E,row) in enumerate(rows):
        bad=all(x[i]==b for i,b in row)
        if units[j]!=64*weights[k]*int(bad):
            raise ArithmeticError("binary conditional-expectation ledger failed")
        actual[k]+=int(bad)
    after=sum(weights[k]*actual[k] for k in ORDERS)
    if after>before:
        raise ArithmeticError("binary expectation increased")
    return dict(bits=x,initial={k:initial[k] for k in ORDERS},
                actual={k:actual[k] for k in ORDERS},weighted_initial=before,weighted_final=after)


def binary_sat(compiled,node_budget=10000):
    """Reuse #873 exact affine avoidance search; UNKNOWN is not UNSAT."""
    V,rows=_compiled_rows(compiled)
    pos={i:j for j,i in enumerate(V)}
    F=tuple(sorted({tuple((1<<pos[i],b) for i,b in row) for _,_,row in rows}))
    z=solve_flats(len(V),F,node_budget=node_budget)
    if z["status"]=="SAT":
        x={i:(z["bits"]>>j)&1 for j,i in enumerate(V)}
        if any(all(x[i]==b for i,b in row) for _,_,row in rows):
            raise ArithmeticError("SAT witness violates compiled cube")
        return dict(z,bits=x)
    return z
