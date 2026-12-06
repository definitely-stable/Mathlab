"""C3-cross-block: exact five-wise repair certificates, not a dense solver."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb

from frontier_c3_conflict_palette import palette, dual_edges, signs, bad_assignment

DEN=50**6
D6_TOTAL=54162
BBO_TOTAL=53838


def _index_row(row):
    z=tuple(row)
    if len(z)!=6 or any(type(i) is not int or not 0<=i<51 for i in z):
        raise ValueError("six palette indices in 0..50 required")
    return z


def _rows(rows):
    z=tuple(_index_row(row) for row in rows)
    if len(set(z))!=len(z):
        raise ValueError("distinct forbidden tuples required")
    return z


def checked_dual(supports):
    edges=dual_edges(supports)
    mult=Counter(tuple(sorted((i,j))) for (i,_),(j,_) in edges)
    degree=Counter(v for (i,_),(j,_) in edges for v in (i,j))
    if max(mult.values())>2 or degree!=Counter({i:4 for i in range(6)}):
        raise ValueError("4-regular owner dual with multiplicity <=2 required")
    for omit in range(6):
        alive=set(range(6))-{omit}
        reach={min(alive)}
        for _ in range(4):
            for i,j in mult:
                if i in alive and j in alive and (i in reach or j in reach):
                    reach.update((i,j))
        if reach!=alive:
            raise ArithmeticError("single-vertex deletion disconnected owner dual")
    return edges


def fibre_certificate():
    n={1:6,2:10*comb(6,2)*4,6:10*4**7}
    n.update({d:10*comb(6,d)*4**d for d in (3,4,5)})
    R=sum((Q(c,50**d) for d,c in n.items()),Q(0))
    if not 0<R<Q(1,2):
        raise ArithmeticError("uniform repair positivity failed")
    return dict(distance_upper=dict(sorted(n.items())),R=R,
                coefficient_upper=1/(1-R),
                density_lower=(1-2*R)/(1-R),
                density_upper=1/(1-R))


def forbidden_rows(supports):
    """Enumerate all forbidden tuples, not a random sample."""
    edges=checked_dual(supports)
    endpoints=[(a[0],b[0]) for a,b in edges]
    adj=defaultdict(list)
    for k,(i,j) in enumerate(endpoints):
        adj[i].append((j,k));adj[j].append((i,k))
    order=[0]
    parent={}
    seen={0}
    tree=set()
    for i in order:
        for j,k in adj[i]:
            if j not in seen:
                seen.add(j);order.append(j);parent[j]=(i,k);tree.add(k)
    if len(order)!=6 or len(tree)!=5:
        raise ArithmeticError("invalid spanning tree")
    chords=[k for k in range(12) if k not in tree]
    lookup={p:i for i,p in enumerate(palette())}
    counts=[]
    out=set()
    for sig in signs():
        count=0
        for free in product(range(1,5),repeat=7):
            rem=[4*s for s in sig]
            currents=[0]*12
            for k,z in zip(chords,free):
                i,j=endpoints[k]
                currents[k]=z;rem[i]-=z;rem[j]+=z
            for v in reversed(order[1:]):
                par,k=parent[v]
                z=rem[v]%5
                if not z:
                    break
                currents[k]=z if endpoints[k][0]==v else -z%5
                rem[par]+=rem[v]
            else:
                if rem[0]%5:
                    raise ArithmeticError("unbalanced root demand")
                p=[[0]*4 for _ in range(6)]
                for k,((i,a),(j,b)) in enumerate(edges):
                    p[i][a]=sig[i]*currents[k]%5
                    p[j][b]=-sig[j]*currents[k]%5
                row=tuple(lookup[tuple(c)] for c in p)
                if row in out:
                    raise ArithmeticError("forbidden sign/currents not unique")
                out.add(row);count+=1
        counts.append(count)
    if len(out)!=sum(counts) or max(counts)>4**7:
        raise ArithmeticError("forbidden census bound failed")
    return dict(rows=tuple(sorted(out)),sign_counts=tuple(counts),total=len(out))


def kernel_numerator(a,b):
    a,b=_index_row(a),_index_row(b)
    d=sum(x!=y for x,y in zip(a,b))
    return (-1)**d*50**(6-d)


def kernel_matvec(rows,weights,queries=None):
    """D times exact kernel product, streamed projection tables."""
    rows=_rows(rows)
    weights=tuple(weights)
    if len(weights)!=len(rows) or any(type(w) is not int for w in weights):
        raise ValueError("integer numerator per forbidden tuple required")
    queries=rows if queries is None else tuple(_index_row(x) for x in queries)
    out=[0]*len(queries)
    for k in range(7):
        factor=51**k*(-1)**(6-k)
        for S in combinations(range(6),k):
            lookup=defaultdict(int)
            for row,w in zip(rows,weights):
                lookup[tuple(row[i] for i in S)]+=w
            for i,x in enumerate(queries):
                out[i]+=factor*lookup.get(tuple(x[j] for j in S),0)
    return tuple(out)


def repair_iterate(rows,steps=0):
    """Finite exact approximant to M^{-1}1; not a repaired distribution yet."""
    rows=_rows(rows)
    if type(steps) is not int or steps<0:
        raise ValueError("nonnegative iteration count required")
    weights=(1,)*len(rows)
    den=1
    for _ in range(steps):
        H=kernel_matvec(rows,weights)
        weights=tuple(DEN*den+DEN*w-h for w,h in zip(weights,H))
        den*=DEN
    R=fibre_certificate()["R"]
    return dict(rows=rows,weights=weights,denominator=den,steps=steps,
                coefficient_error=R**(steps+1)/(1-R))


def density_interval(state,x):
    """Conditional certificate for a COMPLETE forbidden census of checked_dual.

    State must be the exact output of repair_iterate on that census.
    For arbitrary supplied rows the uniform fibre proof need not apply.
    """
    x=_index_row(x)
    rows=state["rows"]
    if x in rows:
        return (Q(0),Q(0))
    weights=state["weights"]
    v=1-Q(sum(w*kernel_numerator(x,b) for b,w in zip(rows,weights)),
          DEN*state["denominator"])
    cert=fibre_certificate()
    err=cert["R"]*state["coefficient_error"]
    lo=max(cert["density_lower"],v-err)
    hi=min(cert["density_upper"],v+err)
    if lo>hi:
        raise ArithmeticError("inconsistent conditional density interval")
    return lo,hi


def block_profile(owners,blocks):
    """Exact proper-marginal transfer for distinct named 2v2/3v3 owners."""
    owners=tuple(owners)
    if len(owners) not in (4,6) or any(type(i) is not int or i<0 for i in owners) or len(set(owners))!=len(owners):
        raise ValueError("four or six distinct original owner IDs required")
    U=set(owners)
    used=set()
    parts=[]
    full=False
    for block in blocks:
        b=tuple(block)
        B=set(b)
        if len(b)!=6 or len(B)!=6 or any(type(i) is not int or i<0 for i in b) or used&B:
            raise ValueError("disjoint six-owner blocks required")
        used.update(B)
        size=len(U&B)
        if size:
            parts.append(size)
        full|=size==6
    parts.extend([1]*len(U-used))
    return dict(profile=tuple(sorted(parts,reverse=True)),
                iid_joint=not full,internal_3v3_suppressed=full)


def risk_ledger(n_d6,n_bbo,N=None,R2_iid=None,R3_iid=None):
    if any(type(x) is not int or x<0 for x in (n_d6,n_bbo)):
        raise ValueError("nonnegative block counts required")
    n=n_d6+n_bbo
    if N is not None and (type(N) is not int or N<6*n):
        raise ValueError("disjoint block count exceeds original universe")
    decrease=Q(D6_TOTAL*n_d6+BBO_TOTAL*n_bbo,51**6)
    if R2_iid is not None and (type(R2_iid) not in (int,Q) or R2_iid<0):
        raise ValueError("nonnegative exact R2 required")
    if R3_iid is not None and (type(R3_iid) not in (int,Q) or R3_iid<decrease):
        raise ValueError("exact iid R3 must include selected blocks")
    return dict(blocks=n,decrease=decrease,R2_repair=R2_iid,
                R3_repair=None if R3_iid is None else R3_iid-decrease,
                max_decrease=None if N is None else Q(D6_TOTAL*(N//6),51**6))
