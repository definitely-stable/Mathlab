"""Independent exact palette join and literal owner-slot checks."""
from collections import Counter,defaultdict
from fractions import Fraction as Q
from functools import lru_cache
from itertools import combinations,product
from math import comb,factorial
import hashlib,json


def require(ok,msg):
    if not ok:raise ValueError(msg)


# Independent explicit adjacency lists in each column's canonical slot order.
# First two slots point type, last two line type. Parallel edges in the
# same pair are distinguished by slot order.
NEIGHBORS=((3,5,1,1),(2,2,0,0),(1,1,3,5),
           (0,4,2,4),(3,5,3,5),(0,4,2,4))


@lru_cache(maxsize=1)
def direct_join():
    palette=tuple(z for z in product((1,2,3,4),repeat=4) if sum(z)%5==4)
    links=[[] for _ in range(6)]
    for v in range(6):
        for j in range(v):
            for typ in (0,1):
                a=[i for i in range(2*typ,2*typ+2) if NEIGHBORS[v][i]==j]
                b=[i for i in range(2*typ,2*typ+2) if NEIGHBORS[j][i]==v]
                require(len(a)==len(b),"dual slots")
                links[v].extend((slot,j,other) for slot,other in zip(a,b))
    ix=[]
    for v in range(6):
        d=defaultdict(list)
        for i,p in enumerate(palette):d[tuple(p[k] for k,j,l in links[v])].append(i)
        ix.append(d)
    out={}
    for tail in combinations(range(1,6),2):
        plus=(0,*tail);sgn=[1 if v in plus else -1 for v in range(6)]
        def visit(ids):
            v=len(ids)
            if v==6:
                require(ids not in out,"sign events overlap");out[ids]=plus;return
            key=tuple((-sgn[v]*sgn[j]*palette[ids[j]][l])%5 for k,j,l in links[v])
            for i in ix[v].get(key,()):visit(ids+(i,))
        visit(())
    return palette,out


def verify_catalogue(c):
    palette,out=direct_join();rows=sorted(out)
    require(c["palette"]==[list(x) for x in palette] and len(palette)==51,"palette")
    d=[]
    for t in (0,1):
        d.append(sorted([v,w] for v in range(6) for w in NEIGHBORS[v][2*t:2*t+2] if v<w))
    require(c["duals"]==d,"typed template")
    require(len(rows)==53838 and c["rows"]==[list(x) for x in rows]
            and c["signs"]==[list(out[x]) for x in rows],"exact event join")
    counts=Counter(out.values())
    require(c["sign_counts"]==[dict(positive=list(s),count=n) for s,n in sorted(counts.items())]
            and min(counts.values())>=5175,"sign masses")
    require(c["row_sha256"]==hashlib.sha256(json.dumps(rows,separators=(",",":")).encode("ascii")).hexdigest(),"row digest")
    profile=[];mu={}
    for j in range(1,7):
        maxima=[]
        for S in combinations(range(6),j):
            # Independent integer base-51 projection key.
            counter=Counter(sum(row[i]*51**k for k,i in enumerate(S)) for row in rows)
            maximum=max(counter.values());maxima.append(maximum)
            profile.append(dict(roles=list(S),patterns=len(counter),maximum=maximum,mass=sum(counter.values())))
        mu[str(j)]=max(maxima)
    require(c["projections"]==profile and c["mu"]==mu,"local extension profile")
    return len(rows)


