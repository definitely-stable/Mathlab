"""Exact pair-only prefix reference and bounded native adapters."""
from collections import defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import combinations
from math import comb, gcd
from pathlib import Path
import json
import shutil
import subprocess

from frontier_c3_incremental import _vector, _add, assignment_text, native_verify
from frontier_c3_conflict_palette import palette
from frontier_c3_magnitude import source_supports
from gio_generalized_gq import structure, min_labels
from hyp105_b1_symplectic import symplectic_gq

HERE=Path(__file__).resolve().parent
CERT=HERE.parent/"docs/research/catalog/frontier-2026-c3-compressed-index.json"


class PairPrefix:
    """No stored triples; exact owner-distinct witnesses."""
    def __init__(self,dim):
        if type(dim) is not int or dim<4:
            raise ValueError("valid dimension required")
        self.dim=dim
        self.columns={}
        self.supports={}
        self.pairs={}
        self.posting=defaultdict(list)
        self.value_posting=defaultdict(list)

    def triple(self,target):
        """General lookup, no exclusion of any old owner by assumption."""
        t=tuple(target)
        if len(t)!=self.dim or any(type(v) is not int or not 0<=v<5 for v in t):
            raise ValueError("literal GF5 target required")
        w=sum(bool(v) for v in t)
        if sum(t)%5!=2 or not 1<=w<=12:
            return None
        lists=[self.value_posting.get((c,v),()) if w==12 else self.posting.get(c,())
               for c,v in enumerate(t) if v]
        for e in min(lists,key=len):
            col=self.columns[e]
            # Exact residual weight identity; no assumption on canceled coordinates.
            overlap=sum(bool(a and b) for a,b in zip(t,col))
            matches=sum(bool(b and a==b) for a,b in zip(t,col))
            if w+4-overlap-matches>8:
                continue
            residual=tuple((a-b)%5 for a,b in zip(t,col))
            ids=self.pairs.get(residual)
            if ids is not None and e not in ids:
                return tuple(sorted(ids+(e,)))
        return None

    def candidate(self,owner,support,pattern):
        support,pattern=tuple(support),tuple(pattern)
        if type(owner) is not int or owner<0 or owner in self.columns:
            raise ValueError("new original owner required")
        x=_vector(self.dim,support,pattern)
        if frozenset(support) in self.supports.values():
            raise ValueError("distinct original column supports required")
        for i,col in self.columns.items():
            t=_add(x,col)
            if t in self.pairs:
                return dict(accepted=False,order=2,new=tuple(sorted((owner,i))),old=self.pairs[t],sum=t)
        for p,ids in self.pairs.items():
            t=_add(x,p)
            old=self.triple(t)
            if old is not None:
                return dict(accepted=False,order=3,new=tuple(sorted(ids+(owner,))),old=old,sum=t)
        return dict(accepted=True)

    def append(self,owner,support,pattern):
        support,pattern=tuple(support),tuple(pattern)
        z=self.candidate(owner,support,pattern)
        if not z["accepted"]:
            return z
        x=_vector(self.dim,support,pattern)
        for i,col in self.columns.items():
            s=_add(x,col)
            if s in self.pairs:
                raise ArithmeticError("pair uniqueness invariant failed")
            self.pairs[s]=tuple(sorted((owner,i)))
        self.columns[owner]=x
        self.supports[owner]=frozenset(support)
        for c,v in zip(support,pattern):
            self.posting[c].append(owner)
            self.value_posting[c,v].append(owner)
        if len(self.pairs)!=comb(len(self.columns),2):
            raise ArithmeticError("pair index size mismatch")
        return z


