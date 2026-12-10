"""Hosted fixed-input guarded recoloring and independent full/spectrum checks."""
from pathlib import Path
from tempfile import TemporaryDirectory
import json

from gio_generalized_gq import model
from frontier_c3_compressed_index import geometry_text
from frontier_c3_incremental import assignment_text, certificate as incremental, _vector
from frontier_c3_w38_progressive import frozen
from frontier_c3_w38_verifier import compile_native as compile_verify
from frontier_c3_multi_pivot import compile_native as compile_guard
from frontier_c3_anchored_motif_census import compile_native as compile_census
from frontier_c3_forbidden_spectrum import compile_native as compile_spectrum, spectrum
from frontier_c3_guarded_recoloring import guarded, verify_old, digest, geo, P, counts

ROOT=Path(__file__).resolve().parents[1]/"docs/research/catalog"
CERT=ROOT/"frontier-2026-c3-guarded-proposal.json"


def rows(g,n):
    lines=geometry_text(g,range(n)).splitlines()
    return int(lines[0].split()[1]),tuple(tuple(map(int,s.split())) for s in lines[1:])


def literal_equal(S,I,d,l,r):
    X={i:_vector(d,S[i],P[I[i]]) for i in set(l+r)}
    return tuple(sum(X[i][c] for i in l)%5 for c in range(d))==tuple(
                 sum(X[i][c] for i in r)%5 for c in range(d))


def frozen_proposal():
    c=json.loads(CERT.read_text(encoding="utf-8"))
    g,A=frozen();d,S=rows(g,769)
    if (len(A)!=c["old"] or digest(geo(S,d))!=c["source_sha256"]
            or digest(assignment_text(A))!=c["old_assignment_sha256"]
            or len(c["changes"])!=36):
        raise ArithmeticError("foreign frozen proposal source")
    J=list(A);moves=[]
    for i,old,new in c["changes"]:
        if A[i]!=old or old==new or not 0<=new<51:
            raise ArithmeticError("invalid frozen proposal move")
        J[i]=new;moves.append((i,new))
    if digest(assignment_text(J))!=c["proposed_assignment_sha256"]:
        raise ArithmeticError("foreign frozen proposal")
    l,r=map(tuple,c["old_pair_collision"])
    B=list(A);B[335]=31
    if (not literal_equal(S,J,d,l,r) or not literal_equal(S,B,d,l,r)
            or literal_equal(S,A,d,l,r)):
        raise ArithmeticError("original falsifier not reproduced")
    # Attempt the known bad single move FIRST, with all other owners fixed.
    moves.sort(key=lambda t:(t[0]!=335,t[0]))
    return g,d,S,A,tuple(moves),c


def independent_row(exe,d,S,I):
    q=spectrum(exe,d,S,I,budget=200_000_000)
    if q["status"]!="COMPLETE":
        raise ArithmeticError("incomplete independent final spectrum")
    return dict(row=tuple(sum(x) for x in q["counts"]),
                forbidden=q["forbidden"],work=q["posting_visits"]+q["fibre_rows"])


def reconcile(exe,d,S,q):
    if q["status"]!="COMPLETE" or q["qualification"]!="GUARDED_OLD_VERIFIED_ANCHORED_EXACT":
        raise ArithmeticError("incomplete guarded experiment")
    a=independent_row(exe,d,S,q["initial_assignment"])
    b=independent_row(exe,d,S,q["assignment"])
    if a["row"]!=q["initial_row"] or b["row"]!=q["final_row"]:
        raise ArithmeticError("independent anchored spectra disagree")
    q.update(independent_initial=a,independent_final=b)
    return q


def experiment(work):
    guard=compile_guard(work);verify=compile_verify(work)
    census=compile_census(work);spec=compile_spectrum(work)
    w32=json.loads((ROOT/"frontier-2026-c3-magnitude-w32.json").read_text())
    w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")
    results={}
    for kind,n,I in (("W32",44,w32["palette_indices"]),("W33",79,w33["palette_indices"])):
        g=model(kind,"correlated");d,S=rows(g,n+1)
        q=guarded(guard,verify,census,work,d,g["aP"],S,I[:n],sweeps=4)
        q=reconcile(spec,d,S,q)
        if q["initial_score"][0]<=0:
            raise ArithmeticError("expected genuine positive anchored mass")
        results[f"{kind.lower()}-{n}"]=q
    g,d,S,A,moves,c=frozen_proposal()
    q=guarded(guard,verify,census,work,d,g["aP"],S,A,proposals=moves)
    q=reconcile(spec,d,S,q)
    if (q["census"]["events"]!=c["events"] or q["initial_score"]!=(0,0)
            or q["final_score"]!=(0,0) or len(q["steps"])!=36
            or q["steps"][0]["owner"]!=335 or q["steps"][0]["decision"]!="GUARD_REJECT"
            or q["steps"][0]["after"]!=22 or q["steps"][0]["attempts"][0]["allowed"] is not False):
        raise ArithmeticError("known zero-objective unsafe move not blocked")
    # A full independent check on one actual anchor extension. All 51
    # are certified relative to the final old prefix by the exact spectrum.
    extended=verify_old(verify,work,d,S,q["assignment"]+(0,))
    if extended["checked"]!=counts(769):
        raise ArithmeticError("extended coverage mismatch")
    q.update(proposal=c,extended_pattern=0,extended=extended)
    results["w38-768"]=q
    return dict(status="AGREEMENT",scope="FINITE_GUARDED_RECOLORING",
                results=results)


if __name__=="__main__":
    with TemporaryDirectory() as work:
        print(json.dumps(experiment(work),sort_keys=True))
