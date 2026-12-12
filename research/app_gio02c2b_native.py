"""APP-GIO-02C.2b: actual dynG 0.3.0 CPU comparator, stable-edge churn.

Native API calls are intentionally not emulated. The optional dependency
is imported only by this comparator. A membership shadow set is used to
normalize effective assignments; its full cost is included. This is a
restricted graph comparator, not a generic MotifDelta implementation.
"""
from importlib.metadata import version
from math import comb

from app_gio02c2a_triangles import (
    TriangleResult, _validate, _max_edits, _partition, _row,
)


PIN="0.3.0"
MAX_VERTICES=1_000_000  # dense native ID domain; C(MAX_VERTICES,3) < uint64
assert comb(MAX_VERTICES,3)<2**64


class DynGTriangles:
    """One native mixed update, old/new ownership stats, sequential CPU.

    The native graph may retain isolated vertices. The shadow edge set
    is charged in timing and memory, not used to compute triangles.
    Native failure after a possible mutation poisons the adapter; this
    is NOT the atomic UNKNOWN guarantee of Mathlab.
    """
    phased=False

    def __init__(self,max_edits=64):
        import dyng
        import numpy as np
        if version("dyng")!=PIN:
            raise RuntimeError("expected pinned dynG "+PIN)
        self.max_edits=_max_edits(max_edits)
        self.dyng=dyng
        self.np=np
        self.resources=dyng.Resources.sequential()
        empty=np.empty(0,dtype=np.int32)
        self.graph=dyng.Graph.from_edges(
            empty,empty,num_vertices=1,directed=False,store_transposed=False,
            layout="compact",row_order="sorted",multi_edges="forbid",
            semantics="set",vertex_dtype="int32",edge_dtype="int64",
            resources=self.resources)
        self.tri=dyng.triangle_delta.compute(self.graph,resources=self.resources)
        assert self.tri.count==0
        self.edges=set()
        self.poisoned=False

    def _ensure_live(self):
        if self.poisoned:
            raise RuntimeError("native adapter poisoned; discard/rebuild")

    def _arrays(self,edges):
        return (self.np.asarray([u for u,v in edges],dtype=self.np.int32),
                self.np.asarray([v for u,v in edges],dtype=self.np.int32))

    def _native_update(self,removed,added):
        before=int(self.tri.count)
        batch=self.dyng.EdgeBatch(
            delete=self._arrays(removed) if removed else None,
            insert=self._arrays(added) if added else None)
        stats=self.dyng.triangle_delta.update(
            self.graph,batch,self.tri,resources=self.resources)
        assert stats.deletions==len(removed) and stats.insertions==len(added)
        assert stats.frontier_visits==len(removed)+len(added)
        assert stats.converged and not stats.fallback_used
        lost,created=int(stats.triangles_removed),int(stats.triangles_added)
        assert 0<=lost<=before and created>=0
        assert int(self.tri.count)==before-lost+created
        assert self.tri.graph_version==self.graph.version
        return lost,created,int(stats.frontier_visits)

    def apply(self,edits):
        self._ensure_live()
        _validate(edits,self.max_edits)
        if any(v>=MAX_VERTICES for u,v in edits):
            raise ValueError("outside native bounded dense vertex-ID domain")
        removed,added=_partition(edits,self.edges.__contains__)
        before=int(self.tri.count)
        lost=created=calls=visits=0
        # Both modes share exactly the same normalization.
        phases=((removed,[]),([],added)) if self.phased else ((removed,added),)
        try:
            for d,a in phases:
                if not d and not a:
                    continue
                r,c,f=self._native_update(d,a)
                if self.phased:
                    assert (not a and c==0) or (not d and r==0)
                lost+=r
                created+=c
                calls+=1
                visits+=f
            after=int(self.tri.count)
            row=_row(before,before-lost,after)
            assert row.created==created
            self.edges.difference_update(removed)
            self.edges.update(added)
        except Exception:
            # Even an assertion after native success may follow mutation.
            self.poisoned=True
            raise
        return TriangleResult("COMPLETE",(row,),dict(
            removed_edges=len(removed),added_edges=len(added),
            native_calls=calls,frontier_visits=visits,
            triangles_removed=lost,triangles_added=created,
            native_vertices=int(self.graph.num_vertices)))

    def snapshot(self):
        """Diagnostic native CSR copy, excluded from all measured regions."""
        self._ensure_live()
        u,v,_=self.graph.edges(resources=self.resources)
        directed={(int(a),int(b)) for a,b in zip(u,v)}
        assert len(directed)==len(u)==2*len(self.edges)
        assert directed==self.edges|{(b,a) for a,b in self.edges}
        return frozenset((a,b) for a,b in directed if a<b),int(self.tri.count)


class DynGPhasedTriangles(DynGTriangles):
    """Deletion-only and insertion-only native calls, at most two."""
    phased=True