def verify_case(c,p,cat):
    require(all(c[k]==p[k] for k in ("kind","scheme","mask","n","s","t","available","core","flags","f","g","edges","graph_sha256")),"frozen source")
    n=c["n"];E=[tuple(e) for k,e in c["edges"] if k=="BBo_produced"];palette=cat["palette"]
    require(len(c["bindings"])==len(p["records"])==len(E),"binding count")
    for e,bind,old in zip(E,c["bindings"],p["records"]):
        owners=bind["owners"];perms=bind["permutations"]
        require(owners==old["anchors"]+old["residual"] and tuple(sorted(owners))==e
                and len(set(owners))==6 and len(perms)==6,"role binding")
        # Check actual sorted coefficient slot labels against canonical
        # incidence by reconstructing all paired symbol fibres.
        fibres=defaultdict(list)
        for v,i in enumerate(owners):
            require(sorted(perms[v][:2])==[0,1] and sorted(perms[v][2:])==[2,3],"typed slot permutation")
            labels=[*c["f"][c["flags"][i][0]],*c["g"][c["flags"][i][1]]]
            for k,slot in enumerate(perms[v]):
                fibres[k//2,labels[slot]].append((v,k))
        require(len(fibres)==12 and all(len(z)==2 for z in fibres.values()),"typed fibres")
        for (t,x),ends in fibres.items():
            (v,k),(w,l)=ends
            require(NEIGHBORS[v][k]==w and NEIGHBORS[w][l]==v,"slot adjacency")
            # Parallel edges must be paired in the same canonical slot order.
            vv=[j for j in range(2*t,2*t+2) if NEIGHBORS[v][j]==w]
            ww=[j for j in range(2*t,2*t+2) if NEIGHBORS[w][j]==v]
            require(vv.index(k)==ww.index(l),"parallel pairing")
    require(len(c["profiles"])==len(p["receipts"])==4,"profiles")
    B=len(cat["rows"]);mu=cat["mu"]
    for row,old in zip(c["profiles"],p["receipts"]):
        pool=old["retained"];sel=[pool[i] for i in old["extraction"]["selected"]]
        require((row["H"],row["retained"],row["selected"])==(old["H"],pool,sel),"parent selected IDs")
        S=[E[i] for i in sel];M=len(S)
        require(len(set(S))==M,"simple sources")
        D={str(j):max(Counter(x for e in S for x in combinations(e,j)).values(),default=0) for j in range(1,7)}
        caps={j:D[j]*mu[j] for j in D};d=Q(6*B*M,51*n)
        tau=Q(1,3);eps=Q(1,4);threshold=eps/(12*factorial(6))
        delta=sum((Q(2**(14-comb(j-1,2))*caps[str(j)],1)/(d*tau**(j-1)) for j in range(2,7)),Q(0)) if d else Q(0)
        restrict=-(-(3*M)//(4*D["1"])) if M else 0
        expected=dict(M=M,vertices=51*n,lift_edges=B*M,source_max=D,lift_caps=caps,
                      average=str(d),tau=str(tau),epsilon=str(eps),delta_upper=str(delta),
                      threshold=str(threshold),restricted_columns=restrict,
                      gate="EMPTY" if not M else "SUFFICIENT" if delta<=threshold else "NOT_QUALIFIED")
        require(row["gate"]==expected,"finite ST ledger")
    if not E:require(c["box"] is None,"empty box")
    else:
        bind=c["bindings"][0];perm=bind["permutations"][0]
        inv=[perm.index(j) for j in range(4)]
        masses=Counter(tuple(palette[row[0]][i] for i in inv) for row in cat["rows"])
        vals=[masses[tuple(p)] for p in palette]
        require(c["box"]==dict(owner=bind["owners"][0],boxes=51,free_owners=5,masses=vals,
                               transversal_count_per_box=51**5,all_transversals=51**6,
                               valid_transversals=51**6-B,max_edge_fraction=str(Q(max(vals),B)),
                               all_boxes_event_free=False),"explicit finite box census")
        # Direct literal collision check for all local forbidden assignments
        # on one genuine motif per nonempty fixture.
        labels=[]
        for v,i in enumerate(bind["owners"]):
            raw=[*c["f"][c["flags"][i][0]],*c["g"][c["flags"][i][1]]]
            labels.append([(k//2,raw[k]) for k in perm] if False else [(k//2,raw[k]) for k in bind["permutations"][v]])
        for row,plus in zip(cat["rows"],cat["signs"]):
            total=defaultdict(int)
            for v,i in enumerate(row):
                for key,val in zip(labels[v],palette[i]):total[key]+=(1 if v in plus else -1)*val
            require(all(z%5==0 for z in total.values()),"actual signed cancellation")
    return len(E)


def verify_ledger(z,mu):
    n=z["n"];w=Q(z["w"]);d0=Q(6*53838,51*n)*w/16
    C=z["source_caps"];u=int(z["u"])
    A=sum((Q(2**(14-comb(j-1,2))*mu[str(j)]*C[str(j)],1)/d0 for j in range(2,7)),Q(0))
    require(z["FORMAL_ONLY"] is True and z["external_numeric_constants_unknown"] is True
            and w>0 and n>=1 and C["5"]==C["6"]==1 and min(C.values())>=1,"formal domain")
    require(Q(z["d0"])==d0 and Q(z["A"])==A and u>=3
            and A*12*factorial(6)<=u and (u==3 or u-1<A*12*factorial(6)),"ST threshold")
    require(int(z["r0"])==max(int(z["base_r0"]),u**8),"integer threshold")
    require(Q(z["restricted_fraction"])==w/(32*n*Q(z["degree1"])),"container shrinkage")
    require((z["tau_power"],z["epsilon_power"],z["log_container_power"],z["log_factor_power"])==
            ("-1/4","-1/8","15/4",2),"asymptotic profile")
    return True
