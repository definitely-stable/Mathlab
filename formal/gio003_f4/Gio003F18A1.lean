import Gio003F17E

/-! G6-F18-A1: Frontier C2-Mixed literal original pencil moments,
heavy-pencil mass and unique nonincident source projections.
No completion of the original incidence is used. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F18A1
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F15C Mathlab.GIO003.G6F16C
open Mathlab.GIO003.G6F17C1 Mathlab.GIO003.G6F17C2 Mathlab.GIO003.G6F17C3A
open Mathlab.GIO003.G6F17C5 Mathlab.GIO003.G6F17D Mathlab.GIO003.G6F17E

section Generic
variable {U V X : Type*} [DecidableEq U] [DecidableEq V]
  [DecidableEq X] [Fintype X]

noncomputable def pencilCount (R : Finset U) (inc : U → V → Prop)
    (label : U → Finset X) (l : V) (x : X) : ℕ :=
  (R.filter (fun q => inc q l ∧ x ∈ label q)).card

noncomputable def pencilMoment (R : Finset U) (S : Finset V)
    (inc : U → V → Prop) (label : U → Finset X) : ℝ :=
  ∑ l ∈ S, ∑ x : X, (pencilCount R inc label l x:ℝ)^2

noncomputable def heavyPencilMass (R : Finset U) (S : Finset V)
    (inc : U → V → Prop) (label : U → Finset X) (H : ℕ) : ℝ :=
  ∑ l ∈ S, ∑ x : X, if H < pencilCount R inc label l x
    then (pencilCount R inc label l x:ℝ) else 0

theorem pencil_count_cast (R : Finset U) (inc : U → V → Prop)
    (label : U → Finset X) (l : V) (x : X) :
    (pencilCount R inc label l x:ℝ) =
      ∑ q ∈ R, ind (inc q l)*lab label q x := by
  classical
  unfold pencilCount
  rw [filter_card_indicator]
  apply Finset.sum_congr rfl
  intro q _
  by_cases h : inc q l <;> by_cases hx : x ∈ label q <;>
    simp [ind,lab,h,hx]

