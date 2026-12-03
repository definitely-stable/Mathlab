import Gio003F14A

/-! G6-F14-B: the deterministic inverse from literal original sixsets
to proper physical cycle orbits, independently of any selector outcome. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F14B

open scoped BigOperators
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13C1 Mathlab.GIO003.G6F13C1B Mathlab.GIO003.G6F14A

section Indices

theorem six_next_ne (i : Fin 6) : i ≠ i+1 := by
  fin_cases i <;> decide

theorem six_skip_ne (i : Fin 6) : i ≠ i+2 := by
  fin_cases i <;> decide

/-- An injective cyclic nearest-neighbor ordering cannot reverse
direction at an intermediate vertex. -/
theorem forward_forced (s : Fin 6 → Fin 6) (hs : Function.Injective s)
    (ha : ∀ i, s (i+1) = s i+1 ∨ s (i+1) = s i-1)
    (i : Fin 6) (h : s (i+1) = s i+1) :
    s ((i+1)+1) = s (i+1)+1 := by
  rcases ha (i+1) with hnext | hback
  · exact hnext
  · have he : s ((i+1)+1) = s i := by
      rw [hback,h]
      abel
    have hi := hs he
    have hh : (i+1)+1 = i+2 := by abel
    rw [hh] at hi
    exact (six_skip_ne i hi.symm).elim

theorem backward_forced (s : Fin 6 → Fin 6) (hs : Function.Injective s)
    (ha : ∀ i, s (i+1) = s i+1 ∨ s (i+1) = s i-1)
    (i : Fin 6) (h : s (i+1) = s i-1) :
    s ((i+1)+1) = s (i+1)-1 := by
  rcases ha (i+1) with hback | hnext
  · have he : s ((i+1)+1) = s i := by
      rw [hback,h]
      abel
    have hi := hs he
    have hh : (i+1)+1 = i+2 := by abel
    rw [hh] at hi
    exact (six_skip_ne i hi.symm).elim
  · exact hnext

/-- Explicit classification of the cyclic order (no assumed
automorphism classification and no finite enumeration of source IDs). -/
theorem six_order_dihedral (s : Fin 6 → Fin 6) (hs : Function.Injective s)
    (ha : ∀ i, s (i+1) = s i+1 ∨ s (i+1) = s i-1) :
    (∀ i, s i = s 0+i) ∨ (∀ i, s i = s 0-i) := by
  have h := ha 0
  change s 1 = s 0+1 ∨ s 1 = s 0-1 at h
  rcases h with h | h
  · left
    have h2 := forward_forced s hs ha 0 h
    change s 2 = s 1+1 at h2
    have h3 := forward_forced s hs ha 1 h2
    change s 3 = s 2+1 at h3
    have h4 := forward_forced s hs ha 2 h3
    change s 4 = s 3+1 at h4
    have h5 := forward_forced s hs ha 3 h4
    change s 5 = s 4+1 at h5
    intro i
    fin_cases i
    · simp
    · exact h
    · change s 2 = s 0+2
      rw [h2,h] <;>
        simp only [add_assoc] <;> rfl
    · change s 3 = s 0+3
      rw [h3,h2,h] <;>
        simp only [add_assoc] <;> rfl
    · change s 4 = s 0+4
      rw [h4,h3,h2,h] <;>
        simp only [add_assoc] <;> rfl
    · change s 5 = s 0+5
      rw [h5,h4,h3,h2,h] <;>
        simp only [add_assoc] <;> rfl
  · right
    have h2 := backward_forced s hs ha 0 h
    change s 2 = s 1-1 at h2
    have h3 := backward_forced s hs ha 1 h2
    change s 3 = s 2-1 at h3
    have h4 := backward_forced s hs ha 2 h3
    change s 4 = s 3-1 at h4
    have h5 := backward_forced s hs ha 3 h4
    change s 5 = s 4-1 at h5
    intro i
    fin_cases i
    · simp
    · exact h
    · change s 2 = s 0-2
      rw [h2,h] <;>
        simp only [sub_sub,add_assoc] <;> rfl
    · change s 3 = s 0-3
      rw [h3,h2,h] <;>
        simp only [sub_sub,add_assoc] <;> rfl
    · change s 4 = s 0-4
      rw [h4,h3,h2,h] <;>
        simp only [sub_sub,add_assoc] <;> rfl
    · change s 5 = s 0-5
      rw [h5,h4,h3,h2,h] <;>
        simp only [sub_sub,add_assoc] <;> rfl

