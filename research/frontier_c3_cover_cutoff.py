"""Conditional fixed-assignment structural verification.

The #881 equality engine is reused, not independently reimplemented.
The new saturated-star cover is an exact refinement of its candidate lists.
Anchor provenance is an external precondition; the hosted experiment runs
the full anchor verifier, rather than trusting caller-supplied JSON.
"""
from pathlib import Path
from hashlib import sha256
from math import comb
import shutil
import subprocess

from frontier_c3_sharded_delta import inputs, geo, digest, counts, MAX_N, PAIR_CAP
from frontier_c3_incremental import assignment_text

HERE=Path(__file__).resolve().parent
BUDGET=200_000_000
SELECTION_CAP=1_700_000_000
FIELDS=("work","targets","visits","lookups","typed_reject","pair_pivot","pair_gate",
        "star_probes","star_adds","star_selected","parent_visits")


def typed_inputs(geometry,I,m,split):
    n,d,S,I,X=inputs(geometry,I,m,0)
    if (type(split) is not int or not 2<=split<=d-2
            or any(not (s[0]<split and s[1]<split<=s[2] and split<=s[3]) for s in S)):
        raise ValueError("two coordinates per type in canonical order required")
    return n,d,S,I,X


def identity(geometry,I,m,split):
    n,d,S,I,_=typed_inputs(geometry,I,m,split)
    return dict(schema="frontier-c3-cover-cutoff-v1",n=n,old=m,dim=d,split=split,
                source_sha256=digest(geometry),assignment_sha256=digest(assignment_text(I)),
                anchor_source_sha256=digest(geo(S[:m],d)),
                anchor_assignment_sha256=digest(assignment_text(I[:m])),
                native_source_sha256=sha256((HERE/"frontier_c3_cover_cutoff.cpp").read_bytes()).hexdigest())


def compile_native(directory):
    cc=shutil.which("g++")
    if cc is None: raise RuntimeError("g++ required")
    out=Path(directory)/"cover_cutoff"
    subprocess.run([cc,"-std=c++17","-O3","-Wall","-Wextra",str(HERE/"frontier_c3_cover_cutoff.cpp"),
                    "-o",str(out)],check=True,timeout=60,capture_output=True,text=True)
    return out


def caps(budget,selection_cap,pair_cap):
    if any(type(x) is not int or not 0<=x<=cap
           for x,cap in zip((budget,selection_cap,pair_cap),(BUDGET,SELECTION_CAP,PAIR_CAP))):
        raise ValueError("invalid bounded structural resource caps")
    return dict(work=budget,star_probes=selection_cap,pairs=pair_cap)


def check_anchor(anchor,ident):
    a=anchor["identity"]
    if (anchor["status"]!="VERIFIED" or tuple(anchor["checked"])!=counts(ident["old"])
            or a["n"]!=ident["old"] or a["dim"]!=ident["dim"]
            or a["source_sha256"]!=ident["anchor_source_sha256"]
            or a["assignment_sha256"]!=ident["anchor_assignment_sha256"]):
        raise ArithmeticError("missing or foreign fully verified anchor")


def _ledger(tokens,mode,limit,n):
    if len(tokens)!=len(FIELDS): raise ArithmeticError("invalid ledger length")
    z=dict(zip(FIELDS,map(int,tokens)))
    if (any(v<0 for v in z.values()) or z["work"]>limit["work"]
            or z["star_probes"]>limit["star_probes"]
            or z["work"]!=z["targets"]+z["visits"]+z["pair_gate"]
            or z["lookups"]+z["typed_reject"]>z["visits"]
            or not z["star_selected"]<=z["pair_pivot"]<=z["targets"]
            or z["star_probes"]>30*z["targets"]
            or not z["star_probes"]<=z["star_adds"]<=2*z["star_probes"]
            or (mode!="cutoff" and z["star_adds"]!=2*z["star_probes"])
            or not z["visits"]<=z["parent_visits"]<=n*z["targets"]
            or (mode=="parent" and any(z[k] for k in ("star_probes","star_adds","star_selected")))):
        raise ArithmeticError("invalid structural work ledger")
    return z


