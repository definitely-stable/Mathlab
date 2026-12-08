"""Exact quotient collision mass and independent streaming spectrum oracle."""
from itertools import product
from math import comb
from pathlib import Path
import shutil
import subprocess

from frontier_c3_conflict_palette import palette
from frontier_c3_incremental import _vector

HERE=Path(__file__).resolve().parent
RESIDUES=tuple(v for v in product(range(5),repeat=4) if sum(v)%5==4)


def lattice(raw,n):
    """raw[z]=(H2,H3,one-common-owner H3); z is a literal checksum-four residue."""
    if type(n) is not int or n<0 or set(raw)!=set(RESIDUES):
        raise ValueError("complete checksum-four quotient ledger required")
    exact=[[0]*16 for _ in range(2)]
    raw_exact=[[0]*16 for _ in range(2)]
    counts={}
    for z,values in raw.items():
        a,b,o=values
        if (any(type(x) is not int or x<0 for x in values) or a>4 or a>n
                or b>comb(n,2) or o>b or o!=max(0,n-3)*a
                or (n<3 and a) or (n<5 and b!=o)):
            raise ArithmeticError("invalid projected collision ledger")
        mask=sum(1<<j for j,v in enumerate(z) if v)
        counts[z]=(a,b-o)
        exact[0][mask]+=a;exact[1][mask]+=b-o
        raw_exact[0][mask]+=a;raw_exact[1][mask]+=b
    def zeta(hist):
        return tuple(sum(hist[u] for u in range(16) if u&m==u) for m in range(16))
    cumulative=tuple(zeta(h) for h in exact)
    projection=tuple(zeta(h) for h in raw_exact)
    # Mobius inversion on the four slots, independent of palette lookup.
    for i in range(2):
        for m in range(16):
            val=sum((-1)**((m^u).bit_count())*cumulative[i][u]
                    for u in range(16) if u&m==u)
            if val!=exact[i][m]:
                raise ArithmeticError("quotient Mobius inversion")
    if any(projection[1][m]-max(0,n-3)*projection[0][m]!=cumulative[1][m]
           for m in range(16)):
        raise ArithmeticError("projection overlap identity")
    spectrum=tuple(counts[z] for z in palette())
    total=sum(exact[i][15] for i in range(2))
    if total!=sum(a+b for a,b in spectrum):
        raise ArithmeticError("full support mass mismatch")
    forbidden=tuple(j for j,(a,b) in enumerate(spectrum) if a+b)
    # Q3/Q2 difference is sufficient, not necessary, for a zero full-support
    # mass if a common omitted coordinate carries all projected collisions.
    zero_slots=tuple(tuple(j for j in range(4)
                          if cumulative[i][15]==cumulative[i][15^(1<<j)])
                     for i in range(2))
    return dict(counts=spectrum,forbidden=forbidden,
                allowed=tuple(j for j in range(51) if j not in forbidden),
                raw_projection=projection,disjoint_projection=cumulative,
                exact_support=tuple(tuple(h) for h in exact),
                exact_mass=total,guaranteed_allowed=max(0,51-total),
                zero_slots=zero_slots)


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None:
        raise RuntimeError("g++ required; no skipped verification")
    exe=Path(directory)/"quotient"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",
                    str(HERE/"frontier_c3_quotient_lattice.cpp"),"-o",str(exe)],
                   check=True,timeout=60,capture_output=True,text=True)
    return exe


def census(program,dim,supports,indices,subset_cap=200_000_000,
           join_cap=10_000_000,timeout=180):
    S=tuple(tuple(s) for s in supports);I=tuple(indices);n=len(I)
    if (type(dim) is not int or not 4<=dim<=128 or not 1<=len(S)<=1025
            or n!=len(S)-1 or any(type(j) is not int or not 0<=j<51 for j in I)
            or any(type(b) is not int or not 0<=b<2**64 for b in (subset_cap,join_cap))
            or len(set(map(frozenset,S)))!=len(S)):
        raise ValueError("bounded literal prefix required")
    for s in S:
        _vector(dim,s,palette()[0])
    data=f"{len(S)} {dim}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+" ".join(map(str,I))+"\n"
    z=subprocess.run([str(program),str(subset_cap),str(join_cap)],input=data,check=True,
                     timeout=timeout,capture_output=True,text=True)
    lines=z.stdout.splitlines()
    if lines==["UNKNOWN"]:
        return dict(status="UNKNOWN",counts=None,forbidden=None,allowed=None)
    head=lines[0].split() if lines else []
    if len(head)!=8 or head[0]!="COMPLETE":
        raise ArithmeticError("invalid quotient header")
    m,a,b,c,keys,fibre,joins=map(int,head[1:])
    if not (0<=m<=125 and (a,b,c)==(n,comb(n,2),comb(n,3))
            and a+b+c<=subset_cap and 0<=keys<=b and 0<=fibre<=125
            and 0<=joins<=join_cap and len(lines)==m+1):
        raise ArithmeticError("invalid quotient coverage ledger")
    raw=dict.fromkeys(RESIDUES,(0,0,0));seen=set()
    for line in lines[1:]:
        code,h2,h3,o=map(int,line.split())
        v=tuple((code//5**i)%5 for i in range(4))
        if not (0<=code<625 and v in raw and v not in seen and h2+h3>0):
            raise ArithmeticError("invalid quotient residue")
        seen.add(v);raw[v]=(h2,h3,o)
    if sum(a+b for a,b,o in raw.values())!=joins:
        raise ArithmeticError("raw join count mismatch")
    return dict(lattice(raw,n),status="COMPLETE",raw=raw,subsets=(a,b,c),
                projection_keys=keys,max_fibre=fibre,joins=joins)