/-- Rectangular version of the already accepted finite square identity. -/
theorem rectangular_square_kernel (R : Finset U) (S : Finset V)
    (A : V → U → ℝ) (h : U → ℝ) :
    (∑ l ∈ S, (∑ q ∈ R,A l q*h q)^2) =
      ∑ q ∈ R, ∑ z ∈ R, (∑ l ∈ S,A l q*A l z)*(h q*h z) := by
  calc
    _ = ∑ l ∈ S, ∑ q ∈ R, ∑ z ∈ R,(A l q*h q)*(A l z*h z) := by
      apply Finset.sum_congr rfl
      intro l _
      rw [pow_two,Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro q _
      rw [Finset.mul_sum]
    _ = ∑ q ∈ R, ∑ l ∈ S, ∑ z ∈ R,(A l q*h q)*(A l z*h z) :=
      Finset.sum_comm
    _ = ∑ q ∈ R, ∑ z ∈ R, ∑ l ∈ S,(A l q*h q)*(A l z*h z) := by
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
      intro l _
      ring

/-- Literal incidence common-join kernel: the actual diagonal degree,
and exactly the collinearity indicator off diagonal. -/
theorem incidence_pair_kernel (S : Finset V) (inc : U → V → Prop)
    (h4 : NoFour inc) (hs : ∀ q l, inc q l → l ∈ S) (q z : U) :
    (∑ l ∈ S, ind (inc q l)*ind (inc z l)) =
      (if q=z then ((incident S inc q).card:ℝ) else 0)+col (related inc) q z := by
  classical
  by_cases he : q=z
  · subst z
    have h : (∑ l ∈ S, ind (inc q l)*ind (inc q l)) =
        ((incident S inc q).card:ℝ) := by
      unfold incident
      rw [filter_card_indicator]
      apply Finset.sum_congr rfl
      intro l _
      by_cases hl : inc q l <;> simp [ind,hl]
    rw [h]
    simp [col,related,ind]
  · by_cases hr : related inc q z
    · obtain ⟨_,l,hql,hzl⟩ := hr
      have hl := hs q l hql
      rw [Finset.sum_eq_single l]
      · simp [ind,col,related,he,hql,hzl]
        exact ⟨l,hql,hzl⟩
      · intro m _ hml
        by_cases hqm : inc q m <;> by_cases hzm : inc z m
        · exact (hml (unique_join inc h4 q z m l he hqm hzm hql hzl)).elim
        · simp [ind,hzm]
        · simp [ind,hqm]
        · simp [ind,hqm]
      · intro hnl
        exact (hnl hl).elim
    · have hzero : (∑ l ∈ S, ind (inc q l)*ind (inc z l)) = 0 := by
        apply Finset.sum_eq_zero
        intro l _
        by_cases hql : inc q l <;> by_cases hzl : inc z l
        · exact (hr ⟨he,l,hql,hzl⟩).elim
        · simp [ind,hzl]
        · simp [ind,hql]
        · simp [ind,hql]
      rw [hzero]
      simp [he,col,ind,hr]

theorem weighted_diagonal_mass (R : Finset U) (label : U → Finset X)
    (d : U → ℝ) (hp : ∀ q ∈ R,(label q).card=2) :
    (∑ x : X, ∑ q ∈ R, ∑ z ∈ R,
      (if q=z then d q else 0)*(lab label q x*lab label z x)) =
      2*(∑ q ∈ R,d q) := by
  classical
  have hd (q : U) (hq : q ∈ R) (x : X) :
      (∑ z ∈ R,(if q=z then d q else 0)*(lab label q x*lab label z x)) =
        d q*lab label q x := by
    rw [Finset.sum_eq_single q]
    · by_cases hx : x ∈ label q <;> simp [lab,ind,hx]
    · intro z _ hne
      simp [Ne.symm hne]
    · intro hn
      exact (hn hq).elim
  calc
    _ = ∑ x : X, ∑ q ∈ R,d q*lab label q x := by
      apply Finset.sum_congr rfl
      intro x _
      exact Finset.sum_congr rfl (fun q hq => hd q hq x)
    _ = ∑ q ∈ R, ∑ x : X,d q*lab label q x := Finset.sum_comm
    _ = ∑ q ∈ R,2*d q := by
      apply Finset.sum_congr rfl
      intro q hq
      rw [← Finset.mul_sum,label_mass,hp q hq]
      norm_num
      <;> ring
    _ = _ := by rw [Finset.mul_sum]

/-- Exact pencil second moment, before invoking any PSD or degree cap.
Injectivity is not needed for this weighted overlap identity. -/
theorem side_pencil_identity (R : Finset U) (S : Finset V)
    (inc : U → V → Prop) (label : U → Finset X)
    (h4 : NoFour inc) (hs : ∀ q l, inc q l → l ∈ S)
    (hp : ∀ q ∈ R,(label q).card=2) :
    pencilMoment R S inc label =
      2*(∑ q ∈ R,((incident S inc q).card:ℝ))+overlapMass R (related inc) label := by
  classical
  unfold pencilMoment
  simp only [pencil_count_cast]
  rw [Finset.sum_comm]
  calc
    _ = ∑ x : X, ∑ q ∈ R, ∑ z ∈ R,
        (∑ l ∈ S,ind (inc q l)*ind (inc z l))*(lab label q x*lab label z x) := by
      apply Finset.sum_congr rfl
      intro x _
      exact rectangular_square_kernel R S (fun l q => ind (inc q l)) (fun q => lab label q x)
    _ = ∑ x : X, ∑ q ∈ R, ∑ z ∈ R,
        ((if q=z then ((incident S inc q).card:ℝ) else 0)+col (related inc) q z)*
          (lab label q x*lab label z x) := by
      apply Finset.sum_congr rfl
      intro x _
      apply Finset.sum_congr rfl
      intro q _
      apply Finset.sum_congr rfl
      intro z _
      rw [incidence_pair_kernel S inc h4 hs q z]
    _ = _ := by
      simp only [add_mul,Finset.sum_add_distrib]
      rw [weighted_diagonal_mass R label (fun q => ((incident S inc q).card:ℝ)) hp]
      rfl

/-- Root-free tail bound retaining the exact integer threshold H+1. -/
theorem heavy_pencil_mass_cap (R : Finset U) (S : Finset V)
    (inc : U → V → Prop) (label : U → Finset X) (H : ℕ) :
    ((H:ℝ)+1)*heavyPencilMass R S inc label H ≤ pencilMoment R S inc label := by
  classical
  unfold heavyPencilMass pencilMoment
  simp only [Finset.mul_sum]
  apply Finset.sum_le_sum
  intro l _
  apply Finset.sum_le_sum
  intro x _
  by_cases hh : H < pencilCount R inc label l x
  · rw [if_pos hh,pow_two]
    have hc : ((H:ℝ)+1) ≤ (pencilCount R inc label l x:ℝ) := by
      exact_mod_cast (show H+1 ≤ pencilCount R inc label l x by omega)
    exact mul_le_mul_of_nonneg_right hc (by positivity)
  · rw [if_neg hh,mul_zero]
    positivity

end Generic

section Typed
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

noncomputable def pointPencilMoment (I : Finset (P × L)) (f : P → Finset X) : ℝ :=
  pencilMoment (points I) (lines I) (sourceInc I) f

noncomputable def linePencilMoment (I : Finset (P × L)) (g : L → Finset Y) : ℝ :=
  pencilMoment (lines I) (points I) (fun l p => sourceInc I p l) g

noncomputable def pointHeavyPencil (I : Finset (P × L)) (f : P → Finset X) (H : ℕ) : ℝ :=
  heavyPencilMass (points I) (lines I) (sourceInc I) f H

noncomputable def lineHeavyPencil (I : Finset (P × L)) (g : L → Finset Y) (H : ℕ) : ℝ :=
  heavyPencilMass (lines I) (points I) (fun l p => sourceInc I p l) g H

theorem point_pencil_second_moment (I : Finset (P × L)) (f : P → Finset X)
    (h4 : NoFour (sourceInc I)) (hp : ∀ p ∈ points I,(f p).card=2) :
    pointPencilMoment I f = 2*(I.card:ℝ)+overlapMass (points I) (pointCollinear I) f := by
  classical
  have hc : I.card = ∑ p ∈ points I,(I.filter (fun a => a.1=p)).card :=
    Finset.card_eq_sum_card_fiberwise
      (fun a ha => (mem_points I a.1).mpr ⟨a.2,ha⟩)
  unfold pointPencilMoment
  rw [side_pencil_identity _ _ _ _ h4 (fun p l h => (mem_lines I l).mpr ⟨p,h⟩) hp]
  simp_rw [← point_flag_fiber]
  rw [← Nat.cast_sum,← hc] <;> rfl

theorem line_pencil_second_moment (I : Finset (P × L)) (g : L → Finset Y)
    (h4 : NoFour (sourceInc I)) (hp : ∀ l ∈ lines I,(g l).card=2) :
    linePencilMoment I g = 2*(I.card:ℝ)+overlapMass (lines I) (lineCollinear I) g := by
  classical
  have hc : I.card = ∑ l ∈ lines I,(I.filter (fun a => a.2=l)).card :=
    Finset.card_eq_sum_card_fiberwise
      (fun a ha => (mem_lines I a.2).mpr ⟨a.1,ha⟩)
  unfold linePencilMoment
  rw [side_pencil_identity _ _ _ _ (no_four_dual _ h4)
    (fun l p h => (mem_points I p).mpr ⟨l,h⟩) hp]
  change 2*(∑ l ∈ lines I,((onLine (points I) (sourceInc I) l).card:ℝ))+
    overlapMass (lines I) (lineCollinear I) g = _
  simp_rw [← line_flag_fiber]
  rw [← Nat.cast_sum,← hc]

theorem pencil_conflict_identity (I : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (h4 : NoFour (sourceInc I)) (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ p ∈ points I,(f p).card=2) (hg : ∀ l ∈ lines I,(g l).card=2) :
    pointPencilMoment I f+linePencilMoment I g =
      4*(I.card:ℝ)+2*((ownerGraph I f g).edgeFinset.card:ℝ) := by
  rw [point_pencil_second_moment I f h4 hf,line_pencil_second_moment I g h4 hg]
  linarith only [original_conflict_exact I f g h4 hfi hgi hf hg]

theorem original_pencil_budget (I : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (WP : P → P → ℝ) (WL : L → L → ℝ) (s t : ℕ)
    (b C ell : ℝ) (M : ℕ) (r u : ℝ)
    (h : SourceInput I f g WP WL s t b C ell M r u) :
    pointPencilMoment I f+linePencilMoment I g ≤
      (4*sourceN0 b C+2*sourceJ b C ell M)*r^4 := by
  have cert := original_source_certificate I f g WP WL s t b C ell M r u h
  rw [pencil_conflict_identity I f g h.no4 h.point_injective h.line_injective h.point_pair h.line_pair]
  linarith only [cert.flags_upper,cert.conflict]

theorem original_heavy_pencil_budget (I : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (WP : P → P → ℝ) (WL : L → L → ℝ) (s t : ℕ)
    (b C ell : ℝ) (M H : ℕ) (r u : ℝ)
    (h : SourceInput I f g WP WL s t b C ell M r u) :
    ((H:ℝ)+1)*(pointHeavyPencil I f H+lineHeavyPencil I g H) ≤
      (4*sourceN0 b C+2*sourceJ b C ell M)*r^4 := by
  have hp := heavy_pencil_mass_cap (points I) (lines I) (sourceInc I) f H
  have hl := heavy_pencil_mass_cap (lines I) (points I) (fun l p => sourceInc I p l) g H
  change ((H:ℝ)+1)*pointHeavyPencil I f H ≤ pointPencilMoment I f at hp
  change ((H:ℝ)+1)*lineHeavyPencil I g H ≤ linePencilMoment I g at hl
  have hsum := add_le_add hp hl
  rw [← mul_add] at hsum
  exact hsum.trans (original_pencil_budget I f g WP WL s t b C ell M r u h)

end Typed

section Projection
variable {P L : Type*} [DecidableEq P] [DecidableEq L]

/-- Three distinct original flags in a point-to-line projection chain.
No assumption of existence for arbitrary endpoints. -/
def sourceProjection (I : Finset (P × L)) (q : P) (z : L) (p : P) (l : L) : Prop :=
  q ≠ p ∧ l ≠ z ∧ (q,l) ∈ I ∧ (p,l) ∈ I ∧ (p,z) ∈ I

theorem original_projection_nonincident (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (q : P) (z : L) (p : P) (l : L)
    (h : sourceProjection I q z p l) : (q,z) ∉ I := by
  intro hqz
  exact h4 q p l z h.1 h.2.1 h.2.2.1 h.2.2.2.1 hqz h.2.2.2.2

theorem original_projection_unique (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I))
    (q : P) (z : L) (p p' : P) (l l' : L)
    (h : sourceProjection I q z p l) (h' : sourceProjection I q z p' l') :
    p=p' ∧ l=l' := by
  obtain ⟨hqp,hlz,hql,hpl,hpz⟩ := h
  obtain ⟨hqp',hl'z,hql',hp'l',hp'z⟩ := h'
  by_cases hpp : p=p'
  · subst p'
    exact ⟨rfl,unique_join (sourceInc I) h4 q p l l' hqp hql hpl hql' hp'l'⟩
  · by_cases hll : l=l'
    · subst l'
      exact (h4 p p' l z hpp hlz hpl hp'l' hpz hp'z).elim
    · exact (h6 q p p' l z l' hqp hpp hqp' hlz hl'z.symm hll
        hql hpl hpz hp'z hp'l' hql').elim

end Projection

#print axioms pencil_count_cast
#print axioms rectangular_square_kernel
#print axioms incidence_pair_kernel
#print axioms weighted_diagonal_mass
#print axioms side_pencil_identity
#print axioms heavy_pencil_mass_cap
#print axioms point_pencil_second_moment
#print axioms line_pencil_second_moment
#print axioms pencil_conflict_identity
#print axioms original_pencil_budget
#print axioms original_heavy_pencil_budget
#print axioms original_projection_nonincident
#print axioms original_projection_unique
end Mathlab.GIO003.G6F18A1
