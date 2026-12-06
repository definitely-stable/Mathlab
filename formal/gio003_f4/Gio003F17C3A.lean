import Gio003F17C2
import Mathlib.Data.Finset.Lattice.Fold
import Mathlib.Data.Finset.Powerset

/-! G6-F17-C3A: actual pair overlap sparsity and local PSD row-top
transfer. The centered regular-source matrix decomposition is a later slice. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17C3A
open scoped BigOperators Classical
open Mathlab.GIO003.G6F15C Mathlab.GIO003.G6F17C1

section Generic
variable {U X : Type*} [DecidableEq U] [Fintype X] [DecidableEq X]

noncomputable def overlapEntry (label : U → Finset X) (q z : U) : ℝ :=
  ∑ x : X, lab label q x * lab label z x

noncomputable def offSupport (R : Finset U) (label : U → Finset X)
    (q : U) : Finset U :=
  R.filter (fun z => q ≠ z ∧ (label q ∩ label z).Nonempty)

theorem overlap_entry_card (label : U → Finset X) (q z : U) :
    overlapEntry label q z = ((label q ∩ label z).card:ℝ) := by
  classical
  have he : (Finset.univ.filter (fun x : X => x ∈ label q ∧ x ∈ label z)) =
      label q ∩ label z := by ext x; simp
  unfold overlapEntry
  rw [← he,Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
  apply Finset.sum_congr rfl
  intro x _
  by_cases hq : x ∈ label q <;> by_cases hz : x ∈ label z <;>
    simp [lab,ind,hq,hz]

theorem overlap_diag (R : Finset U) (label : U → Finset X)
    (hp : ∀ q ∈ R, (label q).card = 2) (q : U) (hq : q ∈ R) :
    overlapEntry label q q = 2 := by
  rw [overlap_entry_card,Finset.inter_self,hp q hq]
  norm_num

theorem overlap_off_card (R : Finset U) (label : U → Finset X)
    (hi : Function.Injective label) (hp : ∀ q ∈ R, (label q).card = 2)
    (q z : U) (hq : q ∈ R) (hz : z ∈ R) (hne : q ≠ z) :
    (label q ∩ label z).card ≤ 1 := by
  classical
  by_contra! h
  have hqsub : label q ∩ label z ⊆ label q := Finset.inter_subset_left
  have hzsub : label q ∩ label z ⊆ label z := Finset.inter_subset_right
  have hq' : label q ∩ label z = label q :=
    Finset.eq_of_subset_of_card_le hqsub (by rw [hp q hq]; omega)
  have hz' : label q ∩ label z = label z :=
    Finset.eq_of_subset_of_card_le hzsub (by rw [hp z hz]; omega)
  exact hne (hi (hq'.symm.trans hz'))

theorem overlap_off_indicator (R : Finset U) (label : U → Finset X)
    (hi : Function.Injective label) (hp : ∀ q ∈ R, (label q).card = 2)
    (q z : U) (hq : q ∈ R) (hz : z ∈ R) (hne : q ≠ z) :
    overlapEntry label q z = ind ((label q ∩ label z).Nonempty) := by
  classical
  rw [overlap_entry_card]
  have hc := overlap_off_card R label hi hp q z hq hz hne
  by_cases hn : (label q ∩ label z).Nonempty
  · have hh := Finset.card_pos.mpr hn
    have he : (label q ∩ label z).card = 1 := by omega
    simp [ind,hn,he]
  · have he := Finset.not_nonempty_iff_eq_empty.mp hn
    simp [ind,hn,he]

/-- Exact D7 capacity 2(a-2), not the looser 2a bound.
Each of the two symbol fibres loses the row itself. -/
theorem off_support_cap (R : Finset U) (label : U → Finset X)
    (hi : Function.Injective label) (hp : ∀ q ∈ R, (label q).card = 2)
    (q : U) (hq : q ∈ R) :
    (offSupport R label q).card ≤ 2*(Fintype.card X-2) := by
  classical
  let T (x : X) := (R.filter (fun z => x ∈ label z)).erase q
  have hsub : offSupport R label q ⊆ (label q).biUnion T := by
    intro z hz
    obtain ⟨hzR,hne,hinter⟩ := Finset.mem_filter.mp hz
    obtain ⟨x,hx⟩ := hinter
    obtain ⟨hxq,hxz⟩ := Finset.mem_inter.mp hx
    exact Finset.mem_biUnion.mpr ⟨x,hxq,
      Finset.mem_erase.mpr ⟨hne.symm,Finset.mem_filter.mpr ⟨hzR,hxz⟩⟩⟩
  have hc (x : X) (hx : x ∈ label q) : (T x).card ≤ Fintype.card X-2 := by
    have hmem : q ∈ R.filter (fun z => x ∈ label z) :=
      Finset.mem_filter.mpr ⟨hq,hx⟩
    have hcap := fiber_pair_card_cap R label hi hp x
    dsimp only [T]
    rw [Finset.card_erase_of_mem hmem]
    omega
  calc
    _ ≤ ((label q).biUnion T).card := Finset.card_le_card hsub
    _ ≤ ∑ x ∈ label q, (T x).card := Finset.card_biUnion_le
    _ ≤ ∑ _x ∈ label q, (Fintype.card X-2) := Finset.sum_le_sum hc
    _ = _ := by simp [hp q hq]

end Generic

section Top
variable {U : Type*} [DecidableEq U]

/-- All subsets of the original offdiagonal row of size at most h.
The empty set is included, including when h=0. -/
noncomputable def topChoices (R : Finset U) (q : U) (h : ℕ) :
    Finset (Finset U) :=
  (R.erase q).powerset.filter (fun S => S.card ≤ h)

theorem top_choices_nonempty (R : Finset U) (q : U) (h : ℕ) :
    (topChoices R q h).Nonempty := by
  classical
  refine ⟨∅,?_⟩
  simp [topChoices]

/-- Exact finite maximum of the positive weights of an admissible
offdiagonal subset, i.e. the D7 row-top budget. Independent of labels. -/
noncomputable def rowTop (R : Finset U) (W : U → U → ℝ) (q : U) (h : ℕ) : ℝ :=
  (topChoices R q h).sup' (top_choices_nonempty R q h)
    (fun S => ∑ z ∈ S, max 0 (W q z))

theorem row_top_subset (R : Finset U) (W : U → U → ℝ) (q : U) (h : ℕ)
    (S : Finset U) (hS : S ⊆ R.erase q) (hc : S.card ≤ h) :
    (∑ z ∈ S, W q z) ≤ rowTop R W q h := by
  classical
  have hm : S ∈ topChoices R q h :=
    Finset.mem_filter.mpr ⟨Finset.mem_powerset.mpr hS,hc⟩
  calc
    _ ≤ ∑ z ∈ S, max 0 (W q z) :=
      Finset.sum_le_sum (fun z _ => le_max_right _ _)
    _ ≤ _ := Finset.le_sup' (fun T => ∑ z ∈ T, max 0 (W q z)) hm

noncomputable def localBudget (R : Finset U) (W : U → U → ℝ) (h : ℕ) : ℝ :=
  2*(∑ q ∈ R, W q q)+∑ q ∈ R, rowTop R W q h

noncomputable def quadratic (R : Finset U) (W : U → U → ℝ) (v : U → ℝ) : ℝ :=
  ∑ q ∈ R, ∑ z ∈ R, W q z * (v q * v z)

/-- Literal real PSD quadratic-form definition on the finite active
source. Symmetry is explicit, and the test vectors are arbitrary. -/
def sourcePSD (R : Finset U) (W : U → U → ℝ) : Prop :=
  (∀ q ∈ R, ∀ z ∈ R, W q z = W z q) ∧
  ∀ v : U → ℝ, 0 ≤ quadratic R W v

theorem quadratic_sub (R : Finset U) (W D : U → U → ℝ) (v : U → ℝ) :
    quadratic R (fun q z => W q z-D q z) v =
      quadratic R W v-quadratic R D v := by
  unfold quadratic
  simp only [sub_mul,Finset.sum_sub_distrib]

end Top

section Transfer
variable {U X : Type*} [DecidableEq U] [Fintype X] [DecidableEq X]

/-- The factor-matrix pairing, directly with the literal F17-C1 labels. -/
noncomputable def labelPairing (R : Finset U) (W : U → U → ℝ)
    (label : U → Finset X) : ℝ :=
  ∑ x : X, quadratic R W (fun q => lab label q x)

theorem pairing_entries (R : Finset U) (W : U → U → ℝ) (label : U → Finset X) :
    labelPairing R W label = ∑ q ∈ R, ∑ z ∈ R, W q z * overlapEntry label q z := by
  unfold labelPairing quadratic overlapEntry
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro q _
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro z _
  rw [Finset.mul_sum]

theorem overlap_pairing_exact (R : Finset U) (rel : U → U → Prop)
    (label : U → Finset X) :
    overlapMass R rel label = labelPairing R (col rel) label := rfl

theorem pairing_psd_mono (R : Finset U) (W D : U → U → ℝ)
    (label : U → Finset X) (h : sourcePSD R (fun q z => W q z-D q z)) :
    labelPairing R D label ≤ labelPairing R W label := by
  unfold labelPairing
  apply Finset.sum_le_sum
  intro x _
  have hx := h.2 (fun q => lab label q x)
  rw [quadratic_sub] at hx
  exact sub_nonneg.mp hx

theorem overlap_row_exact (R : Finset U) (W : U → U → ℝ) (label : U → Finset X)
    (hi : Function.Injective label) (hp : ∀ q ∈ R, (label q).card = 2)
    (q : U) (hq : q ∈ R) :
    (∑ z ∈ R, W q z*overlapEntry label q z) =
      2*W q q+∑ z ∈ offSupport R label q, W q z := by
  classical
  have hdiag : (∑ z ∈ R, if q=z then 2*W q q else 0) = 2*W q q := by
    rw [Finset.sum_eq_single q]
    · simp
    · intro z _ hne
      simp [Ne.symm hne]
    · intro hn
      exact (hn hq).elim
  rw [← hdiag]
  unfold offSupport
  rw [Finset.sum_filter,← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro z hz
  by_cases he : q=z
  · subst z
    rw [overlap_diag R label hp q hq]
    simp
    <;> ring
  · rw [overlap_off_indicator R label hi hp q z hq hz he]
    by_cases hn : (label q ∩ label z).Nonempty <;> simp [he,hn,ind]

theorem pairing_rowtop_bound (R : Finset U) (W : U → U → ℝ)
    (label : U → Finset X) (hi : Function.Injective label)
    (hp : ∀ q ∈ R, (label q).card = 2) :
    labelPairing R W label ≤ localBudget R W (2*(Fintype.card X-2)) := by
  rw [pairing_entries]
  calc
    _ = ∑ q ∈ R, (2*W q q+∑ z ∈ offSupport R label q, W q z) :=
      Finset.sum_congr rfl (fun q hq => overlap_row_exact R W label hi hp q hq)
    _ ≤ ∑ q ∈ R, (2*W q q+rowTop R W q (2*(Fintype.card X-2))) := by
      apply Finset.sum_le_sum
      intro q hq
      have hsub : offSupport R label q ⊆ R.erase q := by
        intro z hz
        obtain ⟨hzR,hne,_⟩ := Finset.mem_filter.mp hz
        exact Finset.mem_erase.mpr ⟨hne.symm,hzR⟩
      exact add_le_add le_rfl (row_top_subset R W q _ _ hsub
        (off_support_cap R label hi hp q hq))
    _ = _ := by
      unfold localBudget
      rw [Finset.sum_add_distrib,Finset.mul_sum]

/-- D7 Loewner transfer on the same pair matrix. The row-top budget is
independent of label and no sign restriction on W's offdiagonals is needed. -/
theorem psd_rowtop_transfer (R : Finset U) (W D : U → U → ℝ)
    (label : U → Finset X) (hi : Function.Injective label)
    (hp : ∀ q ∈ R, (label q).card = 2)
    (hdom : sourcePSD R (fun q z => W q z-D q z))
    (B : ℝ) (hbudget : localBudget R W (2*(Fintype.card X-2)) ≤ B) :
    labelPairing R D label ≤ B :=
  (pairing_psd_mono R W D label hdom).trans
    ((pairing_rowtop_bound R W label hi hp).trans hbudget)

end Transfer

#print axioms overlap_entry_card
#print axioms overlap_diag
#print axioms overlap_off_card
#print axioms overlap_off_indicator
#print axioms off_support_cap
#print axioms top_choices_nonempty
#print axioms row_top_subset
#print axioms quadratic_sub
#print axioms pairing_entries
#print axioms overlap_pairing_exact
#print axioms pairing_psd_mono
#print axioms overlap_row_exact
#print axioms pairing_rowtop_bound
#print axioms psd_rowtop_transfer
end Mathlab.GIO003.G6F17C3A
