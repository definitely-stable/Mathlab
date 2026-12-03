import Gio003F13C2

/-! G6-F14-A: proper coordinates and literal original owners of every
selected physical simple six-cycle. Candidate until hosted kernel CI. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F14A

open scoped BigOperators
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13C1

section Coordinate
variable {U : Type*} [DecidableEq U]

/-- Cancel the shared middle label of consecutive unordered pairs. -/
theorem shared_middle_cancel {a b c : U} (hab : a ≠ b)
    (h : ({a,b} : Finset U) = {b,c}) : a = c := by
  have ha : a ∈ ({b,c} : Finset U) := by rw [← h]; simp
  simp only [Finset.mem_insert, Finset.mem_singleton] at ha
  exact ha.resolve_left hab

/-- Auxiliary graph only for applying the generic cyclic parity lemma
to a single coordinate; it is not the selected physical graph. -/
def bitGraph (b : U → Bool) : SimpleGraph U where
  Adj u v := b u ≠ b v
  symm := by
    constructor
    intro u v h
    exact Ne.symm h
  loopless := by
    constructor
    intro u h
    exact h rfl

theorem six_coordinate_injective [Fintype U] (b : U → Bool)
    (x : Fin 6 → U) (hc : ∀ i : Fin 6, b (x i) ≠ b (x (i+1)))
    (hb : ∀ i : Fin 6, x i ≠ x (i+2)) :
    Function.Injective x := by
  classical
  by_contra hn
  have hclosed : closedSeq (bitGraph b) x := hc
  have hcolor : ∀ {u v : U}, (bitGraph b).Adj u v → b u ≠ b v :=
    fun h => h
  obtain ⟨i,hi⟩ := noninjective_six_has_back (bitGraph b) b hcolor x hclosed hn
  exact hb i hi

