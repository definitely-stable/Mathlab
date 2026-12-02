import Gio003F12A

/-! G6-F12-B: literal selected physical simple graph, oriented edge
count, and exact expectation on the fixed F11 selector. Candidate
until exact-head kernel acceptance. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F12B

open MeasureTheory ProbabilityTheory Set
open scoped BigOperators
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11 Mathlab.GIO003.G6F12A

theorem pair_labels_cases {A : Type*} [DecidableEq A] {a b c d : A}
    (hab : a ≠ b) (h : ({a,b} : Finset A) = {c,d}) :
    (c = a ∧ d = b) ∨ (c = b ∧ d = a) := by
  have ha : a ∈ ({c,d} : Finset A) := by rw [← h]; simp
  have hb : b ∈ ({c,d} : Finset A) := by rw [← h]; simp
  simp only [Finset.mem_insert, Finset.mem_singleton] at ha hb
  rcases ha with ha | ha <;> rcases hb with hb | hb
  · exact (hab (ha.trans hb.symm)).elim
  · exact Or.inl ⟨ha.symm,hb.symm⟩
  · exact Or.inr ⟨hb.symm,ha.symm⟩
  · exact (hab (ha.trans hb.symm)).elim

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

abbrev Sample (C : Finset (P × L)) :=
  (Owner C → ℝ) × ((X → ℝ) × (Y → ℝ))

