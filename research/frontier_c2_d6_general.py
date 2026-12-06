"""Critical-density graph obstruction and literal D6 arc-book gate."""
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, product
from math import comb, perm

from frontier_c2_codegrees import max_codegrees
from frontier_c2_mixed import container_gate
from gio_resilience import source_first_d6
from hyp105_aa4_branch_a_integrated_referee import physical_d6, source_d6


def _integer(x,lo=0):
    return type(x) is int and x>=lo


def _edge(a,b):
    return tuple(sorted((a,b)))


def blowup_bundles(model,b):
    """Abstract graph only: these cloned edges are not physical GIO edges."""
    if not _integer(b,3):
        raise ValueError("fixed clone factor >=3 required")
    s,t=model["s"],model["t"]
    if s!=t:
        raise ValueError("equal-order base required")
    base=tuple(model["flags"])
    if len(set(base))!=len(base):
        raise ValueError("duplicate base edge")
    bundles={i:tuple(_edge((0,p,x),(1,l,y)) for x,y in product(range(b),repeat=2))
             for i,(p,l) in enumerate(base)}
    owner={e:i for i,edges in bundles.items() for e in edges}
    if len(owner)!=b*b*len(base):
        raise ArithmeticError("overlapping bundles")
    return dict(bundles=bundles,edge_bundle=owner,b=b,m0=len(base),
                n=2*b*len(model["f"]),m=len(owner),degree=b*(s+1))


