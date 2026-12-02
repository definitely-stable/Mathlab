import Gio003F12B

/-! G6-F13-A: genuine unselected FULL/CORE graphs, deterministic LOW
trimming, and exact transfer of F11 survival to actual adjacency.
Candidate until exact-head kernel acceptance. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F13A

open MeasureTheory ProbabilityTheory Set
open scoped BigOperators
open Mathlab.GIO003.G6F9 Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11
open Mathlab.GIO003.G6F12A Mathlab.GIO003.G6F12B

/-- A fixed classical finite degree, independent of presentation of the
decidability instance. -/
noncomputable def degreeN {V : Type*} [Fintype V] (G : SimpleGraph V) (v : V) : ℕ :=
  (G.neighborSet v).ncard

/-- Bridge to any explicit neighborhood Fintype, without requiring
definitional equality of two distinct enumeration instances. -/
theorem degreeN_eq_degree {V : Type*} [Fintype V] (G : SimpleGraph V) (v : V)
    [Fintype (G.neighborSet v)] : degreeN G v = G.degree v := by
  exact G.ncard_neighborSet v

theorem degree_mono {V : Type*} [Fintype V] (G H : SimpleGraph V)
    (h : G ≤ H) (v : V) : degreeN G v ≤ degreeN H v := by
  classical
  simp only [degreeN_eq_degree]
  exact SimpleGraph.degree_le_of_le h

