"""Compressed exact BBo signed-palette lift and ST qualification ledger."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations,product
from math import comb,factorial
from pathlib import Path
import argparse,hashlib,json

PARENT="dd85d4acf9f5574c80a50b0c9f97714d82b6af68"
PALETTE=tuple(z for z in product(range(1,5),repeat=4) if sum(z)%5==4)
DUALS=(((0,3),(0,5),(1,2),(1,2),(3,4),(4,5)),
       ((0,1),(0,1),(2,3),(2,5),(3,4),(4,5)))
EDGES=DUALS[0]+DUALS[1]
SLOTS=tuple(tuple(i for i,e in enumerate(EDGES) if v in e) for v in range(6))
SIGNS=tuple((0,*z) for z in combinations(range(1,6),2))
B=53838


def digest(obj):
    return hashlib.sha256(json.dumps(obj,separators=(",",":"),ensure_ascii=True).encode("ascii")).hexdigest()


@lru_cache(maxsize=1)
def catalogue():
    """Enumerate all ten balanced sign events by nonzero chord currents."""
    lookup={p:i for i,p in enumerate(PALETTE)}
    seen={0};order=[0];parent={};tree=set()
    for v in order:
        for i,(a,b) in enumerate(EDGES):
            w=b if v==a else a if v==b else None
            if w is not None and w not in seen:
                seen.add(w);order.append(w);parent[w]=(v,i);tree.add(i)
    assert len(tree)==5 and len(seen)==6
    chords=[i for i in range(12) if i not in tree]
    out={};counts=[]
    for plus in SIGNS:
        sign=[1 if i in plus else -1 for i in range(6)];count=0
        for z in product(range(1,5),repeat=7):
            d=[4*s for s in sign];cur=[0]*12
            for i,c in zip(chords,z):
                a,b=EDGES[i];cur[i]=c;d[a]-=c;d[b]+=c
            for v in reversed(order[1:]):
                p,i=parent[v];c=d[v]%5
                if not c:break
                cur[i]=c if EDGES[i][0]==v else -c%5
                d[p]+=d[v]
            else:
                assert d[0]%5==0
                vals=tuple(lookup[tuple((sign[v]*cur[i]*(1 if EDGES[i][0]==v else -1))%5
                                        for i in SLOTS[v])] for v in range(6))
                assert vals not in out
                out[vals]=plus;count+=1
        counts.append(count)
    assert len(PALETTE)==51 and len(out)==B and min(counts)>=5175
    rows=sorted(out);signs=[list(out[row]) for row in rows]
    profile=[]
    for j in range(1,7):
        for S in combinations(range(6),j):
            cnt=Counter(tuple(row[i] for i in S) for row in rows)
            profile.append(dict(roles=list(S),patterns=len(cnt),maximum=max(cnt.values()),
                                mass=sum(cnt.values())))
    mu={str(j):max(x["maximum"] for x in profile if len(x["roles"])==j) for j in range(1,7)}
    return dict(palette=[list(x) for x in PALETTE],duals=[[list(e) for e in d] for d in DUALS],
                sign_counts=[dict(positive=list(s),count=n) for s,n in zip(SIGNS,counts)],
                rows=[list(x) for x in rows],signs=signs,mu=mu,projections=profile,
                row_sha256=digest(rows))


def binding(case,row):
    """Map canonical coefficient slots to each owner's sorted physical slots."""
    ids=tuple(row["anchors"]+row["residual"]);perm=[[-1]*4 for _ in ids]
    assert len(set(ids))==6
    for j,key in enumerate(("f","g")):
        fibres=defaultdict(list)
        for v,i in enumerate(ids):
            for slot,x in enumerate(case[key][case["flags"][i][j]]):
                fibres[x].append((v,2*j+slot))
        groups=defaultdict(list)
        for x,ends in fibres.items():
            assert len(ends)==2
            groups[tuple(sorted(v for v,k in ends))].append((x,ends))
        for vals in groups.values():vals.sort()
        for e in range(6):
            pair=DUALS[j][e];_,ends=groups[pair].pop(0);idx=6*j+e
            for v,k in ends:perm[v][SLOTS[v].index(idx)]=k
        assert all(not x for x in groups.values())
    assert all(sorted(p)==list(range(4)) for p in perm)
    return dict(owners=list(ids),permutations=perm)


def actual_pattern(idx,perm):
    p=[0]*4
    for v,k in enumerate(perm):p[k]=PALETTE[idx][v]
    return tuple(p)


def source_max(edges):
    return {str(j):max(Counter(z for e in edges for z in combinations(e,j)).values(),default=0)
            for j in range(1,7)}


