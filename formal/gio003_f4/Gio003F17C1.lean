import Gio003F17B

/-! G6-F17-C1: literal original Gram expansion, pair fibre occupancy,
and root-free scaling from the typed second-walk envelope.
The original geometric second-walk envelope and overlap budget are inputs. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17C1
open scoped BigOperators Classical
open Mathlab.GIO003.G6F16C
open Mathlab.GIO003.G6F15C

section Generic
variable {U X : Type*} [DecidableEq U] [Fintype X] [DecidableEq X]

noncomputable def rowCount (R : Finset U) (rel : U → U → Prop)
    (label : U → Finset X) (p : U) (x : X) : ℕ :=
  (R.filter (fun q => rel p q ∧ x ∈ label q)).card

noncomputable def lab (label : U → Finset X) (q : U) (x : X) : ℝ :=
  ind (x ∈ label q)

noncomputable def col (rel : U → U → Prop) (p q : U) : ℝ :=
  ind (rel p q)

noncomputable def commonKernel (R : Finset U) (rel : U → U → Prop)
    (q z : U) : ℝ := ∑ p ∈ R, col rel p q * col rel p z

noncomputable def fiberMass (R : Finset U) (label : U → Finset X) (x : X) : ℝ :=
  ∑ q ∈ R, lab label q x

noncomputable def overlapMass (R : Finset U) (rel : U → U → Prop)
    (label : U → Finset X) : ℝ :=
  ∑ x : X, ∑ q ∈ R, ∑ z ∈ R, col rel q z * (lab label q x * lab label z x)

