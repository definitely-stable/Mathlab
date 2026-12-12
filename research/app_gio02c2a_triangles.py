"""APP-GIO-02C.2a: simple undirected graph, stable edge identity, exact churn.

Only final assignments to canonical edges; no parallel edges, loops,
owner relocation, ordered event stream, or graph projection of arbitrary
hypergraphs. The external package is optional outside specialist CI.
"""
from dataclasses import dataclass
from math import isqrt

from app_gio02b1_factorized import CountRow
from app_gio02c1_adaptive import AdaptiveBudget
from app_gio02c1b_fused import LazyFusedCountDelta


def _edge(edge):
    if (type(edge) is not tuple or len(edge)!=2 or
            any(type(x) is not int or x<0 for x in edge) or edge[0]>=edge[1]):
        raise ValueError("edge must be canonical pair of nonnegative ints u<v")
    return edge


def edge_id(edge):
    u,v=_edge(edge)
    return v*(v-1)//2+u


def id_edge(i):
    if type(i) is not int or i<0:
        raise ValueError("nonnegative integer edge ID required")
    v=(1+isqrt(1+8*i))//2
    return i-v*(v-1)//2,v


def _validate(edits,max_edits):
    if not isinstance(edits,dict) or len(edits)>max_edits:
        raise ValueError("bounded dict of final edge assignments required")
    for e,present in edits.items():
        _edge(e)
        if type(present) is not bool:
            raise ValueError("edge assignment must be bool")


def _max_edits(n):
    if type(n) is not int or n<1:
        raise ValueError("positive edit bound required")
    return n


def _partition(edits,contains):
    removed=[]
    added=[]
    for e,present in sorted(edits.items()):
        if contains(e)!=present:
            (added if present else removed).append(e)
    return removed,added


def _row(before,preserved,after):
    assert 0<=preserved<=min(before,after)
    return CountRow(3,before,after,after-preserved,before-preserved,preserved)


@dataclass(frozen=True)
class TriangleResult:
    status: str
    rows: tuple[CountRow,...] | None
    work: dict
    reason: str | None=None


class MathlabTriangles:
    """No parallel shadow graph. Edge-to-owner translation is inside apply."""
    def __init__(self,max_edits=64,budget=AdaptiveBudget()):
        self.max_edits=_max_edits(max_edits)
        if not isinstance(budget,AdaptiveBudget):
            raise ValueError("AdaptiveBudget required")
        self.budget=budget
        self.engine=LazyFusedCountDelta((3,),max_rank=2,max_edits=max_edits)

    def apply(self,edits):
        _validate(edits,self.max_edits)
        return self.engine.apply({edge_id(e):e if p else None
                                  for e,p in edits.items()},self.budget)

    def snapshot(self):
        owners,counts=self.engine.snapshot()
        return frozenset(tuple(sorted(g)) for g in owners.values()),counts[3]


_EMPTY=frozenset()


class LocalTriangles:
    """Specialized dynamic baseline, exact deletion-first/insertion-last.

    Single adjacency index; valid input checked before writes. No refusal
    or crash/concurrency guarantee; intersection work is a cardinality
    bound, not a count of CPU operations or Python hash probes.
    """
    def __init__(self,max_edits=64):
        self.max_edits=_max_edits(max_edits)
        self.adj={}
        self.total=0

    def _contains(self,e):
        u,v=e
        return v in self.adj.get(u,_EMPTY)

    def apply(self,edits):
        _validate(edits,self.max_edits)
        removed,added=_partition(edits,self._contains)
        before=self.total
        lost=created=candidates=0
        for u,v in removed:
            a,b=self.adj[u],self.adj[v]
            candidates+=min(len(a),len(b))
            lost+=len(a & b)
            a.remove(v)
            b.remove(u)
            if not a:
                del self.adj[u]
            if not b:
                del self.adj[v]
        preserved=before-lost
        for u,v in added:
            a=self.adj.get(u,_EMPTY)
            b=self.adj.get(v,_EMPTY)
            candidates+=min(len(a),len(b))
            created+=len(a & b)
            self.adj.setdefault(u,set()).add(v)
            self.adj.setdefault(v,set()).add(u)
        self.total=preserved+created
        return TriangleResult("COMPLETE",(_row(before,preserved,self.total),),
            dict(removed_edges=len(removed),added_edges=len(added),
                 intersections=len(removed)+len(added),candidate_bound=candidates))

    def snapshot(self):
        return frozenset((u,v) for u,ns in self.adj.items() for v in ns if u<v),self.total


class NetworkXTriangles:
    """External STATIC triangle-count routine, adapted to full churn.

    Recount the intersection after all effective deletes and the final
    graph after all effective inserts. Skip an empty phase, reuse the
    known count. This is not a dynamic NetworkX algorithm.
    """
    def __init__(self,max_edits=64):
        import networkx as nx
        self.max_edits=_max_edits(max_edits)
        self.nx=nx
        self.graph=nx.Graph()
        self.total=0

    def _count(self):
        n=sum(self.nx.triangles(self.graph).values())
        assert n%3==0
        return n//3

    def apply(self,edits):
        _validate(edits,self.max_edits)
        removed,added=_partition(edits,lambda e:self.graph.has_edge(*e))
        before=self.total
        self.graph.remove_edges_from(removed)
        # Match the edge-induced vertex domain; do not retain tombstones.
        for u in {u for e in removed for u in e}:
            if self.graph.degree(u)==0:
                self.graph.remove_node(u)
        preserved=self._count() if removed else before
        self.graph.add_edges_from(added)
        self.total=self._count() if added else preserved
        return TriangleResult("COMPLETE",(_row(before,preserved,self.total),),
            dict(removed_edges=len(removed),added_edges=len(added),
                 static_counts=int(bool(removed))+int(bool(added))))

    def snapshot(self):
        return frozenset(tuple(sorted(e)) for e in self.graph.edges),self.total
