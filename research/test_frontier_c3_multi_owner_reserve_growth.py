"""Five/six real W38 anchors, exact projections and conditional optimization."""
from copy import deepcopy
from itertools import combinations,product
from math import prod
from pathlib import Path
from tempfile import TemporaryDirectory
import json
import os
import random
import unittest

from frontier_c3_multi_owner_reserve_growth import (
    digest,conditional_matrix,extend,first_tuple,optimize,audit_pairs,spectrum_samples)
from frontier_c3_generalized_sparse_obstruction import (
    compile_sparse,project_classes,high_rank_oracle,audit_witnesses,qualify,essential)
from frontier_c3_generalized_product_certificate import graph,validate,domain_mask,audit
from frontier_c3_generalized_product_cover import certify
from frontier_c3_anchored_motif_census import compile_native as cc
from frontier_c3_w38_verifier import compile_native as cv
from frontier_c3_forbidden_spectrum import compile_native as cs
from frontier_c3_guarded_recoloring_hosted import rows
from frontier_c3_w38_progressive import frozen

PARENT=((1,2,3,4,6,7,9,10,12,13,14,16,17,19,20,22,24,25,26,27,29,30,32,34,35,36,37,39,40,42,44,46,47,48,49,50),
        (1,3,5,6,8,11,13,14,16,17,20,25,26,29,32,34,35,36,37,39,44,46,48,50),
        (0,2,4,7,9,10,12,15,18,19,22,23,24,25,27,28,29,30,31,32,33,34,36,38,40,41,42,43,44,45,46,47,48,49),
        (0,1,3,6,9,12,13,16,19,22,24,25,26,29,32,34,35,36,37,41,43,44,45,46,48))
PARENT_COUNTS="cb2381c79327271823d6a0f65579a6110e77d5ac4fdaf0b2b8fc4252cd62b163"
PARENT_ASSIGN="8df447f3b224006e7e239245e08a5d82dce920bb718224acfd70452e7571b6fc"
PARENT_SUPPORTS="5e961903608464c7b8c4432919c82373e93e41d1273da51a3ba67741ccbc8f18"


def subsets(d):
    return tuple(tuple(p for i,p in enumerate(d) if m>>i&1) for m in range(1,1<<len(d)))


def safe(E,D):
    V={51*j+p for j,d in enumerate(D) for p in d}
    return not any(set(e)<=V for e in E)