theorem row_count_cast (R : Finset U) (rel : U → U → Prop)
    (label : U → Finset X) (p : U) (x : X) :
    (rowCount R rel label p x:ℝ) = ∑ q ∈ R, col rel p q * lab label q x := by
  classical
  unfold rowCount
  rw [Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
  apply Finset.sum_congr rfl
  intro q _
  by_cases h : rel p q <;> by_cases hx : x ∈ label q <;>
    simp [col,lab,ind,h,hx]

theorem finite_square_kernel (R : Finset U) (a : U → U → ℝ) (h : U → ℝ) :
    (∑ p ∈ R, (∑ q ∈ R, a p q*h q)^2) =
      ∑ q ∈ R, ∑ z ∈ R, (∑ p ∈ R, a p q*a p z)*(h q*h z) := by
  calc
    _ = ∑ p ∈ R, ∑ q ∈ R, ∑ z ∈ R, (a p q*h q)*(a p z*h z) := by
      apply Finset.sum_congr rfl
      intro p _
      rw [pow_two,Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro q _
      rw [Finset.mul_sum]
    _ = ∑ q ∈ R, ∑ p ∈ R, ∑ z ∈ R, (a p q*h q)*(a p z*h z) :=
      Finset.sum_comm
    _ = ∑ q ∈ R, ∑ z ∈ R, ∑ p ∈ R, (a p q*h q)*(a p z*h z) := by
      apply Finset.sum_congr rfl
      intro q _
      exact Finset.sum_comm
    _ = _ := by
      apply Finset.sum_congr rfl
      intro q _
      apply Finset.sum_congr rfl
      intro z _
      rw [Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro p _
      ring

/-- Literal F16-C Gram, not a new unrelated matrix norm. -/
theorem gram_kernel_identity (R : Finset U) (rel : U → U → Prop)
    (label : U → Finset X) :
    (gram R (rowCount R rel label):ℝ) =
      ∑ x : X, ∑ q ∈ R, ∑ z ∈ R, commonKernel R rel q z *
        (lab label q x * lab label z x) := by
  unfold gram
  simp only [Nat.cast_sum,Nat.cast_pow,row_count_cast]
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro x _
  exact finite_square_kernel R (col rel) (fun q => lab label q x)

theorem fiber_mass_card (R : Finset U) (label : U → Finset X) (x : X) :
    fiberMass R label x = ((R.filter (fun q => x ∈ label q)).card:ℝ) := by
  classical
  unfold fiberMass
  rw [Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
  apply Finset.sum_congr rfl
  intro q _
  by_cases h : x ∈ label q <;> simp [lab,ind,h]

theorem label_mass (label : U → Finset X) (q : U) :
    (∑ x : X, lab label q x) = ((label q).card:ℝ) := by
  classical
  have he : (Finset.univ.filter (fun x : X => x ∈ label q)) = label q := by
    ext x
    simp
  rw [← he,Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
  apply Finset.sum_congr rfl
  intro x _
  by_cases h : x ∈ label q <;> simp [lab,ind,h]

theorem fiber_mass_total (R : Finset U) (label : U → Finset X)
    (hpair : ∀ q ∈ R, (label q).card = 2) :
    (∑ x : X, fiberMass R label x) = 2*(R.card:ℝ) := by
  unfold fiberMass
  rw [Finset.sum_comm]
  calc
    _ = ∑ q ∈ R, (2:ℝ) := by
      apply Finset.sum_congr rfl
      intro q hq
      rw [label_mass,hpair q hq]
      norm_num
    _ = _ := by simp [mul_comm]

/-- Pair injectivity bounds every actual symbol fibre by a-1.
No assumption of independent label assignments. -/
theorem fiber_pair_card_cap (R : Finset U) (label : U → Finset X)
    (hinj : Function.Injective label) (hpair : ∀ q ∈ R, (label q).card = 2)
    (x : X) : (R.filter (fun q => x ∈ label q)).card ≤ Fintype.card X - 1 := by
  classical
  let S := R.filter (fun q => x ∈ label q)
  have he (q : U) (hq : q ∈ S) : ∃ y : X, y ≠ x ∧ label q = {x,y} := by
    obtain ⟨hqR,hx⟩ := Finset.mem_filter.mp hq
    have hc : ((label q).erase x).card = 1 := by
      rw [Finset.card_erase_of_mem hx,hpair q hqR]
    obtain ⟨y,hy⟩ := Finset.card_eq_one.mp hc
    have hym : y ∈ (label q).erase x := by rw [hy]; simp
    refine ⟨y,(Finset.mem_erase.mp hym).1,?_⟩
    rw [← Finset.insert_erase hx,hy]
  let other (q : U) : X := if h : q ∈ S then Classical.choose (he q h) else x
  have ho (q : U) (hq : q ∈ S) : other q ≠ x ∧ label q = {x,other q} := by
    dsimp only [other]
    rw [dif_pos hq]
    exact Classical.choose_spec (he q hq)
  have hcard : S.card ≤ ((Finset.univ : Finset X).erase x).card := by
    apply Finset.card_le_card_of_injOn other
    · intro q hq
      exact Finset.mem_erase.mpr ⟨(ho q hq).1,Finset.mem_univ _⟩
    · intro q hq z hz h
      apply hinj
      rw [(ho q hq).2,(ho z hz).2,h]
  rw [Finset.card_erase_of_mem (Finset.mem_univ x),Finset.card_univ] at hcard
  exact hcard

theorem fiber_square_cap (R : Finset U) (label : U → Finset X)
    (hinj : Function.Injective label) (hpair : ∀ q ∈ R, (label q).card = 2) :
    (∑ x : X, fiberMass R label x ^ 2) ≤
      2*(R.card:ℝ)*(Fintype.card X:ℝ) := by
  have h0 (x : X) : 0 ≤ fiberMass R label x := by
    rw [fiber_mass_card]
    positivity
  have hc (x : X) : fiberMass R label x ≤ (Fintype.card X:ℝ) := by
    rw [fiber_mass_card]
    exact_mod_cast (fiber_pair_card_cap R label hinj hpair x).trans (Nat.sub_le _ _)
  calc
    _ ≤ ∑ x : X, (Fintype.card X:ℝ)*fiberMass R label x := by
      apply Finset.sum_le_sum
      intro x _
      rw [pow_two]
      exact mul_le_mul_of_nonneg_right (hc x) (h0 x)
    _ = _ := by rw [← Finset.mul_sum,fiber_mass_total R label hpair]; ring

theorem diag_mass (R : Finset U) (label : U → Finset X)
    (hpair : ∀ q ∈ R, (label q).card = 2) :
    (∑ x : X, ∑ q ∈ R, ∑ z ∈ R, ind (q=z)*(lab label q x*lab label z x)) =
      2*(R.card:ℝ) := by
  classical
  have hdiag (q : U) (hq : q ∈ R) (x : X) :
      (∑ z ∈ R, ind (q=z)*(lab label q x*lab label z x)) = lab label q x := by
    rw [Finset.sum_eq_single q]
    · by_cases hx : x ∈ label q <;> simp [ind,lab,hx]
    · intro z _ hne
      simp [ind,Ne.symm hne]
    · intro hn
      exact (hn hq).elim
  calc
    _ = ∑ x : X, fiberMass R label x := by
      apply Finset.sum_congr rfl
      intro x _
      unfold fiberMass
      exact Finset.sum_congr rfl (fun q hq => hdiag q hq x)
    _ = _ := fiber_mass_total R label hpair

theorem all_pair_mass (R : Finset U) (label : U → Finset X) :
    (∑ x : X, ∑ q ∈ R, ∑ z ∈ R, lab label q x*lab label z x) =
      ∑ x : X, fiberMass R label x ^ 2 := by
  apply Finset.sum_congr rfl
  intro x _
  unfold fiberMass
  rw [pow_two,Finset.sum_mul]
  apply Finset.sum_congr rfl
  intro q _
  rw [Finset.mul_sum]

/-- Use a conservative nonnegative entrywise envelope from the
defect identity: common <= k*diag + thetaCap*col + mu.
The signed defect identity itself is not asserted here. -/
theorem gram_from_kernel_envelope (R : Finset U) (rel : U → U → Prop)
    (label : U → Finset X) (hinj : Function.Injective label)
    (hpair : ∀ q ∈ R, (label q).card = 2)
    (k theta mu : ℝ) (hmu : 0 ≤ mu)
    (hker : ∀ q ∈ R, ∀ z ∈ R, commonKernel R rel q z ≤
      k*ind (q=z)+theta*col rel q z+mu) :
    (gram R (rowCount R rel label):ℝ) ≤
      2*(R.card:ℝ)*k+theta*overlapMass R rel label+
        2*mu*(R.card:ℝ)*(Fintype.card X:ℝ) := by
  rw [gram_kernel_identity]
  calc
    _ ≤ ∑ x : X, ∑ q ∈ R, ∑ z ∈ R,
      (k*ind (q=z)+theta*col rel q z+mu)*(lab label q x*lab label z x) := by
      apply Finset.sum_le_sum
      intro x _
      apply Finset.sum_le_sum
      intro q hq
      apply Finset.sum_le_sum
      intro z hz
      exact mul_le_mul_of_nonneg_right (hker q hq z hz)
        (mul_nonneg (ind_nonneg _) (ind_nonneg _))
    _ = k*(∑ x : X, ∑ q ∈ R, ∑ z ∈ R,
        ind (q=z)*(lab label q x*lab label z x)) +
        theta*overlapMass R rel label +
        mu*(∑ x : X, ∑ q ∈ R, ∑ z ∈ R, lab label q x*lab label z x) := by
      unfold overlapMass
      simp only [add_mul, mul_assoc, Finset.sum_add_distrib, Finset.mul_sum]
    _ = k*(2*(R.card:ℝ)) + theta*overlapMass R rel label +
        mu*(∑ x : X, fiberMass R label x ^ 2) := by
      rw [diag_mass R label hpair,all_pair_mass]
    _ ≤ _ := by
      have hh := mul_le_mul_of_nonneg_left (fiber_square_cap R label hinj hpair) hmu
      linarith only [hh]

end Generic

section Scalar
/-- Root-free r^(11/2) certificate, with u²=r and r>=1.
The original source overlap mass is ordered (twice e_col). -/
theorem gram_scale_square (G V k theta O mu a v0 k0 theta0 j0 b a0 G0 r u : ℝ)
    (hG : 0 ≤ G) (hV : 0 ≤ V) (hk : 0 ≤ k) (ht : 0 ≤ theta)
    (hO : 0 ≤ O) (hm : 0 ≤ mu) (ha : 0 ≤ a)
    (hv0 : 0 ≤ v0) (hk0 : 0 ≤ k0) (ht0 : 0 ≤ theta0)
    (hj0 : 0 ≤ j0) (hb : 0 ≤ b) (ha0 : 0 ≤ a0)
    (hG0 : 0 ≤ G0) (hr : 1 ≤ r) (hu : 1 ≤ u) (hs : u^2 = r)
    (hgram : G ≤ 2*V*k+theta*O+2*mu*V*a)
    (hVcap : V ≤ v0*r^3) (hkcap : k ≤ k0*r^2)
    (htcap : theta ≤ theta0*r) (hOcap : O ≤ 2*j0*r^4)
    (hmcap : mu ≤ (b+1)*r) (hacap : a ≤ a0*r*u)
    (hconst : 2*v0*k0+2*theta0*j0+2*(b+1)*v0*a0 ≤ G0) :
    G^2 ≤ G0^2*r^11 := by
  have hr0 : 0 ≤ r := by linarith
  have hu0 : 0 ≤ u := by linarith
  have hbase : 0 ≤ 2*v0*k0+2*theta0*j0 := by positivity
  have hfirst : (2*v0*k0+2*theta0*j0)*r^5 ≤
      (2*v0*k0+2*theta0*j0)*r^5*u := by
    have hh := mul_le_mul_of_nonneg_left hu
      (show 0 ≤ (2*v0*k0+2*theta0*j0)*r^5 by positivity)
    simpa only [mul_one] using hh
  have h : G ≤ G0*r^5*u := by
    calc
      _ ≤ _ := hgram
      _ ≤ 2*(v0*r^3)*(k0*r^2)+(theta0*r)*(2*j0*r^4)+
          2*((b+1)*r)*(v0*r^3)*(a0*r*u) := by gcongr
      _ = (2*v0*k0+2*theta0*j0)*r^5+2*(b+1)*v0*a0*r^5*u := by ring
      _ ≤ (2*v0*k0+2*theta0*j0)*r^5*u+2*(b+1)*v0*a0*r^5*u :=
        add_le_add_right hfirst _
      _ = (2*v0*k0+2*theta0*j0+2*(b+1)*v0*a0)*r^5*u := by ring
      _ ≤ G0*r^5*u := by gcongr
  calc
    _ ≤ (G0*r^5*u)^2 := pow_le_pow_left₀ hG h 2
    _ = G0^2*r^10*u^2 := by ring
    _ = _ := by rw [hs]; ring

end Scalar

section Typed
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

theorem point_gram_kernel_cap (I : Finset (P × L)) (f : P → Finset X)
    (hi : Function.Injective f) (hp : ∀ p ∈ points I, (f p).card = 2)
    (k theta mu : ℝ) (hmu : 0 ≤ mu)
    (hker : ∀ q ∈ points I, ∀ z ∈ points I,
      commonKernel (points I) (pointCollinear I) q z ≤
        k*ind (q=z)+theta*col (pointCollinear I) q z+mu) :
    (pointGram I f:ℝ) ≤ 2*((points I).card:ℝ)*k+
      theta*overlapMass (points I) (pointCollinear I) f+
      2*mu*((points I).card:ℝ)*(Fintype.card X:ℝ) :=
  gram_from_kernel_envelope (points I) (pointCollinear I) f hi hp k theta mu hmu hker

theorem line_gram_kernel_cap (I : Finset (P × L)) (g : L → Finset Y)
    (hi : Function.Injective g) (hp : ∀ l ∈ lines I, (g l).card = 2)
    (k theta mu : ℝ) (hmu : 0 ≤ mu)
    (hker : ∀ q ∈ lines I, ∀ z ∈ lines I,
      commonKernel (lines I) (lineCollinear I) q z ≤
        k*ind (q=z)+theta*col (lineCollinear I) q z+mu) :
    (lineGram I g:ℝ) ≤ 2*((lines I).card:ℝ)*k+
      theta*overlapMass (lines I) (lineCollinear I) g+
      2*mu*((lines I).card:ℝ)*(Fintype.card Y:ℝ) :=
  gram_from_kernel_envelope (lines I) (lineCollinear I) g hi hp k theta mu hmu hker

end Typed

#print axioms row_count_cast
#print axioms finite_square_kernel
#print axioms gram_kernel_identity
#print axioms fiber_mass_card
#print axioms label_mass
#print axioms fiber_mass_total
#print axioms fiber_pair_card_cap
#print axioms fiber_square_cap
#print axioms diag_mass
#print axioms all_pair_mass
#print axioms gram_from_kernel_envelope
#print axioms gram_scale_square
#print axioms point_gram_kernel_cap
#print axioms line_gram_kernel_cap
end Mathlab.GIO003.G6F17C1
