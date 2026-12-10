"""Independent conditional palette, forest, and full expectation tests."""
from fractions import Fraction
from pathlib import Path
from hashlib import sha256
from itertools import combinations
from tempfile import TemporaryDirectory
import json
import random
import unittest

from gio_generalized_gq import model
from frontier_c3_conflict_palette import palette
from frontier_c3_exceptional_mass import flow_table, signs, compile_native as compile_events, event_census
from frontier_c3_anchored_motif_census import compile_native as compile_census, census
from frontier_c3_conditional_flow import (compile_native,histogram,plan,universe,global_universe,
    brute_histogram,literal_final)
from frontier_c3_w38_progressive import frozen
from frontier_c3_incremental import Prefix, certificate as incremental, _vector
from test_frontier_c3_minimal_cover import rows
from test_frontier_c3_exceptional_mass import from_edges

P=palette()


def receipt(name,S,events,q,**extra):
    if q["status"]!="COMPLETE":raise ArithmeticError("incomplete receipt")
    from frontier_c3_conditional_flow import DEN
    out=Path("frontier-output/conditional-flow");out.mkdir(parents=True,exist_ok=True)
    payload=dict(schema="frontier-c3-conditional-flow-v1",supports=S,events=events,
                 initial=str(q["initial"]),final=str(q["final"]),scale=DEN,
                 assignment=q["assignment"],steps=q["steps"],literal=q["literal"],
                 nodes=q["nodes"],solves=q["solves"],checks=q["checks"],scope=q["scope"],**extra)
    data=(json.dumps(payload,sort_keys=True,separators=(",",":"))+"\n").encode()
    (out/(name+".json")).write_bytes(data)
    print("RECEIPT",name,sha256(data).hexdigest(),len(data),flush=True)


