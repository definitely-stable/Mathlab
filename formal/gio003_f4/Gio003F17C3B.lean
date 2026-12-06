import Gio003F17C3A

/-! G6-F17-C3B: centered regular-source matrix decomposition and
literal ordered overlap budget from the accepted D7 row-top transfer. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17C3B
open scoped BigOperators Classical
open Mathlab.GIO003.G6F15C Mathlab.GIO003.G6F17C1 Mathlab.GIO003.G6F17C3A

section Center
variable {U : Type*} [DecidableEq U]

noncomputable def center (R : Finset U) (q z : U) : ℝ :=
  ind (q=z)-1/(R.card:ℝ)

noncomputable def mulOn (R : Finset U) (A B : U → U → ℝ) (q z : U) : ℝ :=
  ∑ p ∈ R, A q p * B p z

noncomputable def centeredCutoff (R : Finset U) (A : U → U → ℝ)
    (c : ℝ) : U → U → ℝ :=
  mulOn R (mulOn R (center R) (fun q z => A q z-c*ind (q=z))) (center R)

theorem delta_sum (R : Finset U) (q : U) (hq : q ∈ R) (f : U → ℝ) :
    (∑ z ∈ R, ind (q=z)*f z) = f q := by
  classical
  rw [Finset.sum_eq_single q]
  · simp [ind]
  · intro z _ hne
    simp [ind,Ne.symm hne]
  · intro hn
    exact (hn hq).elim

theorem center_left_mul (R : Finset U) (B : U → U → ℝ)
    (q : U) (hq : q ∈ R) (z : U) :
    mulOn R (center R) B q z =
      B q z-(1/(R.card:ℝ))*(∑ p ∈ R, B p z) := by
  unfold mulOn center
  simp only [sub_mul,Finset.sum_sub_distrib,← Finset.mul_sum]
  rw [delta_sum R q hq]

theorem center_right_mul (R : Finset U) (B : U → U → ℝ)
    (q z : U) (hz : z ∈ R) :
    mulOn R B (center R) q z =
      B q z-(1/(R.card:ℝ))*(∑ p ∈ R, B q p) := by
  unfold mulOn center
  simp only [mul_sub,Finset.sum_sub_distrib,← Finset.sum_mul]
  have h : (∑ p ∈ R, B q p*ind (p=z)) = B q z := by
    calc
      _ = ∑ p ∈ R, ind (z=p)*B q p := by
        apply Finset.sum_congr rfl
        intro p _
        by_cases he : z=p
        · subst p
          simp [ind]
        · simp [ind,he,Ne.symm he]
      _ = _ := delta_sum R z hz _
  rw [h]
  ring

/-- Left and right centering of a regular symmetric matrix. The
literal product is used, not a separately postulated remainder. -/
theorem centered_cutoff_entry (R : Finset U) (A : U → U → ℝ)
    (hR : R.Nonempty) (k c : ℝ)
    (hs : ∀ q ∈ R, ∀ z ∈ R, A q z = A z q)
    (hr : ∀ q ∈ R, (∑ z ∈ R, A q z) = k)
    (q : U) (hq : q ∈ R) (z : U) (hz : z ∈ R) :
    centeredCutoff R A c q z =
      A q z-c*ind (q=z)-(k-c)/(R.card:ℝ) := by
  classical
  let B : U → U → ℝ := fun q z => A q z-c*ind (q=z)
  have hn : (R.card:ℝ) ≠ 0 := by
    have hc : 0 < R.card := Finset.card_pos.mpr hR
    exact ne_of_gt (by exact_mod_cast hc)
  have hb (p : U) (hp : p ∈ R) : (∑ w ∈ R, B p w) = k-c := by
    have hdelta : (∑ w ∈ R, ind (p=w)) = 1 := by
      simpa only [mul_one] using delta_sum R p hp (fun _ => (1:ℝ))
    unfold B
    rw [Finset.sum_sub_distrib,← Finset.mul_sum,hr p hp,hdelta,mul_one]
  have hbs (p : U) (hp : p ∈ R) (w : U) (hw : w ∈ R) : B p w = B w p := by
    dsimp only [B]
    rw [hs p hp w hw]
    by_cases he : p=w
    · subst w
      rfl
    · simp [ind,he,Ne.symm he]
  have hbc (w : U) (hw : w ∈ R) : (∑ p ∈ R, B p w) = k-c := by
    calc
      _ = ∑ p ∈ R, B w p := Finset.sum_congr rfl (fun p hp => hbs p hp w hw)
      _ = _ := hb w hw
  have hleft (w : U) (hw : w ∈ R) :
      mulOn R (center R) B q w = B q w-(k-c)/(R.card:ℝ) := by
    rw [center_left_mul R B q hq w,hbc w hw]
    ring
  have hzero : (∑ w ∈ R, mulOn R (center R) B q w) = 0 := by
    calc
      _ = ∑ w ∈ R, (B q w-(k-c)/(R.card:ℝ)) :=
        Finset.sum_congr rfl hleft
      _ = _ := by
        rw [Finset.sum_sub_distrib,hb q hq,Finset.sum_const]
        simp only [nsmul_eq_mul]
        field_simp
        <;> ring
  change mulOn R (mulOn R (center R) B) (center R) q z = _
  rw [center_right_mul R (mulOn R (center R) B) q z hz,hzero,hleft z hz]
  simp [B]