def _complete_step(z,mode,m,j):
    # All pair-gates and negative pair targets were checked for this
    # entire fixed prefix (by telescoping over the largest new owner).
    if (z["pair_gate"]!=comb(j,2)-comb(m,2) or z["targets"]!=comb(j,3)-comb(m,3)
            or (mode!="cutoff" and z["star_probes"]%15)
            or z["parent_visits"]-z["visits"]<z["star_selected"]
            or (mode=="parent" and z["parent_visits"]!=z["visits"])):
        raise ArithmeticError("incomplete or inconsistent accepted-prefix ledger")


def replay(program,geometry,I,m,split,*,anchor,mode="star",budget=BUDGET,
           selection_cap=SELECTION_CAP,pair_cap=PAIR_CAP,timeout=300):
    n,d,S,I,X=typed_inputs(geometry,I,m,split)
    ident=identity(geometry,I,m,split); check_anchor(anchor,ident)
    limit=caps(budget,selection_cap,pair_cap)
    if mode not in ("parent","star","cutoff") or type(timeout) is not int or not 1<=timeout<=600:
        raise ValueError("invalid replay mode or timeout")
    data=f"{n} {d} {split} {m}\n"+"".join(" ".join(map(str,s))+"\n" for s in S)+assignment_text(I)
    p=subprocess.run([str(program),mode,str(budget),str(selection_cap),str(pair_cap)],
                     input=data,check=True,timeout=timeout,capture_output=True,text=True)
    out=p.stdout.splitlines()
    if not out: raise ArithmeticError("empty replay")
    tag,state,reason,processed,*tokens=out[0].split();processed=int(processed)
    if tag!="STATUS" or not m<=processed<=n:
        raise ArithmeticError("invalid replay status")
    final=_ledger(tokens,mode,limit,n)
    steps=[];prior=dict.fromkeys(FIELDS,0)
    for i,line in enumerate(out[1:1+processed-m],m):
        tag,owner,*tokens=line.split()
        z=_ledger(tokens,mode,limit,n)
        if tag!="STEP" or int(owner)!=i or any(z[k]<prior[k] for k in FIELDS):
            raise ArithmeticError("invalid monotone replay step")
        _complete_step(z,mode,m,i+1)
        if z["star_selected"]-prior["star_selected"] > (
                z["parent_visits"]-prior["parent_visits"])-(z["visits"]-prior["visits"]):
            raise ArithmeticError("invalid per-owner strict cover improvement")
        steps.append(dict(owner=i,**z));prior=z
    if len(steps)!=processed-m or any(final[k]<prior[k] for k in FIELDS):
        raise ArithmeticError("missing replay coverage")
    rest=out[1+processed-m:]
    witness=None
    if state=="COMPLETE":
        if reason!="NONE" or processed!=n or final!=prior or rest or comb(n,2)>pair_cap:
            raise ArithmeticError("unearned structural certificate")
        _complete_step(final,mode,m,n)
    elif state=="UNKNOWN":
        if rest: raise ArithmeticError("unexpected refusal witness")
        if reason=="PAIR_CAP":
            if comb(n,2)<=pair_cap or processed!=m or any(final.values()):
                raise ArithmeticError("invalid pair refusal")
        elif reason=="WORK_CAP":
            if (processed>=n or comb(n,2)>pair_cap or
                    (final["work"]!=budget and final["star_probes"]!=selection_cap)):
                raise ArithmeticError("invalid budget refusal")
        else: raise ArithmeticError("invalid refusal reason")
    elif state=="COLLISION":
        if reason!="DUPLICATE" or processed>=n or len(rest)!=1:
            raise ArithmeticError("invalid collision state")
        tag,k,*ids=rest[0].split();k=int(k);ids=tuple(map(int,ids))
        if (tag!="WITNESS" or k not in (2,3) or len(ids)!=2*k
                or any(not 0<=i<=processed for i in ids)):
            raise ArithmeticError("invalid witness IDs")
        l,r=tuple(sorted(ids[:k])),tuple(sorted(ids[k:]))
        if (len(set(l))!=k or len(set(r))!=k or max(l)!=processed or max(r)>=processed):
            raise ArithmeticError("invalid witness subsets")
        def key(T): return tuple(sum(X[i][c] for i in T)%5 for c in range(d))
        if key(l)!=key(r): raise ArithmeticError("invalid literal GF5 collision")
        witness=dict(order=k,left=l,right=r)
    else: raise ArithmeticError("unknown replay status")
    return dict(status=state,reason=reason,processed=processed,identity=ident,mode=mode,caps=limit,
                ledger=final,steps=steps,witness=witness,anchor_identity=anchor["identity"],
                qualification="CONDITIONAL_STRUCTURAL_EXACT" if state=="COMPLETE" else None,
                checked=counts(n) if state=="COMPLETE" else None)