end Indices

section Labels
variable {U : Type*} [DecidableEq U]

/-- Overlap of distinct edges of an injective six-cycle determines
neighboring edge positions. -/
theorem pair_overlap_neighbors (x : Fin 6 → U) (hx : Function.Injective x)
    {i j : Fin 6} (hne : i ≠ j) (t : U)
    (hi : t ∈ ({x i,x (i+1)} : Finset U))
    (hj : t ∈ ({x j,x (j+1)} : Finset U)) :
    j = i+1 ∨ j = i-1 := by
  simp only [Finset.mem_insert,Finset.mem_singleton] at hi hj
  rcases hi with hi | hi <;> rcases hj with hj | hj
  · exact (hne (hx (hi.symm.trans hj))).elim
  · right
    have he := hx (hi.symm.trans hj)
    calc
      j = (j+1)-1 := by abel
      _ = i-1 := by rw [← he]
  · exact Or.inl (hx (hi.symm.trans hj)).symm
  · have he := hx (hi.symm.trans hj)
    exact (hne (add_right_cancel he)).elim

/-- Intersection of consecutive coordinate pairs is exactly their
common middle coordinate. -/
theorem common_middle_unique (x : Fin 6 → U) (hx : Function.Injective x)
    (i : Fin 6) (t : U)
    (h1 : t ∈ ({x i,x (i+1)} : Finset U))
    (h2 : t ∈ ({x (i+1),x ((i+1)+1)} : Finset U)) :
    t = x (i+1) := by
  simp only [Finset.mem_insert,Finset.mem_singleton] at h1 h2
  rcases h1 with h1 | h1
  · rcases h2 with h2 | h2
    · exact h2
    · have he := hx (h1.symm.trans h2)
      have hh : (i+1)+1 = i+2 := by abel
      rw [hh] at he
      exact (six_skip_ne i he).elim
  · exact h1

/-- Once edge pairs in order are fixed, every vertex is recovered
from the two incident pairs, including the wraparound vertex. -/
theorem ordered_pairs_recover (x y : Fin 6 → U) (hx : Function.Injective x)
    (h : ∀ i : Fin 6, ({y i,y (i+1)} : Finset U) = {x i,x (i+1)}) :
    y = x := by
  funext j
  let i : Fin 6 := j-1
  have he : i+1 = j := by dsimp [i]; abel
  have h1 : y (i+1) ∈ ({x i,x (i+1)} : Finset U) := by
    rw [← h i]
    simp
  have h2 : y (i+1) ∈ ({x (i+1),x ((i+1)+1)} : Finset U) := by
    rw [← h (i+1)]
    simp
  have hh := common_middle_unique x hx i (y (i+1)) h1 h2
  simpa only [he] using hh

end Labels

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y]

/-- Literal ambient flags, with no sample or selected-owner premise.
Both coordinate sequences must be injective. -/
def properLabels (f : P → Finset X) (g : L → Finset Y)
    (z : Fin 6 → X × Y) (o : Fin 6 → P × L) : Prop :=
  Function.Injective (fun i => (z i).1) ∧
  Function.Injective (fun i => (z i).2) ∧
  ∀ i : Fin 6, f (o i).1 = {(z i).1,(z (i+1)).1} ∧
    g (o i).2 = {(z i).2,(z (i+1)).2}

noncomputable def flagsOf (o : Fin 6 → P × L) : Finset (P × L) :=
  Finset.univ.image o