@lru_cache(maxsize=1)
def w38_model():
    """Full genuine GF8 incidence and full minimal typed alphabets, not a relabelled prefix."""
    _,points,lines,incidences=symplectic_gq(3)
    g=structure(dict(s=8,t=8,lines=lines,origin="existing_GF8_symplectic_oracle"))
    if len(points)!=585 or tuple(sorted(incidences))!=g["flags"]:
        raise ArithmeticError("GF8 incidence mismatch")
    v=g["Vp"]
    a,P=min_labels(v)
    step=next(k for k in range(2,v) if gcd(k,v)==1)
    f=tuple(P[(step*i+1)%v] for i in range(v))
    h=tuple(P[(step*i+3)%v] for i in range(v))
    if (v,g["Vl"],len(g["flags"]),a)!=(585,585,5265,35):
        raise ArithmeticError("unexpected full W38 size")
    return dict(g,kind="W38",scheme="correlated",aP=a,aL=a,a=a,f=f,g=h,
                point_by_pair={p:i for i,p in enumerate(f)},line_by_pair={p:i for i,p in enumerate(h)})


def geometry_text(model,ids=None):
    ids=tuple(range(len(model["flags"]))) if ids is None else tuple(ids)
    if ids!=tuple(sorted(set(ids))):
        raise ValueError("distinct increasing original owner IDs required")
    S=source_supports(model,ids)
    d=model["aP"]+model["aL"]
    if not 1<=len(S)<=5265 or not 4<=d<=128:
        raise ValueError("bounded native geometry required")
    rows=[tuple(c if a==0 else model["aP"]+c for a,c in S[i]) for i in ids]
    if any(not 0<=c<d for row in rows for c in row):
        raise ValueError("coordinate outside typed alphabet")
    return f"{len(ids)} {d}\n"+"".join(" ".join(map(str,row))+"\n" for row in rows)


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    out={}
    for name in ("search","verify"):
        src=HERE/f"frontier_c3_compressed_{name}.cpp"
        path=Path(directory)/name
        subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(src),"-o",str(path)],
                       check=True,timeout=60,capture_output=True,text=True)
        out[name]=path
    return out


def native_search(program,geometry,probe_budget=1_000_000_000):
    if type(probe_budget) is not int or not 0<=probe_budget<2**64:
        raise ValueError("unsigned 64-bit probe budget required")
    p=subprocess.run([str(program),str(probe_budget)],input=geometry,check=True,timeout=180,
                     capture_output=True,text=True)
    indices=tuple(map(int,p.stdout.split()))
    n=int(geometry.split()[0])
    tokens=p.stderr.split()
    if len(tokens)!=11 or tokens[0] not in ("COMPLETE","BUDGET_EXCEEDED") or tokens[1::2]!=[
            "processed","accepted","pair_keys","triple_queries","probes"]:
        raise ArithmeticError("invalid native diagnostic")
    z=dict(zip(tokens[1::2],map(int,tokens[2::2])))
    if (len(indices)!=n or any(not -1<=i<51 for i in indices) or not 0<=z["processed"]<=n
            or any(i!=-1 for i in indices[z["processed"]:]) or z["accepted"]!=sum(i>=0 for i in indices)
            or z["pair_keys"]!=comb(z["accepted"],2) or not 0<=z["probes"]<=probe_budget
            or (tokens[0]=="COMPLETE")!=(z["processed"]==n)):
        raise ArithmeticError("invalid native ledger")
    return dict(z,status=tokens[0],indices=indices)


def certificate():
    return json.loads(CERT.read_text(encoding="utf-8"))


def verify_w38_prefix(program,work):
    c=certificate()["w38_prefix"]
    g=w38_model()
    ids=tuple(range(c["prefix_length"]))
    text=geometry_text(g,ids)
    a=tuple(c["palette_indices"])
    if (c["scope"]!="FIRST_ORIGINAL_FLAGS_ONLY" or c["prefix_length"]!=425 or len(a)!=len(ids)
            or c["total_original_flags"]!=len(g["flags"]) or c["ambient"]!=g["aP"]+g["aL"]
            or sha256(text.encode("ascii")).hexdigest()!=c["source_sha256"]
            or sha256(assignment_text(a).encode("ascii")).hexdigest()!=c["assignment_sha256"]):
        raise ArithmeticError("W38 prefix identity/digest mismatch")
    counts=native_verify(program,text,a,work)
    if counts!=tuple(c["sum_counts"]):
        raise ArithmeticError("W38 prefix sum count mismatch")
    return counts
