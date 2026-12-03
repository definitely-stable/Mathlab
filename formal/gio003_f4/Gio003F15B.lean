import Gio003F15A

/-! G6-F15-B. Literal unselected CORE fourth trace, proper endpoint
matrix from F13-B, and exact original coordinate-return correction.
No bipartiteness, regularity, source girth or spectral hypotheses. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F15B

open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13B
open Mathlab.GIO003.G6F13C1B Mathlab.GIO003.G6F13C2
open Mathlab.GIO003.G6F15A

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

def goodEnds (u w : X × Y) : Prop := u.1 ≠ w.1 ∧ u.2 ≠ w.2

def twoWalkOK (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u v w : X × Y) : Prop :=
  (hostGraph C f g).Adj u v ∧ (hostGraph C f g).Adj w v

/-- Endpoint mask is equivalent to F13-B's literal proper walk. -/
theorem proper_seq2_iff (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u v w : X × Y) :
    properHost C f g (seq2 u v w) ↔
      twoWalkOK C f g u v w ∧ goodEnds u w := by
  constructor
  · rintro ⟨hx,hy,hw⟩
    have h01 : (hostGraph C f g).Adj u v := by
      simpa [seq2] using hw (0 : Fin 2)
    have h12 : (hostGraph C f g).Adj v w := by
      simpa [seq2] using hw (1 : Fin 2)
    refine ⟨⟨h01,h12.symm⟩,?_,?_⟩
    · intro he
      have hh : (seq2 u v w (0 : Fin 3)).1 =
          (seq2 u v w (2 : Fin 3)).1 := by simpa [seq2] using he
      exact (by decide : (0 : Fin 3) ≠ 2) (hx hh)
    · intro he
      have hh : (seq2 u v w (0 : Fin 3)).2 =
          (seq2 u v w (2 : Fin 3)).2 := by simpa [seq2] using he
      exact (by decide : (0 : Fin 3) ≠ 2) (hy hh)
  · rintro ⟨⟨hu,hw⟩,hx,hy⟩
    have hux : u.1 ≠ v.1 := hu.1
    have huy : u.2 ≠ v.2 := hu.2.1
    have hwx : w.1 ≠ v.1 := hw.1
    have hwy : w.2 ≠ v.2 := hw.2.1
    refine ⟨?_,?_,?_⟩
    · intro i j h
      fin_cases i <;> fin_cases j <;> simp_all [seq2, eq_comm]
    · intro i j h
      fin_cases i <;> fin_cases j <;> simp_all [seq2, eq_comm]
    · intro i
      fin_cases i
      · simpa [seq2] using hu
      · simpa [seq2] using hw.symm

noncomputable def twoCount (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u w : X × Y) : ℝ :=
  eligibleCount (fun v => twoWalkOK C f g u v w)

noncomputable def properCount (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u w : X × Y) : ℝ :=
  eligibleCount (fun v => properHost C f g (seq2 u v w))

noncomputable def improperCount (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u w : X × Y) : ℝ :=
  if goodEnds u w then 0 else twoCount C f g u w

theorem proper_count_mask (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u w : X × Y) :
    properCount C f g u w = if goodEnds u w then twoCount C f g u w else 0 := by
  classical
  unfold properCount twoCount eligibleCount
  simp_rw [proper_seq2_iff]
  by_cases h : goodEnds u w <;> simp [h]

theorem endpoint_split (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u w : X × Y) :
    twoCount C f g u w = properCount C f g u w + improperCount C f g u w ∧
    properCount C f g u w * improperCount C f g u w = 0 := by
  rw [proper_count_mask]
  unfold improperCount
  by_cases h : goodEnds u w <;> simp [h]

theorem two_count_matrix (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u w : X × Y) :
    twoCount C f g u w = (realAdj (hostGraph C f g) ^ 2) u w := by
  classical
  unfold twoCount eligibleCount
  rw [pow_two, Matrix.mul_apply]
  apply Finset.sum_congr rfl
  intro v _
  unfold realAdj twoWalkOK
  simp only [SimpleGraph.adjMatrix_apply]
  have hs : (hostGraph C f g).Adj v w ↔ (hostGraph C f g).Adj w v :=
    ⟨fun h => h.symm,fun h => h.symm⟩
  rw [hs]
  by_cases h1 : (hostGraph C f g).Adj u v <;>
    by_cases h2 : (hostGraph C f g).Adj w v <;> simp [h1,h2]

