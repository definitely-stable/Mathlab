"""Exact batch forbidden-palette projection joins. No stored triple sums."""
from collections import defaultdict
from itertools import combinations
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector
from frontier_c3_compressed_index import PairPrefix

HERE=Path(__file__).resolve().parent


class BatchBudgetExceeded(RuntimeError):
    """No complete mask can be inferred from an interrupted join."""


def _input(prefix,owner,support):
    if not isinstance(prefix,PairPrefix):
        raise ValueError("checked pair prefix required")
    s=tuple(support)
    if type(owner) is not int or owner<0 or owner in prefix.columns:
        raise ValueError("new original owner required")
    _vector(prefix.dim,s,palette()[0])
    if frozenset(s) in prefix.supports.values():
        raise ValueError("distinct original column supports required")
    return s


def forbidden(prefix,owner,support,budget=None):
    """All forbidden patterns, relative to a valid accepted prefix.

    Return one literal disjoint signed witness per forbidden pattern.
    PairPrefix's established invariant is a premise. No triple table.
    """
    s=_input(prefix,owner,support)
    if budget is not None and (type(budget) is not int or budget<0):
        raise ValueError("nonnegative work budget required")
    S=set(s)
    outside=tuple(c for c in range(prefix.dim) if c not in S)
    project=lambda v:tuple(v[c] for c in outside)
    lookup={p:i for i,p in enumerate(palette())}
    groups=defaultdict(list)
    for p,ids in prefix.pairs.items():
        groups[project(p)].append((p,ids))
    max_fibre=max(map(len,groups.values()),default=0)
    if max_fibre>125:
        raise ArithmeticError("pair projection fibre exceeds checksum bound")
    bad={}
    visits=lookups=fibres=0
    def tick():
        if budget is not None and visits+fibres>=budget:
            raise BatchBudgetExceeded("projection work budget exhausted")
    def record(values,pos,neg):
        j=lookup.get(tuple(values))
        if j is not None and j not in bad:
            bad[j]=(tuple(sorted(pos)),tuple(sorted(neg+(owner,))))
    for i,c in prefix.columns.items():
        for q,Q in groups.get(project(c),()):
            tick();fibres+=1
            if i not in Q:
                record(((q[k]-c[k])%5 for k in s),Q,(i,))
    for p,P in prefix.pairs.items():
        # Any representing old positive triple must hit each of these.
        required=[k for k in range(prefix.dim) if (k in S and not p[k]) or (k not in S and p[k])]
        candidates=(min((prefix.posting.get(k,()) for k in required),key=len)
                    if required else prefix.columns)
        for e in candidates:
            tick();visits+=1
            if e in P:
                continue
            c=prefix.columns[e]
            residual=tuple((p[k]-c[k])%5 for k in outside)
            lookups+=1
            if sum(bool(x) for x in residual)>8:
                continue
            for q,Q in groups.get(residual,()):
                tick();fibres+=1
                if e in Q or set(P).intersection(Q):
                    continue
                record(((q[k]+c[k]-p[k])%5 for k in s),Q+(e,),P)
    return dict(forbidden=tuple(sorted(bad)),allowed=tuple(i for i in range(51) if i not in bad),
                witnesses=bad,pair_keys=len(prefix.pairs),projection_keys=len(groups),
                max_fibre=max_fibre,posting_visits=visits,projection_lookups=lookups,
                fibre_rows=fibres,status="COMPLETE")


def frozen_prefix(dim,supports,indices):
    """Construct index from independently certified prefix, NOT a certification.

    Checks supports, patterns and pair uniqueness; caller must separately
    establish distinct-subset-sum uniqueness through order 3.
    """
    S=tuple(tuple(s) for s in supports)
    I=tuple(indices)
    if len(S)!=len(I) or any(type(j) is not int or not 0<=j<51 for j in I):
        raise ValueError("one valid palette index per old owner required")
    x=PairPrefix(dim)
    for i,(s,j) in enumerate(zip(S,I)):
        if frozenset(s) in x.supports.values():
            raise ValueError("distinct supports required")
        p=palette()[j];v=_vector(dim,s,p)
        for e,c in x.columns.items():
            q=tuple((a+b)%5 for a,b in zip(v,c))
            if q in x.pairs:
                raise ValueError("prefix pair sums not unique")
            x.pairs[q]=(e,i)
        x.columns[i]=v;x.supports[i]=frozenset(s)
        for c,b in zip(s,p):
            x.posting[c].append(i);x.value_posting[c,b].append(i)
    return x


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"batch"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/"frontier_c3_batched_palette.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def native_batch(program,dim,supports,indices,budget=1_000_000_000):
    """Full exact native mask + independently checked literal witnesses.

    Input contains a certified prefix and the final candidate support.
    UNKNOWN contains no complete mask and is never accepted as a solution.
    """
    S=tuple(tuple(s) for s in supports);I=tuple(indices)
    if (type(dim) is not int or not 4<=dim<=128 or not 1<=len(S)<=5265
            or len(I)!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in I)
            or type(budget) is not int or not 0<=budget<2**64):
        raise ValueError("bounded literal native batch required")
    if len(set(map(frozenset,S)))!=len(S):
        raise ValueError("distinct supports required")
    for s in S:
        _vector(dim,s,palette()[0])
    data=f"{len(S)} {dim}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    z=subprocess.run([str(program),str(budget)],input=data,check=True,timeout=180,
                     capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:
        return dict(status="UNKNOWN",forbidden=None,allowed=None)
    head=lines[0].split() if lines else []
    if len(head)!=7 or head[0]!="COMPLETE":
        raise ArithmeticError("invalid native result header")
    count,keys,max_fibre,visits,lookups,fibres=map(int,head[1:])
    if not (0<=count<=51 and 0<=keys<=comb(len(I),2) and 0<=max_fibre<=125
            and 0<=lookups<=visits and 0<=visits+fibres<=budget and len(lines)==count+1):
        raise ArithmeticError("invalid native work ledger")
    cols=[_vector(dim,s,palette()[j]) for s,j in zip(S,I)]
    bad={}
    for line in lines[1:]:
        j,k,*ids=map(int,line.split())
        if not (0<=j<51 and j not in bad and k in (2,3) and len(ids)==2*k-1
                and len(set(ids))==len(ids) and all(0<=i<len(I) for i in ids)):
            raise ArithmeticError("invalid original witness IDs")
        pos,neg=ids[:k],ids[k:]
        x=_vector(dim,S[-1],palette()[j])
        if any((sum(cols[i][c] for i in pos)-sum(cols[i][c] for i in neg)-x[c])%5
               for c in range(dim)):
            raise ArithmeticError("native witness does not realize GF5 collision")
        bad[j]=(tuple(sorted(pos)),tuple(sorted(neg+[len(I)])))
    return dict(status="COMPLETE",forbidden=tuple(sorted(bad)),
                allowed=tuple(j for j in range(51) if j not in bad),witnesses=bad,
                pair_keys=comb(len(I),2),projection_keys=keys,max_fibre=max_fibre,
                posting_visits=visits,projection_lookups=lookups,fibre_rows=fibres)