def star_cycle_witnesses(model,b,deleted=()):
    """One concrete six-cycle per intact triple; edge-disjoint stars."""
    z=blowup_bundles(model,b)
    deleted=tuple(deleted)
    gone=set(deleted)
    if len(gone)!=len(deleted) or not gone<=set(z["edge_bundle"]):
        raise ValueError("distinct actual abstract blowup edges required")
    left=defaultdict(list)
    for p,l in model["flags"]:
        left[p].append(l)
    out={}
    intact={}
    for p,lines in sorted(left.items()):
        leaves=[l for l in sorted(lines)
                if all(_edge((0,p,i),(1,l,0)) not in gone for i in range(3))]
        intact[p]=len(leaves)
        for a,b0,c in combinations(leaves,3):
            cyc=((0,p,0),(1,a,0),(0,p,1),(1,b0,0),(0,p,2),(1,c,0))
            edges=tuple(sorted(_edge(u,v) for u,v in zip(cyc,cyc[1:]+cyc[:1])))
            if edges in out or set(edges)&gone or not set(edges)<=set(z["edge_bundle"]):
                raise ArithmeticError("invalid abstract cycle")
            out[edges]=cyc
    d=model["s"]+1
    v=len(left)
    lower=((v+1)//2)*comb(d//2,3) if len(gone)<=z["m0"]//4 else None
    if lower is not None and len(out)<lower:
        raise ArithmeticError("abstract robustness bound failed")
    return dict(cycles=out,intact=intact,lower=lower,deleted=len(gone))


def transversal_probability(bundle_size,retained):
    """Exact probability that independent one-per-bundle choices lie in C."""
    if not _integer(bundle_size,1):
        raise ValueError("positive bundle size required")
    keep=tuple(retained)
    if any(not _integer(x) or x>bundle_size for x in keep):
        raise ValueError("invalid retained bundle size")
    p=Q(1)
    for x in keep:
        p*=Q(x,bundle_size)
    omitted=sum(bundle_size-x for x in keep)
    return dict(probability=p,omitted=omitted,log_cover_lower=Q(omitted,bundle_size))


def bundle_obstruction(cycles,edge_bundle,b):
    """Repeated-bundle certificate for supplied distinct graph six-cycles."""
    if not _integer(b,3) or not edge_bundle:
        raise ValueError("nonempty abstract bundle graph required")
    sizes=Counter(edge_bundle.values())
    if set(sizes.values())!={b*b}:
        raise ValueError("incorrect bundle size")
    seen=set()
    counts=Counter()
    all_pairs=Counter()
    for row in cycles:
        cycle=tuple(sorted(row))
        if len(cycle)!=6 or len(set(cycle))!=6 or any(e not in edge_bundle for e in cycle) or cycle in seen:
            raise ValueError("distinct six-edge sets required")
        adj=defaultdict(set)
        for u,v in cycle:
            adj[u].add(v);adj[v].add(u)
        if len(adj)!=6 or any(len(nb)!=2 for nb in adj.values()):
            raise ValueError("not a simple six-cycle")
        live={next(iter(adj))}
        for _ in range(5):
            live|={v for u in live for v in adj[u]}
        if len(live)!=6:
            raise ValueError("disconnected edge set")
        seen.add(cycle)
        pairs=tuple((a,c) for a,c in combinations(cycle,2) if edge_bundle[a]==edge_bundle[c])
        if not pairs:
            raise ArithmeticError("cycle does not repeat a bundle")
        counts[pairs[0]]+=1
        all_pairs.update(pairs)
    h=len(seen)
    bound=Q(h,len(sizes)*comb(b*b,2))
    peak=max(counts.values(),default=0)
    local=Counter()
    for (a,c),n in all_pairs.items():
        local[a]=max(local[a],n)
        local[c]=max(local[c],n)
    if peak<bound or sum(local.values())<Q(2*h,b*b-1):
        raise ArithmeticError("bundle codegree obstruction failed")
    return dict(h=h,pair_lower=bound,assigned_pair_max=peak,
                local2_sum_lower=Q(2*h,b*b-1),local2_sum=sum(local.values()))


def _canonical_cycle_rows(model,available,motifs):
    A=tuple(available)
    if any(not _integer(i) or i>=len(model["flags"]) for i in A) or len(set(A))!=len(A):
        raise ValueError("invalid original available IDs")
    A=set(A)
    if motifs is None:
        motifs=source_first_d6(model,A)
        if motifs!=physical_d6(model,A):
            raise ArithmeticError("independent source/physical census mismatch")
    out={}
    for ids,cycle in motifs.items():
        ids=tuple(ids)
        if len(ids)!=6 or len(set(ids))!=6 or not set(ids)<=A or ids!=tuple(sorted(ids)):
            raise ValueError("invalid named D6 IDs")
        if source_d6(model,ids)!=tuple(cycle):
            raise ValueError("not the exact original D6 inverse")
        out[ids]=tuple(cycle)
    return out


def _cycle_arcs(cycle,l):
    for seq in (cycle,cycle[::-1]):
        loop=seq+seq
        for i in range(6):
            yield loop[i:i+l+1]


def arc_books(rows):
    books=defaultdict(set)
    for cycle in rows.values():
        for l in range(1,6):
            for path in _cycle_arcs(tuple(cycle),l):
                books[l,path[0],path[-1]].add(path)
    return {key:len(paths) for key,paths in books.items()}


def _compositions(n,g):
    if g==1:
        yield (n,)
    else:
        for i in range(1,n-g+2):
            for rest in _compositions(n-i,g-1):
                yield (i,)+rest


def gap_bounds(caps):
    if set(caps)!=set(range(1,6)) or caps[1]!=1 or any(not _integer(x,1) for x in caps.values()):
        raise ValueError("five positive integer arc caps, length one exactly one")
    out={6:1}
    for j in range(1,6):
        best=0
        for g in range(1,min(j,6-j)+1):
            for lengths in _compositions(6-j,g):
                z=1
                for l in lengths:
                    z*=caps[l]
                best=max(best,z)
        out[j]=perm(6,j)*4**j*best
    return dict(sorted(out.items()))


def scale_caps(r,K=1):
    if not _integer(r,1) or not _integer(K,1):
        raise ValueError("positive integer geometry scale and multiplier required")
    lo,hi=0,1
    while hi**5<=r*r:
        hi*=2
    while hi-lo>1:
        mid=(lo+hi)//2
        if mid**5<=r*r:
            lo=mid
        else:
            hi=mid
    return {l:1 if l==1 else K*lo**l for l in range(1,6)}


def arc_certificate(model,available,caps,motifs=None):
    """Frozen distinct arc books; no geometric tail assumption asserted."""
    upper=gap_bounds(caps)
    rows=_canonical_cycle_rows(model,available,motifs)
    books=arc_books(rows)
    bad={key for key,v in books.items() if v>caps[key[0]]}
    charge={l:0 for l in range(2,6)}
    for l,u,v in bad:
        if l==1:
            raise ArithmeticError("simple edge book exceeded one")
        charge[l]+=books[l,u,v]*books.get((6-l,u,v),0)
    dropped={l:set() for l in range(2,6)}
    for ids,cycle in rows.items():
        for l in range(2,6):
            if any((l,path[0],path[-1]) in bad for path in _cycle_arcs(cycle,l)):
                dropped[l].add(ids)
    if any(2*len(dropped[l])>charge[l] for l in dropped):
        raise ArithmeticError("complementary arc charge failed")
    remove=set().union(*dropped.values())
    good={ids:cycle for ids,cycle in rows.items() if ids not in remove}
    lower=max(0,len(rows)-sum(w//2 for w in charge.values()))
    if len(good)<lower:
        raise ArithmeticError("arc loss certificate failed")
    actual=max_codegrees(range(len(model["flags"])),good,6)
    if any(actual[j]>upper[j] for j in actual):
        raise ArithmeticError("gap completion codegree bound failed")
    gate=container_gate(len(model["flags"]),len(good),upper,min(model["s"],model["t"])) if good else None
    return dict(before=rows,after=good,books=books,bad_books=bad,charge=charge,
                exact_length_loss={l:len(z) for l,z in dropped.items()},
                exact_union_loss=len(remove),lower=lower,upper=upper,
                actual=actual,container_gate=gate)