theorem proper_owner_injective (f : P → Finset X) (g : L → Finset Y)
    (z : Fin 6 → X × Y) (o : Fin 6 → P × L)
    (h : properLabels f g z o) : Function.Injective o := by
  intro i j he
  apply cyclic_pair_injective (fun i => (z i).1) h.1
  exact (h.2.2 i).1.symm.trans
    ((congrArg (fun a : P × L => f a.1) he).trans (h.2.2 j).1)

theorem proper_flags_card (f : P → Finset X) (g : L → Finset Y)
    (z : Fin 6 → X × Y) (o : Fin 6 → P × L)
    (h : properLabels f g z o) : (flagsOf o).card = 6 := by
  classical
  unfold flagsOf
  rw [Finset.card_image_of_injective _ (proper_owner_injective f g z o h)]
  simp

/-- Equal literal sixsets force a cyclic reindexing of the owner
sequence. The first typed label cycle alone determines the order. -/
theorem same_flags_owner_order (f : P → Finset X) (g : L → Finset Y)
    (z w : Fin 6 → X × Y) (o t : Fin 6 → P × L)
    (hz : properLabels f g z o) (hw : properLabels f g w t)
    (he : flagsOf o = flagsOf t) :
    ∃ a : Fin 6, (∀ j, t j = o (a+j)) ∨ (∀ j, t j = o (a-j)) := by
  classical
  have hm (j : Fin 6) : ∃ i : Fin 6, o i = t j := by
    have hj : t j ∈ flagsOf t := by
      unfold flagsOf
      exact Finset.mem_image.mpr ⟨j,Finset.mem_univ _,rfl⟩
    rw [← he] at hj
    unfold flagsOf at hj
    obtain ⟨i,_,hi⟩ := Finset.mem_image.mp hj
    exact ⟨i,hi⟩
  choose s hs using hm
  have ht := proper_owner_injective f g w t hw
  have hsinj : Function.Injective s := by
    intro i j hij
    apply ht
    exact (hs i).symm.trans ((congrArg o hij).trans (hs j))
  have ha (j : Fin 6) : s (j+1) = s j+1 ∨ s (j+1) = s j-1 := by
    have hne : s j ≠ s (j+1) := fun h => six_next_ne j (hsinj h)
    have h1 : (w (j+1)).1 ∈ ({(z (s j)).1,(z (s j+1)).1} : Finset X) := by
      rw [← (hz.2.2 (s j)).1,hs j,(hw.2.2 j).1]
      simp
    have h2 : (w (j+1)).1 ∈
        ({(z (s (j+1))).1,(z (s (j+1)+1)).1} : Finset X) := by
      rw [← (hz.2.2 (s (j+1))).1,hs (j+1),(hw.2.2 (j+1)).1]
      simp
    exact pair_overlap_neighbors (fun i => (z i).1) hz.1 hne _ h1 h2
  refine ⟨s 0,?_⟩
  rcases six_order_dihedral s hsinj ha with h | h
  · exact Or.inl (fun j => (hs j).symm.trans (congrArg o (h j)))
  · exact Or.inr (fun j => (hs j).symm.trans (congrArg o (h j)))

/-- Forward edge reindexing induces the same shift of vertices. -/
theorem forward_vertices (f : P → Finset X) (g : L → Finset Y)
    (z w : Fin 6 → X × Y) (o t : Fin 6 → P × L)
    (hz : properLabels f g z o) (hw : properLabels f g w t)
    (a : Fin 6) (h : ∀ j, t j = o (a+j)) :
    act6 (a,false) z = w := by
  have hidx : Function.Injective (fun j : Fin 6 => a+j) :=
    fun _ _ he => add_left_cancel he
  have hx : (fun j => (w j).1) = (fun j : Fin 6 => (z (a+j)).1) := by
    apply ordered_pairs_recover _ _ (hz.1.comp hidx)
    intro j
    have he : a+(j+1) = (a+j)+1 := by abel
    change ({(w j).1,(w (j+1)).1} : Finset X) =
      {(z (a+j)).1,(z (a+(j+1))).1}
    rw [← (hw.2.2 j).1,h j,(hz.2.2 (a+j)).1,he]
  have hy : (fun j => (w j).2) = (fun j : Fin 6 => (z (a+j)).2) := by
    apply ordered_pairs_recover _ _ (hz.2.1.comp hidx)
    intro j
    have he : a+(j+1) = (a+j)+1 := by abel
    change ({(w j).2,(w (j+1)).2} : Finset Y) =
      {(z (a+j)).2,(z (a+(j+1))).2}
    rw [← (hw.2.2 j).2,h j,(hz.2.2 (a+j)).2,he]
  funext j
  exact Prod.ext (congrFun hx j).symm (congrFun hy j).symm