theorem regular_center_decomposition (R : Finset U) (A : U → U → ℝ)
    (hR : R.Nonempty) (k c : ℝ)
    (hs : ∀ q ∈ R, ∀ z ∈ R, A q z = A z q)
    (hr : ∀ q ∈ R, (∑ z ∈ R, A q z) = k)
    (q : U) (hq : q ∈ R) (z : U) (hz : z ∈ R) :
    A q z = k/(R.card:ℝ)+c*center R q z+centeredCutoff R A c q z := by
  rw [centered_cutoff_entry R A hR k c hs hr q hq z hz]
  unfold center
  ring

end Center

section Pairing
variable {U X : Type*} [DecidableEq U] [Fintype X] [DecidableEq X]

theorem pairing_congr_on (R : Finset U) (A B : U → U → ℝ) (label : U → Finset X)
    (h : ∀ q ∈ R, ∀ z ∈ R, A q z = B q z) :
    labelPairing R A label = labelPairing R B label := by
  rw [pairing_entries,pairing_entries]
  apply Finset.sum_congr rfl
  intro q hq
  apply Finset.sum_congr rfl
  intro z hz
  rw [h q hq z hz]

theorem pairing_add (R : Finset U) (A B : U → U → ℝ) (label : U → Finset X) :
    labelPairing R (fun q z => A q z+B q z) label =
      labelPairing R A label+labelPairing R B label := by
  unfold labelPairing quadratic
  simp only [add_mul,Finset.sum_add_distrib]

theorem pairing_sub (R : Finset U) (A B : U → U → ℝ) (label : U → Finset X) :
    labelPairing R (fun q z => A q z-B q z) label =
      labelPairing R A label-labelPairing R B label := by
  unfold labelPairing
  simp only [quadratic_sub,Finset.sum_sub_distrib]

theorem pairing_smul (R : Finset U) (A : U → U → ℝ) (label : U → Finset X)
    (c : ℝ) :
    labelPairing R (fun q z => c*A q z) label = c*labelPairing R A label := by
  unfold labelPairing quadratic
  simp only [mul_assoc,Finset.mul_sum]

theorem pairing_constant (R : Finset U) (label : U → Finset X) (c : ℝ) :
    labelPairing R (fun _ _ => c) label = c*(∑ x : X, fiberMass R label x ^ 2) := by
  calc
    _ = labelPairing R (fun q z => c*(fun (_ _ : U) => (1:ℝ)) q z) label := by simp
    _ = _ := by
      rw [pairing_smul]
      congr 1
      unfold labelPairing quadratic
      simp only [one_mul]
      exact all_pair_mass R label

theorem pairing_diagonal (R : Finset U) (label : U → Finset X)
    (hp : ∀ q ∈ R, (label q).card = 2) :
    labelPairing R (fun q z => ind (q=z)) label = 2*(R.card:ℝ) :=
  diag_mass R label hp

/-- Exact a-1 principal contribution. The natural subtraction is cast
only after the fibre cap, avoiding any empty-alphabet convention. -/
theorem fiber_square_sharp (R : Finset U) (label : U → Finset X)
    (hi : Function.Injective label) (hp : ∀ q ∈ R, (label q).card = 2) :
    (∑ x : X, fiberMass R label x ^ 2) ≤
      2*(R.card:ℝ)*((Fintype.card X-1:ℕ):ℝ) := by
  have h0 (x : X) : 0 ≤ fiberMass R label x := by rw [fiber_mass_card]; positivity
  have hc (x : X) : fiberMass R label x ≤ ((Fintype.card X-1:ℕ):ℝ) := by
    rw [fiber_mass_card]
    exact_mod_cast fiber_pair_card_cap R label hi hp x
  calc
    _ ≤ ∑ x : X, (((Fintype.card X-1:ℕ):ℝ)*fiberMass R label x) := by
      apply Finset.sum_le_sum
      intro x _
      rw [pow_two]
      exact mul_le_mul_of_nonneg_right (hc x) (h0 x)
    _ = _ := by rw [← Finset.mul_sum,fiber_mass_total R label hp]; ring

theorem principal_pairing_cap (R : Finset U) (label : U → Finset X)
    (hR : R.Nonempty) (hi : Function.Injective label)
    (hp : ∀ q ∈ R, (label q).card = 2) (k : ℝ) (hk : 0 ≤ k) :
    labelPairing R (fun _ _ => k/(R.card:ℝ)) label ≤
      2*k*((Fintype.card X-1:ℕ):ℝ) := by
  have hn : 0 < (R.card:ℝ) := by exact_mod_cast Finset.card_pos.mpr hR
  rw [pairing_constant]
  calc
    _ ≤ (k/(R.card:ℝ))*(2*(R.card:ℝ)*((Fintype.card X-1:ℕ):ℝ)) :=
      mul_le_mul_of_nonneg_left (fiber_square_sharp R label hi hp) (div_nonneg hk hn.le)
    _ = _ := by
      field_simp
      <;> ring