theorem degree_zero_of_no_neighbor {V : Type*} [Fintype V]
    (G : SimpleGraph V) (v : V) (h : ∀ w, ¬ G.Adj v w) : degreeN G v = 0 := by
  classical
  rw [degreeN_eq_degree, ← G.card_neighborFinset_eq_degree]
  have he : G.neighborFinset v = ∅ := by
    ext w
    simp [G.mem_neighborFinset, h w]
  rw [he]
  simp

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- Unselected graph of the actual retained source flags. No cut or
priority assumptions. Both coordinates must change. -/
def hostGraph (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : SimpleGraph (X × Y) where
  Adj v w := v.1 ≠ w.1 ∧ v.2 ≠ w.2 ∧
    ∃ a : Owner C, labelsMatch C f g a v w
  symm := by
    constructor
    intro v w h
    obtain ⟨hx,hy,a,ha⟩ := h
    exact ⟨Ne.symm hx,Ne.symm hy,a,labels_match_symm C f g a v w ha⟩
  loopless := by
    constructor
    intro v h
    exact h.1 rfl

def ownerLift {C A : Finset (P × L)} (hCA : C ⊆ A)
    (a : Owner C) : Owner A := ⟨a.val,hCA a.property⟩

theorem owner_lift_injective {C A : Finset (P × L)} (hCA : C ⊆ A) :
    Function.Injective (ownerLift hCA) := by
  intro a b h
  exact Subtype.ext (congrArg (fun z : Owner A => z.val) h)

theorem host_mono {C A : Finset (P × L)} (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y) :
    hostGraph C f g ≤ hostGraph A f g := by
  intro v w h
  obtain ⟨hx,hy,a,ha⟩ := h
  exact ⟨hx,hy,ownerLift hCA a,ha⟩

theorem selected_subgraph_host (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    physicalGraph C f g ω ≤ hostGraph C f g := by
  intro v w h
  obtain ⟨a,hs,hm⟩ := h
  have hc := selected_edge_cuts C f g ω a v w hs hm
  refine ⟨?_,?_,a,hm⟩
  · intro he
    exact hc.1 (congrArg (fun x => bit (ω.2.1 x)) he)
  · intro he
    exact hc.2 (congrArg (fun y => bit (ω.2.2 y)) he)

theorem owner_lift_adj {C A : Finset (P × L)} (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y) (a b : Owner C)
    (h : (ownerGraph C f g).Adj a b) :
    (ownerGraph A f g).Adj (ownerLift hCA a) (ownerLift hCA b) := by
  exact ⟨fun he => h.1 (owner_lift_injective hCA he),h.2⟩

theorem owner_degree_mono {C A : Finset (P × L)} (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y) (a : Owner C) :
    degreeN (ownerGraph C f g) a ≤
      degreeN (ownerGraph A f g) (ownerLift hCA a) := by
  classical
  simp only [degreeN_eq_degree]
  rw [← (ownerGraph C f g).card_neighborFinset_eq_degree,
    ← (ownerGraph A f g).card_neighborFinset_eq_degree]
  apply Finset.card_le_card_of_injOn (ownerLift hCA)
  · intro b hb
    exact ((ownerGraph A f g).mem_neighborFinset _ _).mpr
      (owner_lift_adj hCA f g a b (((ownerGraph C f g).mem_neighborFinset a b).mp hb))
  · intro b _ c _ h
    exact owner_lift_injective hCA h

/-- Frozen FULL pruning: every physical rectangle corner is light and
the original owner's FULL conflict degree is small. For true pair
labels, each rectangle corner is incident to one of the two diagonals. -/
def lightRectangle (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D : ℕ) (a : P × L) : Prop :=
  ∀ x ∈ f a.1, ∀ y ∈ g a.2, degreeN (hostGraph A f g) (x,y) ≤ D

noncomputable def lowCore (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) : Finset (P × L) := by
  classical
  exact A.filter (fun a => lightRectangle A f g D a ∧
    ∀ h : a ∈ A, degreeN (ownerGraph A f g) ⟨a,h⟩ ≤ K)

theorem mem_low_core (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) (a : P × L) :
    a ∈ lowCore A f g D K ↔ a ∈ A ∧ lightRectangle A f g D a ∧
      ∀ h : a ∈ A, degreeN (ownerGraph A f g) ⟨a,h⟩ ≤ K := by
  classical
  simp only [lowCore, Finset.mem_filter]

theorem low_core_subset (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) : lowCore A f g D K ⊆ A :=
  fun a ha => ((mem_low_core A f g D K a).mp ha).1

/-- Exact equivalence of rectangle pruning and the source F3 rule
"no owner diagonal touching a frozen FULL heavy vertex". -/
theorem light_rectangle_iff_edges (A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (D : ℕ) (a : Owner A)
    (hf : (f a.val.1).card = 2) (hg : (g a.val.2).card = 2) :
    lightRectangle A f g D a.val ↔
      ∀ v w : X × Y, labelsMatch A f g a v w →
        degreeN (hostGraph A f g) v ≤ D ∧ degreeN (hostGraph A f g) w ≤ D := by
  constructor
  · intro h v w hvw
    obtain ⟨hx,hy⟩ := hvw
    exact ⟨h v.1 (by rw [hx]; simp) v.2 (by rw [hy]; simp),
      h w.1 (by rw [hx]; simp) w.2 (by rw [hy]; simp)⟩
  · intro h x hx y hy
    obtain ⟨x0,x1,_,hfx⟩ := Finset.card_eq_two.mp hf
    obtain ⟨y0,y1,_,hgy⟩ := Finset.card_eq_two.mp hg
    rw [hfx] at hx
    rw [hgy] at hy
    simp only [Finset.mem_insert, Finset.mem_singleton] at hx hy
    -- Keep all four original corner names. Substitution by rfl can
    -- eliminate the enumerated labels instead of the queried x,y.
    rcases hx with hx | hx <;> rcases hy with hy | hy
    · rw [hx,hy]
      exact (h (x0,y0) (x1,y1) ⟨hfx,hgy⟩).1
    · rw [hx,hy]
      exact (h (x0,y1) (x1,y0) ⟨hfx,hgy.trans (Finset.pair_comm _ _)⟩).1
    · rw [hx,hy]
      exact (h (x1,y0) (x0,y1) ⟨hfx.trans (Finset.pair_comm _ _),hgy⟩).1
    · rw [hx,hy]
      exact (h (x1,y1) (x0,y0)
        ⟨hfx.trans (Finset.pair_comm _ _),hgy.trans (Finset.pair_comm _ _)⟩).1

/-- The actual trimmed graph has degree at most D at every vertex;
heavy FULL vertices become isolated, not artificially relabeled. -/
theorem low_host_degree_bound (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) (v : X × Y) :
    degreeN (hostGraph (lowCore A f g D K) f g) v ≤ D := by
  by_cases hv : degreeN (hostGraph A f g) v ≤ D
  · exact le_trans (degree_mono _ _ (host_mono (low_core_subset A f g D K) f g) v) hv
  · have hn : ∀ w, ¬ (hostGraph (lowCore A f g D K) f g).Adj v w := by
      intro w hw
      obtain ⟨_,_,a,ha⟩ := hw
      have hl := ((mem_low_core A f g D K a.val).mp a.property).2.1
      obtain ⟨hx,hy⟩ := ha
      exact hv (hl v.1 (by rw [hx]; simp) v.2 (by rw [hy]; simp))
    rw [degree_zero_of_no_neighbor _ v hn]
    omega

theorem low_owner_degree_bound (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) (a : Owner (lowCore A f g D K)) :
    degreeN (ownerGraph (lowCore A f g D K) f g) a ≤ K := by
  have hCA := low_core_subset A f g D K
  exact le_trans (owner_degree_mono hCA f g a)
    (((mem_low_core A f g D K a.val).mp a.property).2.2 (hCA a.property))

theorem low_selected_degree_bound (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ)
    (ω : Sample (X := X) (Y := Y) (lowCore A f g D K)) (v : X × Y) :
    degreeN (physicalGraph (lowCore A f g D K) f g ω) v ≤ D :=
  le_trans (degree_mono _ _ (selected_subgraph_host _ f g ω) v)
    (low_host_degree_bound A f g D K v)

theorem low_selected_max_degree (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ)
    (ω : Sample (X := X) (Y := Y) (lowCore A f g D K))
    [DecidableRel (physicalGraph (lowCore A f g D K) f g ω).Adj] :
    (physicalGraph (lowCore A f g D K) f g ω).maxDegree ≤ D := by
  apply SimpleGraph.maxDegree_le_of_forall_degree_le
  intro v
  have h := low_selected_degree_bound A f g D K ω v
  simpa only [degreeN_eq_degree] using h

/-- Actual adjacency as a measurable event on the one fixed sample. -/
def adjacencyEvent (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (v w : X × Y) : Set (Sample (X := X) (Y := Y) C) :=
  {ω | (physicalGraph C f g ω).Adj v w}

theorem adjacency_event_measurable (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (v w : X × Y)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    MeasurableSet (adjacencyEvent C f g v w) := by
  classical
  have he : adjacencyEvent C f g v w =
      ⋃ a : Owner C, if labelsMatch C f g a v w then selectedEvent C f g a else ∅ := by
    ext ω
    simp only [adjacencyEvent, Set.mem_setOf_eq, Set.mem_iUnion]
    change (∃ a : Owner C, ownerSelected C f g ω a ∧ labelsMatch C f g a v w) ↔ _
    constructor
    · rintro ⟨a,hs,hm⟩
      exact ⟨a,by simpa [hm] using (show ω ∈ selectedEvent C f g a from hs)⟩
    · rintro ⟨a,ha⟩
      by_cases hm : labelsMatch C f g a v w
      · have hmem : ω ∈ selectedEvent C f g a := by
          simpa only [if_pos hm] using ha
        change ownerSelected C f g ω a at hmem
        exact ⟨a,hmem,hm⟩
      · simp [hm] at ha
  rw [he]
  apply MeasurableSet.iUnion
  intro a
  split_ifs
  · exact selected_event_measurable C f g a (hf a) (hg a)
  · exact MeasurableSet.empty

def physicalPathEvent (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n : ℕ} (x : Fin (n+1) → X) (y : Fin (n+1) → Y) :
    Set (Sample (X := X) (Y := Y) C) :=
  {ω | ∀ i : Fin n, (physicalGraph C f g ω).Adj
    (x i.castSucc,y i.castSucc) (x i.succ,y i.succ)}

theorem physical_path_event_measurable (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n : ℕ} (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    MeasurableSet (physicalPathEvent C f g x y) := by
  have he : physicalPathEvent C f g x y =
      ⋂ i : Fin n, adjacencyEvent C f g (x i.castSucc,y i.castSucc) (x i.succ,y i.succ) := by
    ext ω
    simp [physicalPathEvent, adjacencyEvent]
  rw [he]
  exact MeasurableSet.iInter (fun i => adjacency_event_measurable C f g _ _ hf hg)

/-- The path event on the actual graph equals the F11 owner event,
not just a lower bound via a synthetic path. -/
theorem physical_path_event_exact (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n : ℕ} (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    (o : Fin n → Owner C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hfx : ∀ i, f (o i).val.1 = {x i.castSucc,x i.succ})
    (hgy : ∀ i, g (o i).val.2 = {y i.castSucc,y i.succ}) :
    physicalPathEvent C f g x y = survivalEvent C f g x y o := by
  rw [survival_event_exact C f g x y o hfx hgy]
  ext ω
  constructor
  · intro h i
    obtain ⟨a,hs,hm⟩ := h i
    have ho : labelsMatch C f g (o i) (x i.castSucc,y i.castSucc) (x i.succ,y i.succ) :=
      ⟨hfx i,hgy i⟩
    have he := physical_edge_owner_unique C f g hfi hgi a (o i) _ _ hm ho
    exact he ▸ hs
  · intro h i
    exact ⟨o i,h i,hfx i,hgy i⟩

theorem physical_path_probability (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n K : ℕ} (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    (o : Fin n → Owner C) (hx : Function.Injective x) (hy : Function.Injective y)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hfx : ∀ i, f (o i).val.1 = {x i.castSucc,x i.succ})
    (hgy : ∀ i, g (o i).val.2 = {y i.castSucc,y i.succ})
    [DecidableRel (ownerGraph C f g).Adj]
    (hK : ∀ a : Owner C, degreeN (ownerGraph C f g) a ≤ K) :
    ENNReal.ofReal ((1 / ((K : ℝ)+1)) ^ n) * (half ^ n * half ^ n) ≤
      selectorLaw C (physicalPathEvent C f g x y) := by
  rw [physical_path_event_exact C f g x y o hfi hgi hfx hgy]
  apply proper_path_survival_degree_bound C f g x y hx hy o hfx hgy
  intro a
  simpa only [degreeN_eq_degree] using hK a

/-- Closed LOW corollary: no assumed degree bound on the selected
graph or trimmed owner graph; both are derived from frozen pruning. -/
theorem low_physical_path_probability (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) {n : ℕ}
    (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    (o : Fin n → Owner (lowCore A f g D K))
    (hx : Function.Injective x) (hy : Function.Injective y)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hfx : ∀ i, f (o i).val.1 = {x i.castSucc,x i.succ})
    (hgy : ∀ i, g (o i).val.2 = {y i.castSucc,y i.succ}) :
    ENNReal.ofReal ((1 / ((K : ℝ)+1)) ^ n) * (half ^ n * half ^ n) ≤
      selectorLaw (lowCore A f g D K)
        (physicalPathEvent (lowCore A f g D K) f g x y) := by
  classical
  exact physical_path_probability _ f g x y o hx hy hfi hgi hfx hgy
    (low_owner_degree_bound A f g D K)

/-- Frozen pre-deletion graph I and surviving FULL A are kept distinct.
The pruning thresholds are evaluated on I, never recomputed on A. -/
noncomputable def frozenCore (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) : Finset (P × L) :=
  A ∩ lowCore I f g D K

theorem mem_frozen_core (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) (a : P × L) :
    a ∈ frozenCore I A f g D K ↔ a ∈ A ∧ a ∈ I ∧
      lightRectangle I f g D a ∧
      ∀ h : a ∈ I, degreeN (ownerGraph I f g) ⟨a,h⟩ ≤ K := by
  simp only [frozenCore, Finset.mem_inter, mem_low_core]

theorem frozen_core_subset_full (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) : frozenCore I A f g D K ⊆ A := by
  intro a ha
  exact ((mem_frozen_core I A f g D K a).mp ha).1

theorem frozen_core_subset_low (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) : frozenCore I A f g D K ⊆ lowCore I f g D K := by
  intro a ha
  exact (Finset.mem_inter.mp ha).2

theorem frozen_core_degree_bounds (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ)
    (ω : Sample (X := X) (Y := Y) (frozenCore I A f g D K)) :
    (∀ v, degreeN (hostGraph (frozenCore I A f g D K) f g) v ≤ D) ∧
    (∀ v, degreeN (physicalGraph (frozenCore I A f g D K) f g ω) v ≤ D) ∧
    (∀ a, degreeN (ownerGraph (frozenCore I A f g D K) f g) a ≤ K) := by
  have hC := frozen_core_subset_low I A f g D K
  have hh (v : X × Y) : degreeN (hostGraph (frozenCore I A f g D K) f g) v ≤ D :=
    le_trans (degree_mono _ _ (host_mono hC f g) v) (low_host_degree_bound I f g D K v)
  refine ⟨hh,?_,?_⟩
  · intro v
    exact le_trans (degree_mono _ _ (selected_subgraph_host _ f g ω) v) (hh v)
  · intro a
    exact le_trans (owner_degree_mono hC f g a)
      (low_owner_degree_bound I f g D K (ownerLift hC a))

theorem frozen_core_path_probability (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ) {n : ℕ}
    (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    (o : Fin n → Owner (frozenCore I A f g D K))
    (hx : Function.Injective x) (hy : Function.Injective y)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hfx : ∀ i, f (o i).val.1 = {x i.castSucc,x i.succ})
    (hgy : ∀ i, g (o i).val.2 = {y i.castSucc,y i.succ}) :
    ENNReal.ofReal ((1 / ((K : ℝ)+1)) ^ n) * (half ^ n * half ^ n) ≤
      selectorLaw (frozenCore I A f g D K)
        (physicalPathEvent (frozenCore I A f g D K) f g x y) := by
  classical
  apply physical_path_probability _ f g x y o hx hy hfi hgi hfx hgy
  intro a
  have hC := frozen_core_subset_low I A f g D K
  exact le_trans (owner_degree_mono hC f g a)
    (low_owner_degree_bound I f g D K (ownerLift hC a))

end Source

#print axioms degreeN_eq_degree
#print axioms degree_mono
#print axioms degree_zero_of_no_neighbor
#print axioms owner_lift_injective
#print axioms host_mono
#print axioms selected_subgraph_host
#print axioms owner_lift_adj
#print axioms owner_degree_mono
#print axioms mem_low_core
#print axioms low_core_subset
#print axioms light_rectangle_iff_edges
#print axioms low_host_degree_bound
#print axioms low_owner_degree_bound
#print axioms low_selected_degree_bound
#print axioms low_selected_max_degree
#print axioms adjacency_event_measurable
#print axioms physical_path_event_measurable
#print axioms physical_path_event_exact
#print axioms physical_path_probability
#print axioms low_physical_path_probability
#print axioms mem_frozen_core
#print axioms frozen_core_subset_full
#print axioms frozen_core_subset_low
#print axioms frozen_core_degree_bounds
#print axioms frozen_core_path_probability

end Mathlab.GIO003.G6F13A