/-- Reversal of EDGE order has a one-position offset in VERTEX order:
t(j)=o(a-j) implies w(j)=z(a+1-j). -/
theorem backward_vertices (f : P → Finset X) (g : L → Finset Y)
    (z w : Fin 6 → X × Y) (o t : Fin 6 → P × L)
    (hz : properLabels f g z o) (hw : properLabels f g w t)
    (a : Fin 6) (h : ∀ j, t j = o (a-j)) :
    act6 (a+1,true) z = w := by
  have hidx : Function.Injective (fun j : Fin 6 => a+1-j) :=
    index6_injective (a+1,true)
  have hx : (fun j => (w j).1) = (fun j : Fin 6 => (z (a+1-j)).1) := by
    apply ordered_pairs_recover _ _ (hz.1.comp hidx)
    intro j
    have h0 : a+1-j = (a-j)+1 := by abel
    have h1 : a+1-(j+1) = a-j := by abel
    change ({(w j).1,(w (j+1)).1} : Finset X) =
      {(z (a+1-j)).1,(z (a+1-(j+1))).1}
    rw [← (hw.2.2 j).1,h j,(hz.2.2 (a-j)).1,h0,h1,Finset.pair_comm]
  have hy : (fun j => (w j).2) = (fun j : Fin 6 => (z (a+1-j)).2) := by
    apply ordered_pairs_recover _ _ (hz.2.1.comp hidx)
    intro j
    have h0 : a+1-j = (a-j)+1 := by abel
    have h1 : a+1-(j+1) = a-j := by abel
    change ({(w j).2,(w (j+1)).2} : Finset Y) =
      {(z (a+1-j)).2,(z (a+1-(j+1))).2}
    rw [← (hw.2.2 j).2,h j,(hz.2.2 (a-j)).2,h0,h1,Finset.pair_comm]
  funext j
  exact Prod.ext (congrFun hx j).symm (congrFun hy j).symm

/-- Global inverse: equality of sixsets determines the same
unoriented cycle, even across different selector outcomes. -/
theorem same_flags_same_orbit [Fintype X] [Fintype Y]
    (f : P → Finset X) (g : L → Finset Y)
    (z w : Fin 6 → X × Y) (o t : Fin 6 → P × L)
    (hz : properLabels f g z o) (hw : properLabels f g w t)
    (he : flagsOf o = flagsOf t) : cycleOrbit z = cycleOrbit w := by
  obtain ⟨a,ha | ha⟩ := same_flags_owner_order f g z w o t hz hw he
  · exact (orbit_eq_of_mem z w ((mem_orbit z w).mpr
      ⟨(a,false),forward_vertices f g z w o t hz hw a ha⟩)).symm
  · exact (orbit_eq_of_mem z w ((mem_orbit z w).mpr
      ⟨(a+1,true),backward_vertices f g z w o t hz hw a ha⟩)).symm