theorem two_count_nonneg (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u w : X × Y) : 0 ≤ twoCount C f g u w := by
  classical
  unfold twoCount eligibleCount
  apply Finset.sum_nonneg
  intro v _
  split_ifs <;> norm_num

theorem two_count_le_degree (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u w : X × Y) :
    twoCount C f g u w ≤ (degreeN (hostGraph C f g) u : ℝ) := by
  classical
  have hh : twoCount C f g u w ≤ twoCount C f g u u := by
    unfold twoCount eligibleCount twoWalkOK
    apply Finset.sum_le_sum
    intro v _
    by_cases h1 : (hostGraph C f g).Adj u v <;>
      by_cases h2 : (hostGraph C f g).Adj w v <;> simp [h1,h2]
  have he : twoCount C f g u u = (degreeN (hostGraph C f g) u : ℝ) := by
    rw [two_count_matrix,degreeN_eq_degree,pow_two]
    unfold realAdj
    exact (hostGraph C f g).adjMatrix_mul_self_apply_self u
  exact hh.trans_eq he

theorem improper_count_bounds (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D : ℕ) (hD : ∀ u, degreeN (hostGraph C f g) u ≤ D)
    (u w : X × Y) :
    0 ≤ improperCount C f g u w ∧ improperCount C f g u w ≤ (D : ℝ) := by
  unfold improperCount
  by_cases h : goodEnds u w
  · simp [h]
  · rw [if_neg h]
    exact ⟨two_count_nonneg C f g u w,
      (two_count_le_degree C f g u w).trans (by exact_mod_cast hD u)⟩

noncomputable def returnCount (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool) (u w : X × Y) : ℝ :=
  if typedReturn side u w then twoCount C f g u w else 0

