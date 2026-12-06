"""Exact prefix theorem reference and bounded native certificate adapters."""
from hashlib import sha256
from itertools import combinations
from math import comb
from pathlib import Path
import json
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_magnitude import source_supports

ROOT=Path(__file__).resolve().parents[1]
CERT=ROOT/"docs/research/catalog/frontier-2026-c3-incremental-witnesses.json"
HERE=Path(__file__).resolve().parent


def geometry_text(model,ids=None):
    """Freeze exact original order and distinct typed support coordinates."""
    ids=tuple(range(len(model["flags"]))) if ids is None else tuple(ids)
    if ids!=tuple(sorted(set(ids))):
        raise ValueError("distinct increasing original owner IDs required")
    S=source_supports(model,ids)
    d=model["aP"]+model["aL"]
    if not 1<=len(S)<=425 or not 4<=d<=42:
        raise ValueError("bounded native geometry required")
    rows=[tuple(c if a==0 else model["aP"]+c for a,c in S[i]) for i in ids]
    if any(not 0<=c<d for row in rows for c in row):
        raise ValueError("coordinate outside typed alphabet")
    return f"{len(ids)} {d}\n"+"".join(" ".join(map(str,row))+"\n" for row in rows)


def assignment_text(indices):
    indices=tuple(indices)
    if any(type(i) is not int or not 0<=i<51 for i in indices):
        raise ValueError("full valid palette indices required")
    return "".join(f"{i} " for i in indices)+"\n"


def _vector(dim,support,pattern):
    support=tuple(support);pattern=tuple(pattern)
    if (len(support)!=4 or len(set(support))!=4 or any(type(c) is not int or not 0<=c<dim for c in support)
            or pattern not in palette()):
        raise ValueError("four distinct coordinates and valid palette required")
    v=[0]*dim
    for c,a in zip(support,pattern):
        v[c]=a
    return tuple(v)


def _add(a,b):
    return tuple((x+y)%5 for x,y in zip(a,b))


class Prefix:
    """Small exact dense reference; rejection witnesses retain literal IDs."""
    def __init__(self,dim):
        if type(dim) is not int or dim<4:
            raise ValueError("valid dimension required")
        self.dim=dim
        self.supports={}
        self.index={k:{} for k in (1,2,3)}

    def candidate(self,owner,support,pattern):
        if type(owner) is not int or owner<0 or owner in self.supports:
            raise ValueError("new named owner required")
        support=tuple(support)
        x=_vector(self.dim,support,pattern)
        if frozenset(support) in self.supports.values():
            raise ValueError("distinct column support required")
        for k in (2,3):
            for v,ids in self.index[k-1].items():
                s=_add(x,v)
                if s in self.index[k]:
                    return dict(accepted=False,order=k,
                                new=tuple(sorted(ids+(owner,))),old=self.index[k][s],sum=s)
        return dict(accepted=True)

    def append(self,owner,support,pattern):
        support,pattern=tuple(support),tuple(pattern)
        z=self.candidate(owner,support,pattern)
        if not z["accepted"]:
            return z
        x=_vector(self.dim,support,pattern)
        for k in (3,2):
            for v,ids in self.index[k-1].items():
                self.index[k][_add(x,v)]=tuple(sorted(ids+(owner,)))
        self.index[1][x]=(owner,)
        self.supports[owner]=frozenset(support)
        if any(len(self.index[k])!=comb(len(self.supports),k) for k in (1,2,3)):
            raise ArithmeticError("prefix uniqueness invariant failed")
        return z


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required for bounded native acceptance; no skipped verification")
    out={}
    for name in ("search","verify"):
        src=HERE/f"frontier_c3_incremental_{name}.cpp"
        path=Path(directory)/name
        subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(src),"-o",str(path)],
                       check=True,timeout=60,capture_output=True,text=True)
        out[name]=path
    return out


def native_search(program,geometry):
    z=subprocess.run([str(program)],input=geometry,check=True,timeout=180,
                     capture_output=True,text=True)
    indices=tuple(map(int,z.stdout.split()))
    n=int(geometry.split()[0])
    if len(indices)!=n or any(not -1<=i<51 for i in indices):
        raise ArithmeticError("invalid native result")
    return dict(indices=indices,accepted=sum(i>=0 for i in indices),diagnostic=z.stderr.strip())


def native_verify(program,geometry,indices,directory):
    g=Path(directory)/"geometry.txt"
    a=Path(directory)/"assignment.txt"
    g.write_text(geometry,encoding="ascii")
    a.write_text(assignment_text(indices),encoding="ascii")
    z=subprocess.run([str(program),str(g),str(a)],check=True,timeout=180,
                     capture_output=True,text=True)
    n=int(geometry.split()[0])
    lines=[f"{k} {comb(n,k)} unique" for k in (1,2,3)]+["ALL VERIFIED"]
    if z.stdout.splitlines()!=lines:
        raise ArithmeticError("unexpected verifier output")
    return tuple(comb(n,k) for k in range(4))


def certificate():
    return json.loads(CERT.read_text(encoding="utf-8"))


def check_frozen(model,fixture,program,directory):
    g=geometry_text(model)
    if (fixture["kind"]!=model["kind"] or model["scheme"]!="correlated"
            or fixture["owner_count"]!=len(model["flags"])
            or fixture["ambient"]!=model["aP"]+model["aL"]):
        raise ValueError("fixture identity mismatch")
    a=tuple(fixture["palette_indices"])
    if len(a)!=len(model["flags"]):
        raise ValueError("not a full original assignment")
    if sha256(g.encode("ascii")).hexdigest()!=fixture["source_sha256"]:
        raise ArithmeticError("source geometry digest mismatch")
    if sha256(assignment_text(a).encode("ascii")).hexdigest()!=fixture["assignment_sha256"]:
        raise ArithmeticError("frozen assignment digest mismatch")
    counts=native_verify(program,g,a,directory)
    if counts!=tuple(fixture["sum_counts"]):
        raise ArithmeticError("frozen sum counts mismatch")
    return counts