/-- The actual two typed pair labels of the physical edge. -/
def labelsMatch (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (a : Owner C) (v w : X × Y) : Prop :=
  f a.val.1 = {v.1,w.1} ∧ g a.val.2 = {v.2,w.2}

theorem labels_match_symm (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (a : Owner C) (v w : X × Y)
    (h : labelsMatch C f g a v w) : labelsMatch C f g a w v := by
  unfold labelsMatch at h ⊢
  simpa only [Finset.pair_comm w.1 v.1, Finset.pair_comm w.2 v.2] using h

theorem selected_edge_cuts (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C)
    (a : Owner C) (v w : X × Y) (hs : ownerSelected C f g ω a)
    (hm : labelsMatch C f g a v w) :
    bit (ω.2.1 v.1) ≠ bit (ω.2.1 w.1) ∧
      bit (ω.2.2 v.2) ≠ bit (ω.2.2 w.2) := by
  obtain ⟨hx,hy⟩ := hm
  obtain ⟨_,hsx,hsy⟩ := hs
  rw [hx, pair_crosses_iff] at hsx
  rw [hy, pair_crosses_iff] at hsy
  exact ⟨hsx,hsy⟩

/-- Literal graph on physical vertices, not a graph on owner IDs.
Every selected owner contributes both diagonals. -/
def physicalGraph (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    SimpleGraph (X × Y) where
  Adj v w := ∃ a : Owner C, ownerSelected C f g ω a ∧ labelsMatch C f g a v w
  symm := by
    constructor
    intro v w h
    obtain ⟨a,hs,hm⟩ := h
    exact ⟨a,hs,labels_match_symm C f g a v w hm⟩
  loopless := by
    constructor
    intro v h
    obtain ⟨a,hs,hm⟩ := h
    exact (selected_edge_cuts C f g ω a v v hs hm).1 rfl

theorem physical_graph_two_cuts (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C)
    (v w : X × Y) (h : (physicalGraph C f g ω).Adj v w) :
    bit (ω.2.1 v.1) ≠ bit (ω.2.1 w.1) ∧
      bit (ω.2.2 v.2) ≠ bit (ω.2.2 w.2) := by
  obtain ⟨a,hs,hm⟩ := h
  exact selected_edge_cuts C f g ω a v w hs hm

theorem physical_edge_owner_unique (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hf : Function.Injective f) (hg : Function.Injective g)
    (a b : Owner C) (v w : X × Y)
    (ha : labelsMatch C f g a v w) (hb : labelsMatch C f g b v w) :
    a = b :=
  physical_owner_unique C f g hf hg a b (ha.1.trans hb.1.symm) (ha.2.trans hb.2.symm)

noncomputable def selectedOwners (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    Finset (Owner C) := by
  classical
  exact Finset.univ.filter (ownerSelected C f g ω)

theorem mem_selected_owners (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (a : Owner C) :
    a ∈ selectedOwners C f g ω ↔ ownerSelected C f g ω a := by
  classical
  simp [selectedOwners]

/-- Orient by the point bit, from false to true. Exactly one
orientation per unordered physical edge can satisfy this condition. -/
noncomputable def orientedFor (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (a : Owner C) :
    Finset ((X × Y) × (X × Y)) := by
  classical
  exact Finset.univ.filter (fun e => labelsMatch C f g a e.1 e.2 ∧
    bit (ω.2.1 e.1.1) = false ∧ bit (ω.2.1 e.2.1) = true)

theorem mem_oriented_for (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (a : Owner C)
    (e : (X × Y) × (X × Y)) :
    e ∈ orientedFor C f g ω a ↔ labelsMatch C f g a e.1 e.2 ∧
      bit (ω.2.1 e.1.1) = false ∧ bit (ω.2.1 e.2.1) = true := by
  classical
  simp [orientedFor]

/-- Explicit two-element enumeration for one selected owner. No
choice of ordering of its original pair is part of the selector. -/
theorem oriented_rectangle_exact (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (a : Owner C)
    (x0 x1 : X) (y0 y1 : Y)
    (hx : f a.val.1 = {x0,x1}) (hy : g a.val.2 = {y0,y1})
    (hb0 : bit (ω.2.1 x0) = false) (hb1 : bit (ω.2.1 x1) = true)
    (hyne : y0 ≠ y1) :
    orientedFor C f g ω a =
      {((x0,y0),(x1,y1)),((x0,y1),(x1,y0))} := by
  classical
  have hxne : x0 ≠ x1 := by
    intro h
    rw [h, hb1] at hb0
    contradiction
  ext e
  rcases e with ⟨⟨u,v⟩,⟨w,z⟩⟩
  rw [mem_oriented_for]
  change ((f a.val.1 = {u,w} ∧ g a.val.2 = {v,z}) ∧
    bit (ω.2.1 u) = false ∧ bit (ω.2.1 w) = true) ↔ _
  rw [hx,hy]
  simp only [Finset.mem_insert, Finset.mem_singleton]
  constructor
  · rintro ⟨⟨hxu,hyv⟩,hu,hw⟩
    obtain ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ := pair_labels_cases hxne hxu
    · obtain ⟨rfl,rfl⟩ | ⟨rfl,rfl⟩ := pair_labels_cases hyne hyv
      · exact Or.inl rfl
      · exact Or.inr rfl
    · rw [hb1] at hu
      contradiction
  · intro h
    rcases h with h | h <;> cases h
    · exact ⟨⟨rfl,rfl⟩,hb0,hb1⟩
    · exact ⟨⟨rfl,Finset.pair_comm _ _⟩,hb0,hb1⟩

theorem selected_owner_two_diagonals (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (a : Owner C)
    (hs : ownerSelected C f g ω a) (hf : (f a.val.1).card = 2)
    (hg : (g a.val.2).card = 2) : (orientedFor C f g ω a).card = 2 := by
  classical
  obtain ⟨x0,x1,hxne,hx⟩ := Finset.card_eq_two.mp hf
  obtain ⟨y0,y1,hyne,hy⟩ := Finset.card_eq_two.mp hg
  have hbit := hs.2.1
  rw [hx, pair_crosses_iff] at hbit
  have hcase : (bit (ω.2.1 x0) = false ∧ bit (ω.2.1 x1) = true) ∨
      (bit (ω.2.1 x1) = false ∧ bit (ω.2.1 x0) = true) := by
    cases h0 : bit (ω.2.1 x0) <;> cases h1 : bit (ω.2.1 x1) <;>
      simp_all
  rcases hcase with ⟨h0,h1⟩ | ⟨h1,h0⟩
  · rw [oriented_rectangle_exact C f g ω a x0 x1 y0 y1 hx hy h0 h1 hyne]
    apply Finset.card_eq_two.mpr
    refine ⟨_,_,?_,rfl⟩
    intro h
    exact hyne (congrArg (fun e : (X × Y) × (X × Y) => e.1.2) h)
  · have hx' : f a.val.1 = {x1,x0} := hx.trans (Finset.pair_comm _ _)
    rw [oriented_rectangle_exact C f g ω a x1 x0 y0 y1 hx' hy h1 h0 hyne]
    apply Finset.card_eq_two.mpr
    refine ⟨_,_,?_,rfl⟩
    intro h
    exact hyne (congrArg (fun e : (X × Y) × (X × Y) => e.1.2) h)

noncomputable def orientedEdges (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    Finset ((X × Y) × (X × Y)) := by
  classical
  exact (selectedOwners C f g ω).biUnion (orientedFor C f g ω)

theorem mem_oriented_edges (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C)
    (e : (X × Y) × (X × Y)) :
    e ∈ orientedEdges C f g ω ↔ (physicalGraph C f g ω).Adj e.1 e.2 ∧
      bit (ω.2.1 e.1.1) = false ∧ bit (ω.2.1 e.2.1) = true := by
  classical
  unfold orientedEdges
  simp only [Finset.mem_biUnion, mem_selected_owners, mem_oriented_for]
  constructor
  · rintro ⟨a,hs,hm,h0,h1⟩
    exact ⟨⟨a,hs,hm⟩,h0,h1⟩
  · rintro ⟨⟨a,hs,hm⟩,h0,h1⟩
    exact ⟨a,hs,hm,h0,h1⟩

theorem oriented_edges_card (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    (orientedEdges C f g ω).card = 2 * (selectedOwners C f g ω).card := by
  classical
  have hd : ((selectedOwners C f g ω : Finset (Owner C)) : Set (Owner C)).PairwiseDisjoint
      (orientedFor C f g ω) := by
    intro a ha b hb hab
    apply Finset.disjoint_left.mpr
    intro e hea heb
    have hma := (mem_oriented_for C f g ω a e).mp hea
    have hmb := (mem_oriented_for C f g ω b e).mp heb
    exact hab (physical_edge_owner_unique C f g hfi hgi a b e.1 e.2 hma.1 hmb.1)
  unfold orientedEdges
  rw [Finset.card_biUnion hd]
  calc
    _ = ∑ _a ∈ selectedOwners C f g ω, 2 := by
      apply Finset.sum_congr rfl
      intro a ha
      exact selected_owner_two_diagonals C f g ω a
        ((mem_selected_owners C f g ω a).mp ha) (hf a) (hg a)
    _ = _ := by simp [Nat.mul_comm]

/-- Literal number of unordered edges of the actual graph. -/
noncomputable def physicalEdgeCount (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) : ℕ := by
  classical
  exact (physicalGraph C f g ω).edgeFinset.card

/-- The canonical point-bit orientation is bijective with edgeFinset,
so the auxiliary count is not a surrogate for the real graph count. -/
theorem physical_edge_count_orientation (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    (orientedEdges C f g ω).card = physicalEdgeCount C f g ω := by
  classical
  unfold physicalEdgeCount
  apply Finset.card_bij (fun e _ => s(e.1,e.2))
  · intro e he
    apply SimpleGraph.mem_edgeFinset.mpr
    -- Membership of s(v,w) in edgeSet is definitionally adjacency.
    change (physicalGraph C f g ω).Adj e.1 e.2
    exact ((mem_oriented_edges C f g ω e).mp he).1
  · intro e he e' he' h
    rcases Sym2.mk_eq_mk_iff.mp h with h | h
    · exact h
    · have h0 := ((mem_oriented_edges C f g ω e).mp he).2.1
      have h1 := ((mem_oriented_edges C f g ω e').mp he').2.2
      have heq : e.1 = e'.2 := congrArg Prod.fst h
      rw [heq,h1] at h0
      contradiction
  · intro e he
    revert he
    refine Sym2.inductionOn e ?_
    intro v w he
    have h : (physicalGraph C f g ω).Adj v w :=
      SimpleGraph.mem_edgeFinset.mp he
    have hc := (physical_graph_two_cuts C f g ω v w h).1
    have hcase : (bit (ω.2.1 v.1) = false ∧ bit (ω.2.1 w.1) = true) ∨
      (bit (ω.2.1 w.1) = false ∧ bit (ω.2.1 v.1) = true) := by
      cases h0 : bit (ω.2.1 v.1) <;> cases h1 : bit (ω.2.1 w.1) <;> simp_all
    rcases hcase with ⟨h0,h1⟩ | ⟨h1,h0⟩
    · exact ⟨(v,w),(mem_oriented_edges C f g ω (v,w)).mpr ⟨h,h0,h1⟩,rfl⟩
    · exact ⟨(w,v),(mem_oriented_edges C f g ω (w,v)).mpr ⟨h.symm,h1,h0⟩,Sym2.eq_swap⟩

theorem physical_edge_count_exact (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    physicalEdgeCount C f g ω = 2 * (selectedOwners C f g ω).card := by
  rw [← physical_edge_count_orientation C f g ω]
  exact oriented_edges_card C f g ω hfi hgi hf hg

noncomputable def ownerIndicator (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (a : Owner C) : Sample (X := X) (Y := Y) C → ℝ :=
  (selectedEvent C f g a).indicator (fun _ => 1)

theorem selected_count_indicator_sum (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    ((selectedOwners C f g ω).card : ℝ) =
      ∑ a : Owner C, ownerIndicator C f g a ω := by
  classical
  unfold selectedOwners
  rw [Finset.card_eq_sum_ones, Nat.cast_sum, Finset.sum_filter]
  apply Finset.sum_congr rfl
  intro a _
  by_cases ha : ownerSelected C f g ω a
  · have hm : ω ∈ selectedEvent C f g a := ha
    simp [ha,ownerIndicator,Set.indicator_of_mem hm]
  · have hm : ω ∉ selectedEvent C f g a := ha
    simp [ha,ownerIndicator,Set.indicator_of_notMem hm]

theorem owner_indicator_integrable (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (a : Owner C)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : (f a.val.1).card = 2) (hg : (g a.val.2).card = 2) :
    Integrable (ownerIndicator C f g a) (selectorLaw C) := by
  haveI := selector_probability (X := X) (Y := Y) C
  unfold ownerIndicator
  exact (integrable_const (1 : ℝ)).indicator (selected_event_measurable C f g a hf hg)

theorem owner_indicator_expectation (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (a : Owner C)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : (f a.val.1).card = 2) (hg : (g a.val.2).card = 2) :
    (∫ ω, ownerIndicator C f g a ω ∂selectorLaw C) =
      1 / (4 * (((ownerGraph C f g).degree a : ℝ) + 1)) := by
  unfold ownerIndicator
  rw [integral_indicator_const (1 : ℝ) (selected_event_measurable C f g a hf hg)]
  simp only [smul_eq_mul, mul_one]
  change (selectorLaw C (selectedEvent C f g a)).toReal = _
  rw [selected_owner_probability_exact C f g a hf hg, ENNReal.toReal_ofReal (by positivity)]

noncomputable def coreWeight (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) [DecidableRel (ownerGraph C f g).Adj] : ℝ :=
  ∑ a : Owner C, 1 / (((ownerGraph C f g).degree a : ℝ) + 1)

/-- Exact expected literal physical edge count; no independence of
winner events is required. -/
theorem physical_edge_expectation (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) [DecidableRel (ownerGraph C f g).Adj]
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    (∫ ω, (physicalEdgeCount C f g ω : ℝ) ∂selectorLaw C) =
      coreWeight C f g / 2 := by
  classical
  have heq (ω : Sample (X := X) (Y := Y) C) :
      (physicalEdgeCount C f g ω : ℝ) =
        2 * ∑ a : Owner C, ownerIndicator C f g a ω := by
    rw [physical_edge_count_exact C f g ω hfi hgi hf hg, Nat.cast_mul,
      selected_count_indicator_sum C f g ω]
    norm_num
  simp_rw [heq]
  rw [integral_const_mul, integral_finsetSum _ (fun a _ =>
    owner_indicator_integrable C f g a (hf a) (hg a))]
  simp_rw [owner_indicator_expectation C f g _ (hf _) (hg _)]
  unfold coreWeight
  rw [Finset.mul_sum, Finset.sum_div]
  apply Finset.sum_congr rfl
  intro a _
  have hd : (0 : ℝ) < ((ownerGraph C f g).degree a : ℝ) + 1 := by positivity
  field_simp [ne_of_gt hd] <;> ring

end Source

#print axioms pair_labels_cases
#print axioms labels_match_symm
#print axioms selected_edge_cuts
#print axioms physical_graph_two_cuts
#print axioms physical_edge_owner_unique
#print axioms mem_selected_owners
#print axioms mem_oriented_for
#print axioms oriented_rectangle_exact
#print axioms selected_owner_two_diagonals
#print axioms mem_oriented_edges
#print axioms oriented_edges_card
#print axioms physical_edge_count_orientation
#print axioms physical_edge_count_exact
#print axioms selected_count_indicator_sum
#print axioms owner_indicator_integrable
#print axioms owner_indicator_expectation
#print axioms physical_edge_expectation

end Mathlab.GIO003.G6F12B
