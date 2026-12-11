"""Portable positive minimum-distance certificate; no native/census dependency.

Only actual baseline witnesses, exact hitting sets, and literal final sums
are needed. The witness list need not be complete for the lower bound.
"""
from itertools import combinations
from math import comb
from hashlib import sha256
from frontier_c3_conflict_palette import palette

P=palette()


def need(ok):
    if not ok:raise ArithmeticError("invalid minimum-transversal certificate")


def audit_minimum(dim,split,S,I,q,subset_cap=200_000,sum_cap=2_000_000):
    S=tuple(map(tuple,S));I=tuple(I);n=len(I)
    need(type(dim) is int and 4<=dim<=15 and type(split) is int and 2<=split<=dim-2
         and 1<=n<=48 and len(S)==n+1 and len(set(map(frozenset,S)))==n+1
         and all(len(s)==4 and len(set(s))==4 and all(type(c) is int and 0<=c<dim for c in s)
                 and s[0]<split and s[1]<split<=s[2] and s[3]>=split for s in S))
    need(all(type(v) is int and 0<=v<51 for v in I))
    text=f"{len(S)} {dim}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)
    need(q["source_sha256"]==sha256(text.encode("ascii")).hexdigest()
         and tuple(q["initial_assignment"])==I and tuple(map(tuple,q["supports"]))==S)
    need(q["status"]=="COMPLETE" and type(q["minimum_changes"]) is int and 0<=q["minimum_changes"]<=4)
    A=tuple(q["assignment"]);k=q["minimum_changes"]
    need(len(A)==n and all(type(v) is int and 0<=v<51 for v in A))
    changed=tuple(i for i in range(n) if I[i]!=A[i]);need(len(changed)==k)
    def col(i,v):
        x=[0]*dim
        for c,a in zip(S[i],P[v]):x[c]=a
        return tuple(x)
    X=tuple(col(i,v) for i,v in enumerate(I))
    def total(V,ids):
        return tuple(sum(V[i][c] for i in ids)%5 for c in range(dim))
    H=set();seen=set()
    for a,b,p in q["witnesses"]:
        a,b=tuple(a),tuple(b)
        need(len(a) in (2,3) and len(a)==len(b) and a==tuple(sorted(set(a)))
             and b==tuple(sorted(set(b))) and a<b and not set(a)&set(b)
             and all(type(i) is int and 0<=i<=n for i in a+b) and n in a+b
             and type(p) is int and 0<=p<51 and (a,b,p) not in seen)
        need(total(X+(col(n,p),),a)==total(X+(col(n,p),),b))
        seen.add((a,b,p));H.add(tuple(sorted(set(a+b)-{n})))
    U=tuple(sorted(set().union(*map(set,H)))) if H else ()
    # Any minimum hitting set lies in U. Check all smaller sizes, then
    # compare the full list at the proven distance.
    count=0;blocks=[];rounds=[]
    for j in range(k+1):
        need(count+comb(len(U),j)<=subset_cap)
        hits=[]
        for a in combinations(U,j):
            count+=1
            if all(set(a).intersection(e) for e in H):hits.append(a)
        rounds.append((j,comb(len(U),j),len(hits)))
        if j<k:need(not hits)
        else:blocks=hits
    T=q["transversal"]
    need(T["status"]=="COMPLETE" and T["minimum"]==k and T["checked"]==count
         and tuple(map(tuple,T["rounds"]))==tuple(rounds)
         and tuple(map(tuple,T["blocks"]))==tuple(blocks) and changed in blocks)
    # Independent exhaustive literal verification: calculate old sums once,
    # then compare each anchor extension against old sums at the same order.
    # Among anchor-containing subsets, equality reduces to old uniqueness.
    # Empty sum included; checksum separates all orders 0..3.
    expected=2*sum(comb(n,j) for j in (1,2,3))+51*sum(comb(n,j) for j in (0,1,2))
    need(type(sum_cap) is int and 0<=expected<=sum_cap)
    Y=tuple(col(i,v) for i,v in enumerate(A))
    def sums(V):
        out=[{(0,)*dim}]
        for j in (1,2,3):
            values={total(V,ids) for ids in combinations(range(n),j)}
            need(len(values)==comb(n,j));out.append(values)
        return out
    sums(X) # certify baseline independently, too
    Z=sums(Y);checks=0
    for p in range(51):
        x=col(n,p)
        for j in (1,2,3):
            for y in Z[j-1]:
                need(tuple((a+b)%5 for a,b in zip(x,y)) not in Z[j])
                checks+=1
    return dict(status="VALID_MINIMUM",minimum=k,blocks=len(blocks),witnesses=len(seen),
                transversal_subsets=count,old_sums=tuple(comb(n,j) for j in (1,2,3)),
                anchor_checks=checks,total_sum_checks=expected)
