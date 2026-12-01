import Gio003F9

/-! G6-F10: one unsplit global owner law and actual original-incidence
proper path specialization. Candidate pending exact-head kernel CI. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F10

open MeasureTheory ProbabilityTheory Set
open scoped BigOperators
open Mathlab.GIO003.G6F9

section Global
variable {V : Type*} [Fintype V] [DecidableEq V]

/-- Restrict one global priority array to targets and their complement. -/
noncomputable def splitEquiv (S : Finset V) :
    (V → ℝ) ≃ᵐ ((S → ℝ) × (Outside S → ℝ)) :=
  MeasurableEquiv.piEquivPiSubtypeProd (fun _ : V => ℝ) (fun v => v ∈ S)

theorem split_preserves_global_law (S : Finset V) :
    MeasurePreserving (splitEquiv S)
      (Mathlab.GIO003.G6F7.globalOwnerPriorities V)
      (Mathlab.GIO003.G6F8.splitGlobalLaw S (Outside S)) := by
  -- Mathlib's subtype splitting lemma uses Subtype.fintype, whereas
  -- the target finset coercion uses Finset.Subtype.fintype. These
  -- enumerate the very same finite type; Fintype is a subsingleton.
  have hF : Subtype.fintype (fun v : V => v ∈ S) =
      Finset.Subtype.fintype S := Subsingleton.elim _ _
  have hpi :
      @Measure.pi (↥S) (fun _ => ℝ)
        (Subtype.fintype (fun v : V => v ∈ S))
        (fun _ => Real.measurableSpace)
        (fun _ => Mathlab.GIO003.G6F8.uniformPriority) =
      @Measure.pi (↥S) (fun _ => ℝ)
        (Finset.Subtype.fintype S)
        (fun _ => Real.measurableSpace)
        (fun _ => Mathlab.GIO003.G6F8.uniformPriority) :=
    congrArg (fun F : Fintype (↥S) =>
      @Measure.pi (↥S) (fun _ => ℝ) F
        (fun _ => Real.measurableSpace)
        (fun _ => Mathlab.GIO003.G6F8.uniformPriority)) hF
  have hp := measurePreserving_piEquivPiSubtypeProd
    (fun _ : V => Mathlab.GIO003.G6F8.uniformPriority) (fun v => v ∈ S)
  simp only [Mathlab.GIO003.G6F8.uniformPriority] at hpi
  simp only [splitEquiv, Mathlab.GIO003.G6F7.globalOwnerPriorities,
    Mathlab.GIO003.G6F7.unitPriority, Mathlab.GIO003.G6F8.splitGlobalLaw,
    Mathlab.GIO003.G6F8.targetLaw, Mathlab.GIO003.G6F8.competitorLaw,
    Mathlab.GIO003.G6F8.uniformPriority] at hp ⊢
  rw [hpi] at hp
  exact hp

theorem assemble_after_split (S : Finset V) (u : V → ℝ) :
    assemble S (splitEquiv S u) = u := by
  funext v
  by_cases hv : v ∈ S
  · simp [assemble, splitEquiv, hv]
  · simp [assemble, splitEquiv, hv]

variable (G : SimpleGraph V) [DecidableRel G.Adj]

/-- The probability space is now fixed on the entire original CORE,
independently of the target subset. -/
def globalMinEvent (S : Finset V) : Set (V → ℝ) :=
  {u | ∀ v ∈ S, ∀ w, G.Adj v w → u v < u w}

theorem graph_event_preimage (S : Finset V) :
    splitEquiv S ⁻¹' graphMinEvent G S = globalMinEvent G S := by
  ext u
  change (∀ v ∈ S, ∀ w, G.Adj v w →
    assemble S (splitEquiv S u) v < assemble S (splitEquiv S u) w) ↔ _
  rw [assemble_after_split]
  rfl

theorem graph_probability_same_global (S : Finset V)
    (hind : IndependentTargets G S) :
    Mathlab.GIO003.G6F7.globalOwnerPriorities V (globalMinEvent G S) =
      Mathlab.GIO003.G6F8.splitGlobalLaw S (Outside S) (graphMinEvent G S) := by
  have hm : MeasurableSet (graphMinEvent G S) := by
    rw [graph_event_eq G S hind]
    exact joint_event_measurable (crossAdj G S)
  have hp := split_preserves_global_law S
  rw [← hp.map_eq, Measure.map_apply hp.measurable hm, graph_event_preimage]