theorem return_count_sum (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool) :
    (∑ u : X × Y, ∑ w : X × Y, returnCount C f g side u w) =
      ((literalReturns C f g side).card : ℝ) := by
  classical
  let term (u v w : X × Y) : ℝ :=
    if twoWalkOK C f g u v w ∧ typedReturn side u w then 1 else 0
  have he (u w : X × Y) : returnCount C f g side u w =
      ∑ v : X × Y, term u v w := by
    unfold returnCount twoCount eligibleCount term
    by_cases h : typedReturn side u w <;> simp [h]
  calc
    _ = ∑ u : X × Y, ∑ w : X × Y, ∑ v : X × Y, term u v w := by
      simp_rw [he]
    _ = ∑ u : X × Y, ∑ v : X × Y, ∑ w : X × Y, term u v w := by
      apply Finset.sum_congr rfl
      intro u _
      exact Finset.sum_comm
    _ = ∑ t : Walk2 X Y, term t.1 t.2.1 t.2.2 := by
      rw [Fintype.sum_prod_type' (fun u (vw : (X × Y) × (X × Y)) =>
        term u vw.1 vw.2)]
      apply Finset.sum_congr rfl
      intro u _
      exact (Fintype.sum_prod_type' (fun v w : X × Y => term u v w)).symm
    _ = _ := by
      unfold literalReturns
      rw [Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
      simp only [Nat.cast_one]
      apply Finset.sum_congr rfl
      intro t _
      by_cases h : (hostGraph C f g).Adj t.1 t.2.1 ∧
          (hostGraph C f g).Adj t.2.2 t.2.1 ∧ typedReturn side t.1 t.2.2 <;>
        simp [term,twoWalkOK,and_assoc,h]

theorem improper_le_typed (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u w : X × Y) :
    improperCount C f g u w ≤
      returnCount C f g true u w + returnCount C f g false u w := by
  have hn := two_count_nonneg C f g u w
  unfold improperCount returnCount typedReturn goodEnds
  by_cases hx : u.1 = w.1 <;> by_cases hy : u.2 = w.2 <;>
    simp [hx,hy] <;> linarith

theorem improper_mass_bound (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    (∑ u : X × Y, ∑ w : X × Y, improperCount C f g u w) ≤
      ((literalReturns C f g true).card : ℝ) +
      ((literalReturns C f g false).card : ℝ) := by
  rw [← return_count_sum C f g true, ← return_count_sum C f g false,
    ← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  intro u _
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_le_sum
  intro w _
  exact improper_le_typed C f g u w

theorem trace_four_split (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    Matrix.trace (realAdj (hostGraph C f g) ^ 4) =
      (∑ u : X × Y, ∑ w : X × Y, properCount C f g u w ^ 2) +
      (∑ u : X × Y, ∑ w : X × Y, improperCount C f g u w ^ 2) := by
  have ht := symmetric_trace_even (realAdj (hostGraph C f g))
    (real_adj_symm (hostGraph C f g)) 2
  change Matrix.trace (realAdj (hostGraph C f g) ^ 4) = _ at ht
  rw [ht, ← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro u _
  rw [← Finset.sum_add_distrib]
  apply Finset.sum_congr rfl
  intro w _
  rw [← two_count_matrix]
  have hs := endpoint_split C f g u w
  rw [hs.1]
  nlinarith only [hs.2]

theorem improper_square_bound (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D : ℕ) (hD : ∀ u, degreeN (hostGraph C f g) u ≤ D) :
    (∑ u : X × Y, ∑ w : X × Y, improperCount C f g u w ^ 2) ≤
      (D : ℝ) * (((literalReturns C f g true).card : ℝ) +
        ((literalReturns C f g false).card : ℝ)) := by
  calc
    _ ≤ ∑ u : X × Y, ∑ w : X × Y, (D : ℝ) * improperCount C f g u w := by
      apply Finset.sum_le_sum
      intro u _
      apply Finset.sum_le_sum
      intro w _
      obtain ⟨hn,hd⟩ := improper_count_bounds C f g D hD u w
      rw [pow_two]
      exact mul_le_mul_of_nonneg_right hd hn
    _ = (D : ℝ) * ∑ u : X × Y, ∑ w : X × Y, improperCount C f g u w := by
      simp_rw [Finset.mul_sum]
    _ ≤ _ := mul_le_mul_of_nonneg_left (improper_mass_bound C f g) (by positivity)

theorem host_trace4_original_bound (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D : ℕ)
    (hD : ∀ u, degreeN (hostGraph C f g) u ≤ D)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    Matrix.trace (realAdj (hostGraph C f g) ^ 4) ≤
      (∑ u : X × Y, ∑ w : X × Y,
        eligibleCount (fun v => properHost C f g (seq2 u v w)) ^ 2) +
      (D : ℝ) * (8 * (C.card : ℝ) + 4 * ((ownerGraph C f g).edgeFinset.card : ℝ)) := by
  classical
  have hn := literal_coordinate_return_identity C f g hfi hgi hf hg
  have hr : ((literalReturns C f g true).card : ℝ) +
      ((literalReturns C f g false).card : ℝ) =
      8 * (C.card : ℝ) + 4 * ((ownerGraph C f g).edgeFinset.card : ℝ) := by
    exact_mod_cast hn
  have hb := improper_square_bound C f g D hD
  rw [hr] at hb
  rw [trace_four_split]
  exact add_le_add (le_refl _) hb

theorem frozen_host_trace4_original_bound (I A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (D K : ℕ)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner (frozenCore I A f g D K), (f a.val.1).card = 2)
    (hg : ∀ a : Owner (frozenCore I A f g D K), (g a.val.2).card = 2) :
    let C := frozenCore I A f g D K
    Matrix.trace (realAdj (hostGraph C f g) ^ 4) ≤
      (∑ u : X × Y, ∑ w : X × Y,
        eligibleCount (fun v => properHost C f g (seq2 u v w)) ^ 2) +
      (D : ℝ) * (8 * (C.card : ℝ) + 4 * ((ownerGraph C f g).edgeFinset.card : ℝ)) := by
  dsimp only
  apply host_trace4_original_bound _ f g D _ hfi hgi hf hg
  intro v
  exact le_trans
    (degree_mono _ _ (host_mono (frozen_core_subset_low I A f g D K) f g) v)
    (low_host_degree_bound I f g D K v)

end Source

#print axioms proper_seq2_iff
#print axioms proper_count_mask
#print axioms endpoint_split
#print axioms two_count_matrix
#print axioms two_count_nonneg
#print axioms two_count_le_degree
#print axioms improper_count_bounds
#print axioms return_count_sum
#print axioms improper_le_typed
#print axioms improper_mass_bound
#print axioms trace_four_split
#print axioms improper_square_bound
#print axioms host_trace4_original_bound
#print axioms frozen_host_trace4_original_bound
end Mathlab.GIO003.G6F15B