class FrontierC3ConditionalFlow(unittest.TestCase):
    def test_histograms_and_conservation(self):
        cases=[((0,1,4,5),(0,1,4,6),(0,2,4,5),(0,2,4,6)),
               ((0,1,4,5),(2,3,6,7),(0,2,4,6),(1,3,5,7))]
        cyc=[(j,(j+1)%6) for j in range(6)]
        cases.append(from_edges(cyc,cyc))
        rng=random.Random(947)
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for S in cases:
                m=len(S);dim=max(c for s in S for c in s)+1;split=dim//2
                for s,w in flow_table(S)["counts"].items():
                    e=(tuple(range(m)),s,w)
                    h=histogram(exe,dim,split,S,e,{},0)
                    self.assertEqual(sum(h["counts"]),w)
                    # Follow positive branches so the partial tests are nontrivial.
                    fixed={};previous=w
                    for i in range(m-1):
                        z=histogram(exe,dim,split,S,e,fixed,i)
                        self.assertEqual(sum(z["counts"]),previous)
                        if m-i<=3:
                            self.assertEqual(z["counts"],brute_histogram(S,e,fixed,i))
                        positive=[j for j,c in enumerate(z["counts"]) if c]
                        j=rng.choice(positive) if positive else 0
                        fixed[i]=j;previous=z["counts"][j]
                    z=histogram(exe,dim,split,S,e,fixed,m-1)
                    self.assertEqual(sum(z["counts"]),previous)
                    self.assertEqual(z["counts"],brute_histogram(S,e,fixed,m-1))
                    bad=dict(fixed);bad[0]=(bad[0]+1)%51
                    self.assertEqual(histogram(exe,dim,split,S,e,bad,m-1)["counts"],
                                     brute_histogram(S,e,bad,m-1))
            S=cases[0];e=(tuple(range(4)),signs(4)[0],next(iter(flow_table(S)["counts"].values())))
            h=histogram(exe,8,4,S,e,{},0)
            self.assertEqual(histogram(exe,8,4,S,e,{},0,node_cap=h["nodes"])["counts"],h["counts"])
            if h["nodes"]:
                self.assertEqual(histogram(exe,8,4,S,e,{},0,node_cap=h["nodes"]-1)["status"],"UNKNOWN")
            self.assertEqual(histogram(exe,8,4,S,e,{},0,solve_cap=0)["status"],"UNKNOWN")

    def test_locked_positive_terminal_and_empty_histogram(self):
        import subprocess
        S=((0,1,4,5),(0,1,4,6),(0,2,4,5),(0,2,4,6))
        s=(0,3);j=P.index((1,1,1,1));e=(tuple(range(4)),s,flow_table(S)["counts"][s])
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            q=plan(exe,8,4,S,(e,),fixed={i:j for i in range(4)})
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["initial"],1);self.assertEqual(q["final"],1)
            self.assertEqual(q["steps"],());self.assertEqual(q["literal"],1)
            z=subprocess.run([str(exe),"100","100","100"],input="4 8 4 0 0 0\n",
                             text=True,capture_output=True,timeout=10)
            self.assertNotEqual(z.returncode,0);self.assertIn("exactly one event",z.stderr)

    def test_disconnected_residual_and_cross_word(self):
        # Original event connected; removal of fixed owners can split free graph.
        S=((0,1,6,7),(2,3,8,9),(0,1,6,10),(2,4,7,8),(3,5,9,11),(4,5,10,11))
        coord=(0,1,63,64,65,66,67,68,95,96,126,127)
        T=tuple(tuple(coord[c] for c in s) for s in S)
        j=P.index((1,1,1,1));s=(0,1,5);w=flow_table(T)["counts"][s]
        e=(tuple(range(6)),s,w)
        with TemporaryDirectory() as work:
            exe=compile_native(work)
            for f in ({0:j,2:j,4:j},{0:j,1:j,2:j,3:j},{0:j,1:j,2:j,3:j,4:j}):
                p=next(i for i in range(6) if i not in f)
                self.assertEqual(histogram(exe,128,67,T,e,f,p)["counts"],brute_histogram(T,e,f,p))

    def test_global_small_and_caps(self):
        g=model("W32","correlated");dim,S=rows(g,12);split=g["aP"]
        with TemporaryDirectory() as work:
            exe=compile_native(work);c=compile_census(work)
            events=global_universe(c,dim,split,S)
            self.assertIsNotNone(events)
            self.assertEqual(len(events),955)
            # Independent JS full-subset census: 5 four-owner and 94 six-owner sets.
            self.assertEqual(sum(len(ids)==4 for ids,s,w in events),15)
            self.assertEqual(sum(len(ids)==6 for ids,s,w in events),940)
            q=plan(exe,dim,split,S,events)
            self.assertEqual(q["status"],"COMPLETE")
            self.assertEqual(q["initial"],Fraction(143384767,17596287801))
            self.assertLess(q["initial"],1);self.assertEqual(q["final"],0)
            old=Prefix(dim)
            for i,j in enumerate(q["assignment"]):self.assertTrue(old.append(i,S[i],P[j])["accepted"])
            # Independent full literal subset uniqueness, not only incremental Prefix.
            cols=[_vector(dim,s,P[j]) for s,j in zip(S,q["assignment"])]
            for k in (1,2,3):
                sums=[tuple(sum(cols[i][c] for i in ids)%5 for c in range(dim))
                      for ids in combinations(range(len(S)),k)]
                self.assertEqual(len(sums),len(set(sums)))
            receipt("w32-12-global",S,events,q,qualification="FULL_SMALL_GLOBAL_EXACT",dim=dim,split=split)
            for kw in (dict(event_cap=0),dict(solve_cap=0),dict(node_cap=0)):
                self.assertEqual(plan(exe,dim,split,S,events,**kw)["status"],"UNKNOWN")
            self.assertEqual(plan(exe,dim,split,S,events,node_cap=q["nodes"],solve_cap=q["solves"])["assignment"],q["assignment"])
            # Fixed owners are never changed; even nonzero objective is valid.
            fixed={0:0,1:3}
            z=plan(exe,dim,split,S,events,fixed=fixed)
            self.assertEqual(z["status"],"COMPLETE")
            self.assertEqual(z["assignment"][:2],(0,3))
            self.assertLessEqual(z["final"],z["initial"])
            print("GLOBAL",json.dumps(dict(n=len(S),events=len(events),initial=str(q["initial"]),
                  final=str(q["final"]),steps=len(q["steps"]),nodes=q["nodes"],solves=q["solves"],
                  assignment=q["assignment"])),flush=True)

    def test_genuine_fixed_and_constructive_all_palette(self):
        g,I=frozen();w33=next(x for x in incremental()["fixtures"] if x["kind"]=="W33")["palette_indices"]
        cases=[(model("W33","correlated"),79,w33,2),(g,768,I,0)]
        with TemporaryDirectory() as work:
            exe=compile_native(work);c=compile_census(work);ev=compile_events(work)
            for g,n,I,mass in cases:
                dim,S=rows(g,n+1);split=g["aP"];I=tuple(I[:n])
                q=census(c,dim,split,S);events=universe(q)
                z=plan(exe,dim,split,S,events,fixed=dict(enumerate(I)),leave=n)
                self.assertEqual(z["status"],"COMPLETE")
                self.assertEqual(z["initial"],Fraction(mass,51));self.assertEqual(z["final"],z["initial"])
                old=event_census(ev,dim,split,S,I)
                self.assertEqual(z["literal"],tuple(sum(x) for x in old["counts"]))
                if n==768:
                    u=plan(exe,dim,split,S,events,prefer=I+(0,),leave=n)
                    self.assertEqual(u["status"],"COMPLETE")
                    self.assertEqual(u["initial"],q["expected"])
                    self.assertLess(51*u["initial"],1)
                    self.assertEqual(u["final"],0);self.assertEqual(u["literal"],(0,)*51)
                    # Independent old-only pair check: report, do not claim a new certified prefix.
                    seen={};collision=None
                    for i in range(n):
                        a=_vector(dim,S[i],P[u["assignment"][i]])
                        for j in range(i):
                            b=_vector(dim,S[j],P[u["assignment"][j]])
                            v=tuple((x+y)%5 for x,y in zip(a,b))
                            if v in seen:
                                collision=(seen[v],(j,i));break
                            seen[v]=(j,i)
                        if collision:break
                    # Explicit falsifier to any claim of old-only preservation.
                    self.assertIsNotNone(collision)
                    a,b=collision
                    self.assertEqual(len(set(a+b)),4)
                    self.assertEqual(literal_final(S,((tuple(sorted(a+b)),tuple(i for i,v in enumerate(sorted(a+b)) if v in (a if min(a+b) in a else b)),0),),u["assignment"]),1)
                    receipt("w38-768-anchor",S,events,u,qualification="ANCHORED_ONLY_OLD_PAIR_COLLISION",
                            dim=dim,split=split,leave=n,preference=I+(0,),old_pair_collision=collision)
                    print("ANCHOR_PLAN",json.dumps(dict(n=n,events=len(events),initial=str(u["initial"]),
                      final=str(u["final"]),steps=len(u["steps"]),nodes=u["nodes"],solves=u["solves"],
                      checks=u["checks"],changed=sum(x!=y for x,y in zip(I,u["assignment"])),
                      old_pair_collision=collision,old_pair_checked=len(seen))),flush=True)
                print("FIXED",json.dumps(dict(n=n,mass=mass,initial=str(z["initial"]),nodes=z["nodes"],
                      solves=z["solves"],checks=z["checks"])),flush=True)


if __name__=="__main__":unittest.main()