/-- The finite family of actual original sixsets supporting proper
cycles in FULL A. It counts original flag sets, not embeddings. -/
noncomputable def sourceSixsets (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : Finset (Finset (P × L)) := by
  classical
  exact A.powerset.filter (fun S =>
    ∃ (z : Fin 6 → X × Y) (o : Fin 6 → P × L),
      properLabels f g z o ∧ flagsOf o = S)

theorem mem_source_sixsets (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : Finset (P × L)) :
    S ∈ sourceSixsets A f g ↔ S ⊆ A ∧
      ∃ (z : Fin 6 → X × Y) (o : Fin 6 → P × L),
        properLabels f g z o ∧ flagsOf o = S := by
  classical
  simp [sourceSixsets]

theorem source_sixset_card (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : Finset (P × L)) (h : S ∈ sourceSixsets A f g) :
    S.card = 6 := by
  obtain ⟨_,z,o,hp,he⟩ := (mem_source_sixsets A f g S).mp h
  rw [← he]
  exact proper_flags_card f g z o hp

theorem source_sixset_unique_orbit [Fintype X] [Fintype Y]
    (A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (S : Finset (P × L))
    (h : S ∈ sourceSixsets A f g) :
    ∃! c : Finset (Fin 6 → X × Y), ∃ (z : Fin 6 → X × Y) (o : Fin 6 → P × L),
      properLabels f g z o ∧ flagsOf o = S ∧ cycleOrbit z = c := by
  obtain ⟨_,z,o,hp,he⟩ := (mem_source_sixsets A f g S).mp h
  refine ⟨cycleOrbit z,⟨z,o,hp,he,rfl⟩,?_⟩
  rintro c ⟨w,t,hw,ht,hc⟩
  rw [← hc]
  exact (same_flags_same_orbit f g z w o t hp hw (he.trans ht.symm)).symm

end Source

section Selected
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

theorem selected_proper_labels (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z : Fin 6 → X × Y) (hz : z ∈ rootedSix (physicalGraph C f g ω))
    (o : Fin 6 → Owner C) (ho : cycleOwnerWitness C f g ω z o) :
    properLabels f g z (fun i => (o i).val) := by
  have h := selected_six_coordinates_injective C f g ω hfi hgi z hz
  exact ⟨h.1,h.2,fun i => (ho i).2⟩

theorem selected_original_mem_full (A C : Finset (P × L)) (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z : Fin 6 → X × Y) (hz : z ∈ rootedSix (physicalGraph C f g ω))
    (o : Fin 6 → Owner C) (ho : cycleOwnerWitness C f g ω z o) :
    originalSix o ∈ sourceSixsets A f g := by
  apply (mem_source_sixsets A f g _).mpr
  exact ⟨(original_six_subset o).trans hCA,z,fun i => (o i).val,
    selected_proper_labels C f g ω hfi hgi z hz o ho,rfl⟩

/-- The same original sixset in two different samples (even two
different COREs) cannot represent two distinct physical cycles. -/
theorem selected_cross_sample_inverse (C E : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (η : Sample (X := X) (Y := Y) E)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z w : Fin 6 → X × Y)
    (hz : z ∈ rootedSix (physicalGraph C f g ω))
    (hw : w ∈ rootedSix (physicalGraph E f g η))
    (o : Fin 6 → Owner C) (t : Fin 6 → Owner E)
    (ho : cycleOwnerWitness C f g ω z o) (ht : cycleOwnerWitness E f g η w t)
    (he : originalSix o = originalSix t) : cycleOrbit z = cycleOrbit w :=
  same_flags_same_orbit f g z w (fun i => (o i).val) (fun i => (t i).val)
    (selected_proper_labels C f g ω hfi hgi z hz o ho)
    (selected_proper_labels E f g η hfi hgi w hw t ht) he

end Selected

#print axioms six_next_ne
#print axioms six_skip_ne
#print axioms forward_forced
#print axioms backward_forced
#print axioms six_order_dihedral
#print axioms pair_overlap_neighbors
#print axioms common_middle_unique
#print axioms ordered_pairs_recover
#print axioms proper_owner_injective
#print axioms proper_flags_card
#print axioms same_flags_owner_order
#print axioms forward_vertices
#print axioms backward_vertices
#print axioms same_flags_same_orbit
#print axioms mem_source_sixsets
#print axioms source_sixset_card
#print axioms source_sixset_unique_orbit
#print axioms selected_proper_labels
#print axioms selected_original_mem_full
#print axioms selected_cross_sample_inverse

end Mathlab.GIO003.G6F14B