def ceil(x):
    return -(-x.numerator//x.denominator)


def st_upper(d,caps,tau):
    if d<=0:return Q(0)
    return 2**14*sum((Q(caps[str(j)],2**comb(j-1,2))/(d*tau**(j-1)) for j in range(2,7)),Q(0))


def numeric_gate(N,source,mu,tau=Q(1,3),eps=Q(1,4)):
    """Finite exact upper-bound test, not a container construction."""
    if type(N) is not int or N<1 or type(tau) is not Q or type(eps) is not Q or not 0<tau<Q(1,2) or not 0<eps<Q(1,2):
        raise ValueError("invalid ST domain")
    M=len(source);D=source_max(source);caps={j:D[j]*mu[j] for j in D}
    d=Q(6*B*M,51*N)
    delta=st_upper(d,caps,tau);threshold=eps/(12*factorial(6))
    # For any sparse container, the full-palette columns induce <=eps*M
    # source edges. Counting lost source edges gives the column restriction.
    restricted=ceil((1-eps)*M/D["1"]) if M else 0
    return dict(M=M,vertices=51*N,lift_edges=B*M,source_max=D,lift_caps=caps,
                average=str(d),tau=str(tau),epsilon=str(eps),delta_upper=str(delta),
                threshold=str(threshold),restricted_columns=restricted,
                gate="EMPTY" if not M else "SUFFICIENT" if delta<=threshold else "NOT_QUALIFIED")


def box_witness(bind,cat):
    """51 explicit finite boxes for ONE motif, covering even invalid transversals."""
    ids=bind["owners"];perm=bind["permutations"][0]
    lookup={p:i for i,p in enumerate(PALETTE)}
    counts=Counter(lookup[actual_pattern(row[0],perm)] for row in cat["rows"])
    masses=[counts[i] for i in range(51)]
    assert sum(masses)==B and max(masses)<=cat["mu"]["1"]
    return dict(owner=ids[0],boxes=51,free_owners=5,masses=masses,
                transversal_count_per_box=51**5,all_transversals=51**6,
                valid_transversals=51**6-B,max_edge_fraction=str(Q(max(masses),B)),
                all_boxes_event_free=not any(masses))


def analyze(p,cat):
    E=[tuple(e) for k,e in p["edges"] if k=="BBo_produced"]
    bindings=[binding(p,row) for row in p["records"]]
    assert [tuple(sorted(x["owners"])) for x in bindings]==E
    profiles=[]
    for rec in p["receipts"]:
        pool=rec["retained"];selected=[pool[i] for i in rec["extraction"]["selected"]]
        source=[E[i] for i in selected]
        profiles.append(dict(H=rec["H"],retained=pool,selected=selected,
                             gate=numeric_gate(p["n"],source,cat["mu"])))
    return dict(**{k:p[k] for k in ("kind","scheme","mask","n","s","t","available","core","flags","f","g","edges","graph_sha256")},
                bindings=bindings,profiles=profiles,box=None if not E else box_witness(bindings[0],cat))


def formal_ledger(old,mu):
    """Exact sufficient r threshold for a vanishing-edge ST container family."""
    n=old["n"];w=Q(old["w"]);d0=Q(6*B,51*n)*w/16
    C={str(j):int(old["degree"+str(j)+"_coefficient"]) for j in (2,3,4)}
    C.update({"5":1,"6":1})
    A=2**14*sum((Q(mu[str(j)]*C[str(j)],2**comb(j-1,2))/d0 for j in range(2,7)),Q(0))
    u=max(3,ceil(12*factorial(6)*A));r0=max(int(old["base_r0"]),u**8)
    # For r>=u^8, choose v=floor(r^(1/8)); tau=v^-2, epsilon=v^-1.
    # Every term <= its coefficient times v^-2.
    assert A/Q(u*u)<=Q(1,12*factorial(6)*u)
    kappa=w/(32*n*Q(old["degree1_coefficient"]))
    assert kappa>0
    return dict(balance=old["balance"],FORMAL_ONLY=True,external_numeric_constants_unknown=True,
                w=str(w),n=n,degree1=old["degree1_coefficient"],source_caps=C,
                d0=str(d0),A=str(A),u=str(u),base_r0=old["base_r0"],r0=str(r0),
                restricted_fraction=str(kappa),tau_power="-1/4",epsilon_power="-1/8",
                log_container_power="15/4",log_factor_power=2)


@lru_cache(maxsize=1)
def certificate():
    from gio_pair_pencil_balance import certificate as parent
    from gio_signed_palette_verify import verify_catalogue,verify_case,verify_ledger
    cat=catalogue();verify_catalogue(cat)
    p=parent();cases=[analyze(x,cat) for x in p["cases"]]
    for x,y in zip(cases,p["cases"]):verify_case(x,y,cat)
    ledgers=[formal_ledger(x,cat["mu"]) for x in p["formal_ledgers"]]
    for z in ledgers:verify_ledger(z,cat["mu"])
    return dict(schema="mathlab.gio002.signed-palette.v1",parent=PARENT,catalogue=cat,cases=cases,
                formal_ledgers=ledgers,claim="CONDITIONAL_LOW_BBO_SIGNED_PALETTE_CONTAINER_PROOF_CANDIDATE",
                conditional_container_theorem=True,explicit_asymptotic_containers_generated=False,
                finite_checks_not_all_order_proof=True,global_collision_freedom_equivalence=False,
                general_ASET_exponent=False)


if __name__=="__main__":
    ap=argparse.ArgumentParser();ap.add_argument("--out",default="gio-signed-palette.json")
    c=certificate();Path(ap.parse_args().out).write_text(json.dumps(c,sort_keys=True,separators=(",",":"))+"\n",encoding="utf-8")
    print("PALETTE",len(c["catalogue"]["rows"]),c["catalogue"]["mu"],c["catalogue"]["sign_counts"])
    for x in c["cases"]:
        print("LIFT",x["kind"],x["scheme"],x["mask"],"bindings",len(x["bindings"]),
              "profiles",[(z["H"],z["gate"]["M"],z["gate"]["lift_edges"],z["gate"]["gate"]) for z in x["profiles"]])