theorem center_pairing_cap (R : Finset U) (label : U → Finset X)
    (hp : ∀ q ∈ R, (label q).card = 2) :
    labelPairing R (center R) label ≤ 2*(R.card:ℝ) := by
  unfold center
  rw [pairing_sub,pairing_diagonal R label hp,pairing_constant]
  have hh : 0 ≤ (1/(R.card:ℝ))*(∑ x : X, fiberMass R label x ^ 2) := by positivity
  linarith only [hh]

theorem regular_overlap_cap (R : Finset U) (rel : U → U → Prop)
    (label : U → Finset X) (W : U → U → ℝ)
    (hR : R.Nonempty) (hi : Function.Injective label)
    (hp : ∀ q ∈ R, (label q).card = 2)
    (k c B : ℝ) (hk : 0 ≤ k) (hc : 0 ≤ c)
    (hs : ∀ q ∈ R, ∀ z ∈ R, col rel q z = col rel z q)
    (hr : ∀ q ∈ R, (∑ z ∈ R, col rel q z) = k)
    (_hW : sourcePSD R W)
    (hdom : sourcePSD R (fun q z => W q z-centeredCutoff R (col rel) c q z))
    (hbudget : localBudget R W (2*(Fintype.card X-2)) ≤ B) :
    overlapMass R rel label ≤
      2*k*((Fintype.card X-1:ℕ):ℝ)+2*c*(R.card:ℝ)+B := by
  rw [overlap_pairing_exact]
  have hd := psd_rowtop_transfer R W (centeredCutoff R (col rel) c)
    label hi hp hdom B hbudget
  have hcenter := mul_le_mul_of_nonneg_left (center_pairing_cap R label hp) hc
  have hprincipal := principal_pairing_cap R label hR hi hp k hk
  calc
    _ = labelPairing R (fun q z =>
        k/(R.card:ℝ)+c*center R q z+centeredCutoff R (col rel) c q z) label :=
      pairing_congr_on R _ _ label (regular_center_decomposition R (col rel) hR k c hs hr)
    _ = labelPairing R (fun _ _ => k/(R.card:ℝ)) label+
        c*labelPairing R (center R) label+
        labelPairing R (centeredCutoff R (col rel) c) label := by
      rw [pairing_add,pairing_add,pairing_smul]
    _ ≤ _ := by linarith only [hd,hcenter,hprincipal]

end Pairing

section Scale
/-- Fixed source constants: the principal term is O(r^(7/2)),
so r>=1 absorbs it into the exact r^4 overlap budget. -/
theorem overlap_scale (O k a c V B k0 a0 ell v0 M j0 r u : ℝ)
    (hk : 0 ≤ k) (ha : 0 ≤ a) (hc : 0 ≤ c) (hV : 0 ≤ V)
    (hk0 : 0 ≤ k0) (ha0 : 0 ≤ a0) (he : 0 ≤ ell) (hv0 : 0 ≤ v0)
    (hr : 1 ≤ r) (hu : 1 ≤ u) (hs : u^2=r)
    (hO : O ≤ 2*k*a+2*c*V+B)
    (hkcap : k ≤ k0*r^2) (hacap : a ≤ a0*r*u)
    (hccap : c ≤ ell*r) (hVcap : V ≤ v0*r^3)
    (hB : B ≤ M*r^4) (hj : 2*k0*a0+2*ell*v0+M ≤ 2*j0) :
    O ≤ 2*j0*r^4 := by
  have hr0 : 0 ≤ r := by linarith
  have hu0 : 0 ≤ u := by linarith
  have hur : u ≤ r := by nlinarith [mul_nonneg hu0 (show 0 ≤ u-1 by linarith)]
  calc
    _ ≤ _ := hO
    _ ≤ 2*(k0*r^2)*(a0*r*r)+2*(ell*r)*(v0*r^3)+M*r^4 := by
      have hac : a ≤ a0*r*r := hacap.trans (by gcongr)
      gcongr
    _ = (2*k0*a0+2*ell*v0+M)*r^4 := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_right hj (by positivity)

end Scale

#print axioms delta_sum
#print axioms center_left_mul
#print axioms center_right_mul
#print axioms centered_cutoff_entry
#print axioms regular_center_decomposition
#print axioms pairing_congr_on
#print axioms pairing_add
#print axioms pairing_sub
#print axioms pairing_smul
#print axioms pairing_constant
#print axioms pairing_diagonal
#print axioms fiber_square_sharp
#print axioms principal_pairing_cap
#print axioms center_pairing_cap
#print axioms regular_overlap_cap
#print axioms overlap_scale
end Mathlab.GIO003.G6F17C3B