def compare(parent,star):
    if (parent["mode"]!="parent" or star["mode"]!="star"
            or parent["identity"]!=star["identity"] or parent["anchor_identity"]!=star["anchor_identity"]
            or parent["caps"]!=star["caps"] or parent["status"]!="COMPLETE" or star["status"]!="COMPLETE"
            or parent["qualification"]!="CONDITIONAL_STRUCTURAL_EXACT"
            or star["qualification"]!="CONDITIONAL_STRUCTURAL_EXACT"
            or parent["checked"]!=star["checked"]):
        raise ArithmeticError("comparison requires two identical complete qualifications")
    a,b=parent["ledger"],star["ledger"]
    if (a["pair_gate"]!=b["pair_gate"] or a["targets"]!=b["targets"]
            or a["visits"]!=a["parent_visits"] or b["parent_visits"]!=a["visits"]
            or b["visits"]>a["visits"] or len(parent["steps"])!=len(star["steps"])):
        raise ArithmeticError("baseline or candidate cover mismatch")
    for x,y in zip(parent["steps"],star["steps"]):
        if (x["owner"]!=y["owner"] or x["targets"]!=y["targets"]
                or x["pair_gate"]!=y["pair_gate"] or x["visits"]!=y["parent_visits"]
                or y["visits"]>x["visits"]):
            raise ArithmeticError("per-owner baseline mismatch")
    return dict(status="AGREEMENT",checked=star["checked"],identity=star["identity"],
                parent=parent,star=star,visit_reduction=a["visits"]-b["visits"],
                extra_star_probes=b["star_probes"],extra_star_adds=b["star_adds"])


def compare_cutoff(parent,star,cutoff):
    """Accepted fixed replay: identical chosen-list costs and exact coverage.
    The two selection counters alone may decrease, including each owner delta.
    """
    base=compare(parent,star)
    if (cutoff["mode"]!="cutoff" or cutoff["status"]!="COMPLETE"
            or cutoff["qualification"]!="CONDITIONAL_STRUCTURAL_EXACT"
            or cutoff["identity"]!=star["identity"]
            or cutoff["anchor_identity"]!=star["anchor_identity"]
            or cutoff["caps"]!=star["caps"] or cutoff["checked"]!=star["checked"]
            or cutoff["processed"]!=star["processed"] or cutoff["witness"] is not None
            or len(cutoff["steps"])!=len(star["steps"])):
        raise ArithmeticError("foreign or incomplete cutoff receipt")
    selection=("star_probes","star_adds")
    prev_a=dict.fromkeys(FIELDS,0);prev_b=dict.fromkeys(FIELDS,0)
    for a,b in zip(star["steps"]+[star["ledger"]],cutoff["steps"]+[cutoff["ledger"]]):
        if (a.get("owner")!=b.get("owner")
                or any(a[k]!=b[k] for k in FIELDS if k not in selection)
                or any(not 0<=b[k]-prev_b[k]<=a[k]-prev_a[k] for k in selection)):
            raise ArithmeticError("cutoff changed chosen cover ledger or increased selection work")
        prev_a,prev_b=a,b
    return dict(base,cutoff=cutoff,probe_reduction=star["ledger"]["star_probes"]-cutoff["ledger"]["star_probes"],
                addition_reduction=star["ledger"]["star_adds"]-cutoff["ledger"]["star_adds"])