class FrontierC3MultiOwnerGrowth(unittest.TestCase):
    def test_conditional_pair_literal(self):
        rng=random.Random(934)
        for k in (3,4,5,6):
            D=((0,1,2),)*k
            pool=[tuple(51*j+rng.randrange(3) for j in a)
                  for h in range(2,k+1) for a in combinations(range(k),h)]
            for _ in range(5):
                E=tuple(sorted(set(rng.sample(pool,min(12,len(pool)))),key=lambda e:(len(e),e)))
                first=first_tuple(D,E);self.assertEqual(first["status"],"COMPLETE")
                M=first["domains"];self.assertIsNotNone(M)
                for i,j in combinations(range(k),2):
                    R=conditional_matrix(D,E,M,i,j)
                    for p,q in product(range(3),repeat=2):
                        U=list(M);U[i]=(p,);U[j]=(q,)
                        self.assertEqual(bool(R[p]>>q&1),safe(E,U))
                    # Exact independent product over all nonempty local subsets.
                    from frontier_c3_multi_anchor_reserve import rectangle
                    a=rectangle(R)
                    best=0
                    for p,q in product(subsets(D[i]),subsets(D[j])):
                        U=list(M);U[i]=p;U[j]=q
                        if safe(E,U):best=max(best,len(p)*len(q))
                    self.assertEqual(a["area"],best)
                q=optimize(D,E,M,attempts=4,pair_calls=10)
                self.assertGreaterEqual(q["lower"],q["coordinate"])
                self.assertTrue(safe(E,q["domains"]))
                self.assertEqual(audit_pairs(D,E,json.loads(json.dumps(q)))["complete"],len(q["receipts"]))
                bad=deepcopy(q);bad["receipts"][0]["matrix_sha256"]="x"
                with self.assertRaises(ArithmeticError):audit_pairs(D,E,bad)
                z=optimize(D,E,M,attempts=0,pair_calls=2,pair_cap=0)
                self.assertEqual(z["lower"],z["coordinate"])
                self.assertEqual(audit_pairs(D,E,z)["unknown"],len(z["receipts"]))

    def test_real_growth(self):
        g,I=frozen();dim,S=rows(g,431);I=tuple(I[:425]);split=g["aP"]
        self.assertEqual(digest(I),PARENT_ASSIGN)
        self.assertEqual(digest(S[:429]),PARENT_SUPPORTS)
        lp=os.environ.get("FRONTIER_MULTI_OWNER_LP")=="1"
        out=Path("frontier-output/multi-owner-growth");out.mkdir(parents=True,exist_ok=True)
        with TemporaryDirectory() as work:
            c,v,s=cc(work),cv(work),cs(work)
            q=qualify(c,v,work,dim,split,S,I)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(len(q["counts"]),432)
            C=q["counts"];W=q["witnesses"]
            self.assertEqual(digest(project_classes(C,(0,1,2,3))),PARENT_COUNTS)
            # Direct independent fixed complement oracle for all newly
            # possible ranks 5/6 (<=1 fixed owner). Specialist additionally
            # checks rank4 on all 15 scopes with unfiltered exact joins.
            higher=tuple((key,row) for key,row in C if key[0].bit_count()>=5)
            h=high_rank_oracle(dim,split,S,I,higher)
            self.assertEqual(h["status"],"COMPLETE");self.assertEqual(h["classes"],70)
            checks=[]
            if lp:
                for subset in combinations(range(6),4):
                    m=sum(1<<j for j in subset)
                    sub=tuple((key,row) for key,row in C if key[0]==m)
                    z=high_rank_oracle(dim,split,S,I,sub)
                    self.assertEqual(z["status"],"COMPLETE")
                    self.assertEqual(z["classes"],10);checks.append((subset,z))
            # All five-anchor restrictions, independently rooted census
            # with omitted support absent, not a marginal of full tensor.
            projections=[]
            for subset in combinations(range(6),5):
                if not lp and subset!=(0,1,2,3,4):continue
                U=S[:425]+tuple(S[425+j] for j in subset)
                z=compile_sparse(c,dim,split,U,I)
                self.assertEqual(z["status"],"COMPLETE")
                self.assertEqual(project_classes(C,subset),z["counts"])
                projections.append(dict(subset=subset,digest=digest(z["counts"]),events=z["events"],work=z["work"]))
            prior=PARENT;prior_upper=793600;results=[]
            for k in (5,6):
                subset=tuple(range(k));U=S[:425+k]
                counts=project_classes(C,subset);wit=tuple((key,row) for key,row in W if key[0]<(1<<k))
                # Prefix masks remain identical under restriction.
                checked=audit_witnesses(dim,U,I,json.loads(json.dumps(counts)),json.loads(json.dumps(wit)))
                D,E=graph(counts,k);raw,profile=essential(counts,k)
                self.assertEqual(E,tuple(e for e in raw if len(e)>1))
                initial=extend(D,E,prior)
                x=optimize(D,E,initial,attempts=120 if lp else 12,
                           pair_calls=60 if lp else 10,pair_cap=200000 if lp else 10000)
                self.assertEqual(x["status"],"COMPLETE")
                pa=audit_pairs(D,E,json.loads(json.dumps(x)))
                self.assertGreater(x["lower"],0);self.assertGreaterEqual(x["lower"],x["initial"])
                z=certify(D,E,x["domains"],node_cap=31 if lp else 3,
                          lattice_cap=512 if lp else 32,proposer="lp" if lp else "greedy")
                a=audit(D,E,json.loads(json.dumps(z)))
                self.assertEqual(a["status"],"VALID")
                self.assertGreaterEqual(z["lower"],x["lower"])
                # Prefix projection gives another upper bound by multiplying
                # by the count of individually allowed new values. The
                # k=5 inherited bound relies on separately qualified #933.
                bound=min(z["upper"],prior_upper*len(D[-1]))
                self.assertLessEqual(z["lower"],bound)
                B=z["domains"]
                ps=[tuple(d[0] for d in B),tuple(d[-1] for d in B)]
                seq=spectrum_samples(s,dim,U,I,counts,ps)
                self.assertEqual(seq["status"],"COMPLETE")
                # If an essential high-rank tuple occurs, every proper
                # subset is safe. Check exact final spectrum on that scope.
                falsifiers=[]
                for rank in range(4,k+1):
                    edge=next((e for e in E if len(e)==rank),None)
                    if edge is None:continue
                    sub=tuple(v//51 for v in edge);p=tuple(v%51 for v in edge)
                    V=S[:425]+tuple(S[425+j] for j in sub)
                    r=spectrum_samples(s,dim,V,I,project_classes(counts,sub),(p,))
                    self.assertEqual(r["status"],"COMPLETE")
                    self.assertGreater(sum(r["samples"][0]["counts"][-1][p[-1]]),0)
                    falsifiers.append(dict(edge=edge,receipt=r))
                entry=dict(anchors=k,counts=counts,witnesses=wit,witness_checks=checked,
                           unary=tuple(map(len,D)),raw_by_rank=profile,
                           essential_by_rank=tuple(sum(len(e)==j for e in raw) for j in range(1,7)),
                           extension=initial,optimization=x,pair_audit=pa,certificate=z,audit=a,
                           upper=bound,inherited_upper=prior_upper*len(D[-1]),
                           sequential=seq,falsifiers=falsifiers)
                results.append(entry)
                print("GROWTH",json.dumps(dict(k=k,unary=entry["unary"],raw=profile,
                      essential=entry["essential_by_rank"],witnesses=checked,
                      initial=x["initial"],coordinate=x["coordinate"],pair=x["lower"],pair_audit=pa,
                      lower=z["lower"],upper=bound,own_upper=z["upper"],sizes=list(map(len,B)),
                      audit=a,falsifiers=[x["edge"] for x in falsifiers],
                      sequential_work=sum(x["work"] for x in seq["samples"]))),flush=True)
                prior=B;prior_upper=bound
            receipt=dict(parent=q,projections=projections,high_rank=h,rank4=checks,results=results)
            (out/"w38-425-growth.json").write_text(json.dumps(receipt,separators=(",",":"),sort_keys=True)+"\n")
            print("GROWTH_COMPILER",json.dumps({key:q[key] for key in ("events","work","targets","tuples","matched",
                        "outside_reject","private_reject","peak_half","essential_by_rank")}|{"oracle":h,"rank4":len(checks),
                        "projections":len(projections)}),flush=True)


if __name__=="__main__":unittest.main()