/-- Unlike a linear path, cyclic consecutive pairs include the wrap
edge. A reversal cannot coincide at a different position in length 6. -/
theorem cyclic_pair_injective (x : Fin 6 → U) (hx : Function.Injective x) :
    Function.Injective (fun i : Fin 6 => ({x i,x (i+1)} : Finset U)) := by
  intro i j h
  have hstep : i ≠ i+1 := by
    fin_cases i <;> decide
  have hn : x i ≠ x (i+1) := fun he => hstep (hx he)
  rcases pair_labels_cases hn h with hsame | hswap
  · exact (hx hsame.1).symm
  · have hji : j = i+1 := hx hswap.1
    have hji' : j+1 = i := hx hswap.2
    rw [hji] at hji'
    have hno : (i+1)+1 ≠ i := by
      fin_cases i <;> decide
    exact (hno hji').elim

end Coordinate

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

theorem selected_no_conflict (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C) {a b : Owner C}
    (ha : ownerSelected C f g ω a) (hb : ownerSelected C f g ω b) :
    ¬ (ownerGraph C f g).Adj a b := by
  classical
  exact minima_no_conflict (ownerGraph C f g) ω.1 ha.1 hb.1

theorem selected_adj_coordinates_ne (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C) {u v : X × Y}
    (h : (physicalGraph C f g ω).Adj u v) :
    u.1 ≠ v.1 ∧ u.2 ≠ v.2 := by
  have hc := physical_graph_two_cuts C f g ω u v h
  exact ⟨fun he => hc.1 (congrArg (fun x => bit (ω.2.1 x)) he),
    fun he => hc.2 (congrArg (fun y => bit (ω.2.2 y)) he)⟩

/-- The two diagonals of an owner are vertex-disjoint. In particular
two edges of that owner with a shared middle vertex have equal ends. -/
theorem same_owner_two_step (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C) (a : Owner C)
    (u v w : X × Y) (hs : ownerSelected C f g ω a)
    (huv : labelsMatch C f g a u v) (hvw : labelsMatch C f g a v w) :
    u = w := by
  have hc := selected_edge_cuts C f g ω a u v hs huv
  have hx : u.1 ≠ v.1 := fun h => hc.1 (congrArg (fun x => bit (ω.2.1 x)) h)
  have hy : u.2 ≠ v.2 := fun h => hc.2 (congrArg (fun y => bit (ω.2.2 y)) h)
  exact Prod.ext (shared_middle_cancel hx (huv.1.symm.trans hvw.1))
    (shared_middle_cancel hy (huv.2.symm.trans hvw.2))

/-- Adjacent distinct selected edges cannot have the same owner. -/
theorem adjacent_owners_distinct (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C) (a b : Owner C)
    (u v w : X × Y) (hne : u ≠ w)
    (ha : ownerSelected C f g ω a)
    (huv : labelsMatch C f g a u v) (hvw : labelsMatch C f g b v w) :
    a ≠ b := by
  intro he
  subst b
  exact hne (same_owner_two_step C f g ω a u v w ha huv hvw)

/-- Gap-two coordinate return in the first type produces a genuine
conflict of distinct original flag owners, with common middle y. -/
theorem first_return_conflict (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (a b : Owner C) (u v w : X × Y)
    (hfi : Function.Injective f) (hne : a ≠ b)
    (huv : labelsMatch C f g a u v) (hvw : labelsMatch C f g b v w)
    (hx : u.1 = w.1) : (ownerGraph C f g).Adj a b := by
  have hp : f a.val.1 = f b.val.1 := by
    calc
      _ = {u.1,v.1} := huv.1
      _ = {v.1,w.1} := by rw [hx,Finset.pair_comm]
      _ = _ := hvw.1.symm
  exact ⟨hne,Or.inl ⟨hfi hp,v.2,by rw [huv.2]; simp,by rw [hvw.2]; simp⟩⟩

theorem second_return_conflict (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (a b : Owner C) (u v w : X × Y)
    (hgi : Function.Injective g) (hne : a ≠ b)
    (huv : labelsMatch C f g a u v) (hvw : labelsMatch C f g b v w)
    (hy : u.2 = w.2) : (ownerGraph C f g).Adj a b := by
  have hp : g a.val.2 = g b.val.2 := by
    calc
      _ = {u.2,v.2} := huv.2
      _ = {v.2,w.2} := by rw [hy,Finset.pair_comm]
      _ = _ := hvw.2.symm
  exact ⟨hne,Or.inr ⟨hgi hp,v.1,by rw [huv.1]; simp,by rw [hvw.1]; simp⟩⟩

/-- Local result for any selected two-step path, not only cycles.
The two injective label maps are the only source hypotheses. -/
theorem selected_two_step_no_return (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    {u v w : X × Y} (hne : u ≠ w)
    (huv : (physicalGraph C f g ω).Adj u v)
    (hvw : (physicalGraph C f g ω).Adj v w) :
    u.1 ≠ w.1 ∧ u.2 ≠ w.2 := by
  obtain ⟨a,ha,hm⟩ := huv
  obtain ⟨b,hb,hm'⟩ := hvw
  have hab := adjacent_owners_distinct C f g ω a b u v w hne ha hm hm'
  have hc := selected_no_conflict C f g ω ha hb
  exact ⟨fun hx => hc (first_return_conflict C f g a b u v w hfi hab hm hm' hx),
    fun hy => hc (second_return_conflict C f g a b u v w hgi hab hm hm' hy)⟩

/-- Every actual simple selected six-cycle is proper in both typed
coordinates. No girth, regularity or independent owner event premise. -/
theorem selected_six_coordinates_injective (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z : Fin 6 → X × Y) (hz : z ∈ rootedSix (physicalGraph C f g ω)) :
    Function.Injective (fun i => (z i).1) ∧
      Function.Injective (fun i => (z i).2) := by
  obtain ⟨hw,hi⟩ := (mem_rooted_six _ z).mp hz
  have hcut (i : Fin 6) := physical_graph_two_cuts C f g ω _ _ (hw i)
  have hback (i : Fin 6) : (z i).1 ≠ (z (i+2)).1 ∧
      (z i).2 ≠ (z (i+2)).2 := by
    have hn : i ≠ i+2 := by fin_cases i <;> decide
    have hn' : z i ≠ z (i+2) := fun h => hn (hi h)
    have he : (i+1)+1 = i+2 := by abel
    have hh := hw (i+1)
    rw [he] at hh
    exact selected_two_step_no_return C f g ω hfi hgi hn' (hw i) hh
  exact ⟨six_coordinate_injective (fun x => bit (ω.2.1 x)) (fun i => (z i).1)
      (fun i => (hcut i).1) (fun i => (hback i).1),
    six_coordinate_injective (fun y => bit (ω.2.2 y)) (fun i => (z i).2)
      (fun i => (hcut i).2) (fun i => (hback i).2)⟩

/-- A witness uses literal CORE flags at each cyclic position. -/
def cycleOwnerWitness (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (z : Fin 6 → X × Y) (o : Fin 6 → Owner C) : Prop :=
  ∀ i, ownerSelected C f g ω (o i) ∧ labelsMatch C f g (o i) (z i) (z (i+1))

theorem cycle_owner_exists_unique (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z : Fin 6 → X × Y) (hz : z ∈ rootedSix (physicalGraph C f g ω)) :
    ∃! o : Fin 6 → Owner C, cycleOwnerWitness C f g ω z o := by
  classical
  have hw := (mem_rooted_six _ z).mp hz
  have he (i : Fin 6) : ∃ a : Owner C, ownerSelected C f g ω a ∧
      labelsMatch C f g a (z i) (z (i+1)) := hw.1 i
  choose o ho using he
  refine ⟨o,ho,?_⟩
  intro t ht
  funext i
  exact physical_edge_owner_unique C f g hfi hgi (t i) (o i) _ _
    (ht i).2 (ho i).2

/-- Distinct original points and distinct original lines at all
six positions follow from proper cyclic labels, including wraparound. -/
theorem cycle_owner_factors_injective (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z : Fin 6 → X × Y) (hz : z ∈ rootedSix (physicalGraph C f g ω))
    (o : Fin 6 → Owner C) (ho : cycleOwnerWitness C f g ω z o) :
    Function.Injective (fun i => (o i).val.1) ∧
      Function.Injective (fun i => (o i).val.2) := by
  have hx := selected_six_coordinates_injective C f g ω hfi hgi z hz
  constructor
  · intro i j hij
    apply cyclic_pair_injective (fun i => (z i).1) hx.1
    exact (ho i).2.1.symm.trans ((congrArg f hij).trans (ho j).2.1)
  · intro i j hij
    apply cyclic_pair_injective (fun i => (z i).2) hx.2
    exact (ho i).2.2.symm.trans ((congrArg g hij).trans (ho j).2.2)

/-- The literal original sixset in the ambient source type P×L. -/
noncomputable def originalSix {C : Finset (P × L)} (o : Fin 6 → Owner C) :
    Finset (P × L) := Finset.univ.image (fun i => (o i).val)

theorem original_six_subset {C : Finset (P × L)} (o : Fin 6 → Owner C) :
    originalSix o ⊆ C := by
  classical
  intro a ha
  unfold originalSix at ha
  obtain ⟨i,_,he⟩ := Finset.mem_image.mp ha
  rw [← he]
  exact (o i).property

theorem cycle_original_six_card (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z : Fin 6 → X × Y) (hz : z ∈ rootedSix (physicalGraph C f g ω))
    (o : Fin 6 → Owner C) (ho : cycleOwnerWitness C f g ω z o) :
    (originalSix o).card = 6 := by
  classical
  have hp := (cycle_owner_factors_injective C f g ω hfi hgi z hz o ho).1
  have hinj : Function.Injective (fun i : Fin 6 => (o i).val) :=
    fun _ _ he => hp (congrArg (fun a : P × L => a.1) he)
  unfold originalSix
  rw [Finset.card_image_of_injective _ hinj]
  simp

theorem cycle_owners_no_conflict (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (z : Fin 6 → X × Y) (o : Fin 6 → Owner C)
    (ho : cycleOwnerWitness C f g ω z o) (i j : Fin 6) :
    ¬ (ownerGraph C f g).Adj (o i) (o j) :=
  selected_no_conflict C f g ω (ho i).1 (ho j).1

/-- All conclusions on the same actual rooted selected cycle. The
sixset-to-cycle inverse is deliberately the next slice, not assumed. -/
theorem selected_six_original_certificate (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z : Fin 6 → X × Y) (hz : z ∈ rootedSix (physicalGraph C f g ω)) :
    (Function.Injective (fun i => (z i).1) ∧
      Function.Injective (fun i => (z i).2)) ∧
    ∃ o : Fin 6 → Owner C,
      cycleOwnerWitness C f g ω z o ∧
      Function.Injective (fun i => (o i).val.1) ∧
      Function.Injective (fun i => (o i).val.2) ∧
      originalSix o ⊆ C ∧ (originalSix o).card = 6 ∧
      ∀ i j, ¬ (ownerGraph C f g).Adj (o i) (o j) := by
  refine ⟨selected_six_coordinates_injective C f g ω hfi hgi z hz,?_⟩
  obtain ⟨o,ho,_⟩ := cycle_owner_exists_unique C f g ω hfi hgi z hz
  have hf := cycle_owner_factors_injective C f g ω hfi hgi z hz o ho
  exact ⟨o,ho,hf.1,hf.2,original_six_subset o,
    cycle_original_six_card C f g ω hfi hgi z hz o ho,
    cycle_owners_no_conflict C f g ω z o ho⟩

end Source

#print axioms shared_middle_cancel
#print axioms six_coordinate_injective
#print axioms cyclic_pair_injective
#print axioms selected_no_conflict
#print axioms selected_adj_coordinates_ne
#print axioms same_owner_two_step
#print axioms adjacent_owners_distinct
#print axioms first_return_conflict
#print axioms second_return_conflict
#print axioms selected_two_step_no_return
#print axioms selected_six_coordinates_injective
#print axioms cycle_owner_exists_unique
#print axioms cycle_owner_factors_injective
#print axioms original_six_subset
#print axioms cycle_original_six_card
#print axioms cycle_owners_no_conflict
#print axioms selected_six_original_certificate

end Mathlab.GIO003.G6F14A