theorem simultaneous_minima_one_global_law (S : Finset V)
    (hind : IndependentTargets G S) :
    ENNReal.ofReal (∏ i : S, (1 / ((G.degree i.val : ℝ) + 1))) ≤
      Mathlab.GIO003.G6F7.globalOwnerPriorities V (globalMinEvent G S) := by
  rw [graph_probability_same_global G S hind]
  exact simultaneous_graph_local_minima G S hind

/-- On every outcome the strict local minima form an independent set. -/
theorem minima_no_conflict (u : V → ℝ) {v w : V}
    (hv : ∀ z, G.Adj v z → u v < u z)
    (hw : ∀ z, G.Adj w z → u w < u z) : ¬ G.Adj v w := by
  intro h
  exact (not_lt_of_ge (le_of_lt (hw v h.symm))) (hv w h)

end Global

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y]

/-- Literal retained original incidence pairs, not physical coordinates. -/
abbrev Owner (C : Finset (P × L)) := {a : P × L // a ∈ C}

/-- Original conflict: same source point and overlapping line labels,
or same source line and overlapping point labels. -/
def ownerGraph (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) : SimpleGraph (Owner C) where
  Adj a b := a ≠ b ∧
    ((a.val.1 = b.val.1 ∧ ∃ y, y ∈ g a.val.2 ∧ y ∈ g b.val.2) ∨
     (a.val.2 = b.val.2 ∧ ∃ x, x ∈ f a.val.1 ∧ x ∈ f b.val.1))
  symm := by
    constructor
    intro a b h
    rcases h with ⟨hne, ⟨hp, y, hy, hy'⟩ | ⟨hl, x, hx, hx'⟩⟩
    · exact ⟨Ne.symm hne, Or.inl ⟨hp.symm, y, hy', hy⟩⟩
    · exact ⟨Ne.symm hne, Or.inr ⟨hl.symm, x, hx', hx⟩⟩
  loopless := by
    constructor
    intro a h
    exact h.1 rfl

/-- For distinct symbols along a physical path, different consecutive
unordered pairs are distinct, including adjacent and nonadjacent steps. -/
theorem consecutive_pair_injective {A : Type*} [DecidableEq A] {n : ℕ}
    (z : Fin (n+1) → A) (hz : Function.Injective z) :
    Function.Injective (fun i : Fin n => ({z i.castSucc, z i.succ} : Finset A)) := by
  intro i j h
  change ({z i.castSucc, z i.succ} : Finset A) = {z j.castSucc, z j.succ} at h
  have h0 : z i.castSucc ∈ ({z j.castSucc, z j.succ} : Finset A) := by
    rw [← h]
    simp
  have h1 : z i.succ ∈ ({z j.castSucc, z j.succ} : Finset A) := by
    rw [← h]
    simp
  simp only [Finset.mem_insert, Finset.mem_singleton] at h0 h1
  rcases h0 with h0 | h0
  · apply Fin.ext
    simpa using congrArg Fin.val (hz h0)
  · rcases h1 with h1 | h1
    · have hA := congrArg Fin.val (hz h0)
      have hB := congrArg Fin.val (hz h1)
      simp at hA hB
      omega
    · apply Fin.ext
      have hh := congrArg Fin.val (hz h1)
      simp at hh
      omega

/-- Both typed pair labels are the exact labels of the physical edge.
Pair-injective original factor maps imply its owner is unique. -/
theorem physical_owner_unique (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (hf : Function.Injective f) (hg : Function.Injective g)
    (a b : Owner C)
    (hx : f a.val.1 = f b.val.1)
    (hy : g a.val.2 = g b.val.2) : a = b := by
  apply Subtype.ext
  exact Prod.ext (hf hx) (hg hy)

/-- Exact physical consecutive labels + proper typed coordinates imply
that the source point factors AND source line factors are separately
distinct along the entire path. This is stronger than owner distinctness. -/
theorem proper_path_factor_injective (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) {n : ℕ}
    (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    (hx : Function.Injective x) (hy : Function.Injective y)
    (o : Fin n → Owner C)
    (hfx : ∀ i, f (o i).val.1 = {x i.castSucc, x i.succ})
    (hgy : ∀ i, g (o i).val.2 = {y i.castSucc, y i.succ}) :
    Function.Injective (fun i => (o i).val.1) ∧
    Function.Injective (fun i => (o i).val.2) := by
  constructor
  · intro i j h
    change (o i).val.1 = (o j).val.1 at h
    apply consecutive_pair_injective x hx
    change ({x i.castSucc, x i.succ} : Finset X) = {x j.castSucc, x j.succ}
    rw [← hfx i, ← hfx j, h]
  · intro i j h
    change (o i).val.2 = (o j).val.2 at h
    apply consecutive_pair_injective y hy
    change ({y i.castSucc, y i.succ} : Finset Y) = {y j.castSucc, y j.succ}
    rw [← hgy i, ← hgy j, h]

/-- Source owner set uses actual original flag IDs, never a physical
edge count in place of its number of distinct owners. -/
def pathOwners (C : Finset (P × L)) {n : ℕ} (o : Fin n → Owner C) :
    Finset (Owner C) := Finset.univ.image o

theorem proper_path_owner_card (C : Finset (P × L)) {n : ℕ}
    (o : Fin n → Owner C)
    (hp : Function.Injective (fun i => (o i).val.1)) :
    (pathOwners C o).card = n := by
  have hi : Function.Injective o := by
    intro i j h
    exact hp (congrArg (fun a : Owner C => a.val.1) h)
  simp [pathOwners, Finset.card_image_of_injective _ hi]

theorem proper_path_owner_independent (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) {n : ℕ}
    (o : Fin n → Owner C)
    (hp : Function.Injective (fun i => (o i).val.1))
    (hl : Function.Injective (fun i => (o i).val.2)) :
    IndependentTargets (ownerGraph C f g) (pathOwners C o) := by
  intro a ha b hb
  obtain ⟨i, _, rfl⟩ := Finset.mem_image.mp ha
  obtain ⟨j, _, rfl⟩ := Finset.mem_image.mp hb
  intro h
  rcases h with ⟨hne, ⟨heq, _⟩ | ⟨heq, _⟩⟩
  · exact hne (congrArg o (hp heq))
  · exact hne (congrArg o (hl heq))

/-- Actual source specialization on a single fixed global CORE law for
ANY proper physical path. All source and coordinate data are fixed
before the random priority experiment. No cut probability is assumed. -/
theorem proper_path_global_owner_probability (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) {n : ℕ}
    (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    (hx : Function.Injective x) (hy : Function.Injective y)
    (o : Fin n → Owner C)
    (hfx : ∀ i, f (o i).val.1 = {x i.castSucc, x i.succ})
    (hgy : ∀ i, g (o i).val.2 = {y i.castSucc, y i.succ})
    [DecidableRel (ownerGraph C f g).Adj] :
    ENNReal.ofReal (∏ i : pathOwners C o,
      (1 / (((ownerGraph C f g).degree i.val : ℝ) + 1))) ≤
      Mathlab.GIO003.G6F7.globalOwnerPriorities (Owner C)
        (globalMinEvent (ownerGraph C f g) (pathOwners C o)) := by
  obtain ⟨hp, hl⟩ := proper_path_factor_injective C f g x y hx hy o hfx hgy
  exact simultaneous_minima_one_global_law (ownerGraph C f g)
    (pathOwners C o) (proper_path_owner_independent C f g o hp hl)

end Source

#print axioms split_preserves_global_law
#print axioms assemble_after_split
#print axioms graph_event_preimage
#print axioms graph_probability_same_global
#print axioms simultaneous_minima_one_global_law
#print axioms minima_no_conflict
#print axioms consecutive_pair_injective
#print axioms physical_owner_unique
#print axioms proper_path_factor_injective
#print axioms proper_path_owner_card
#print axioms proper_path_owner_independent
#print axioms proper_path_global_owner_probability

end Mathlab.GIO003.G6F10
