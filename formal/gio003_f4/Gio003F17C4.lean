import Gio003F17C3B

/-! G6-F17-C4: exact original collinearity regularity and the
two typed PSD-to-overlap/Gram budgets, with explicit size envelopes. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17C4
open scoped BigOperators Classical
open Mathlab.GIO003.G6F15C Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F17C1
open Mathlab.GIO003.G6F17C2 Mathlab.GIO003.G6F17C3A Mathlab.GIO003.G6F17C3B

section Geometry
variable {U V : Type*} [DecidableEq U] [DecidableEq V]

noncomputable def neighbors (R : Finset U) (inc : U → V → Prop) (q : U) : Finset U :=
  R.filter (fun z => related inc q z)

theorem related_symmetric (inc : U → V → Prop) (q z : U) :
    related inc q z ↔ related inc z q := by
  constructor
  · rintro ⟨hne,l,hq,hz⟩
    exact ⟨hne.symm,l,hz,hq⟩
  · rintro ⟨hne,l,hz,hq⟩
    exact ⟨hne.symm,l,hq,hz⟩

theorem col_symmetric (inc : U → V → Prop) (q z : U) :
    col (related inc) q z = col (related inc) z q := by
  exact congrArg ind (propext (related_symmetric inc q z))

/-- Every distinct neighbor has exactly one original join through q.
The disjoint union is literal, without a completion or projection axiom. -/
theorem neighbor_card_exact (R : Finset U) (S : Finset V) (inc : U → V → Prop)
    (h4 : NoFour inc) (hs : ∀ p l, inc p l → l ∈ S)
    (s t : ℕ)
    (hd : ∀ p ∈ R, (incident S inc p).card = t+1)
    (he : ∀ l ∈ S, (onLine R inc l).card = s+1)
    (q : U) (hq : q ∈ R) :
    (neighbors R inc q).card = (t+1)*s := by
  classical
  let L := incident S inc q
  let T (l : V) := (onLine R inc l).erase q
  have heq : neighbors R inc q = L.biUnion T := by
    ext z
    constructor
    · intro hz
      obtain ⟨hzR,hne,l,hql,hzl⟩ := Finset.mem_filter.mp hz
      exact Finset.mem_biUnion.mpr ⟨l,Finset.mem_filter.mpr ⟨hs q l hql,hql⟩,
        Finset.mem_erase.mpr ⟨hne.symm,Finset.mem_filter.mpr ⟨hzR,hzl⟩⟩⟩
    · intro hz
      obtain ⟨l,hl,ht⟩ := Finset.mem_biUnion.mp hz
      obtain ⟨_,hql⟩ := Finset.mem_filter.mp hl
      obtain ⟨hne,hzL⟩ := Finset.mem_erase.mp ht
      obtain ⟨hzR,hzl⟩ := Finset.mem_filter.mp hzL
      exact Finset.mem_filter.mpr ⟨hzR,hne.symm,l,hql,hzl⟩
  have hdis : (L : Set V).PairwiseDisjoint T := by
    intro l hl m hm hne
    apply Finset.disjoint_left.mpr
    intro z hzl hzm
    obtain ⟨_,hql⟩ := Finset.mem_filter.mp hl
    obtain ⟨_,hqm⟩ := Finset.mem_filter.mp hm
    obtain ⟨hzq,hzL⟩ := Finset.mem_erase.mp hzl
    obtain ⟨_,hil⟩ := Finset.mem_filter.mp hzL
    obtain ⟨_,hzM⟩ := Finset.mem_erase.mp hzm
    obtain ⟨_,him⟩ := Finset.mem_filter.mp hzM
    exact hne (unique_join inc h4 q z l m hzq.symm hql hil hqm him)
  have hc (l : V) (hl : l ∈ L) : (T l).card = s := by
    obtain ⟨hlS,hql⟩ := Finset.mem_filter.mp hl
    have hm : q ∈ onLine R inc l := Finset.mem_filter.mpr ⟨hq,hql⟩
    dsimp only [T]
    rw [Finset.card_erase_of_mem hm,he l hlS]
    omega
  calc
    _ = (L.biUnion T).card := congrArg Finset.card heq
    _ = ∑ l ∈ L, (T l).card := Finset.card_biUnion hdis
    _ = ∑ _l ∈ L, s := Finset.sum_congr rfl hc
    _ = L.card*s := by simp
    _ = _ := by rw [show L.card=t+1 from hd q hq]

theorem col_row_sum_exact (R : Finset U) (S : Finset V) (inc : U → V → Prop)
    (h4 : NoFour inc) (hs : ∀ p l, inc p l → l ∈ S)
    (s t : ℕ)
    (hd : ∀ p ∈ R, (incident S inc p).card = t+1)
    (he : ∀ l ∈ S, (onLine R inc l).card = s+1)
    (q : U) (hq : q ∈ R) :
    (∑ z ∈ R, col (related inc) q z) = ((t:ℝ)+1)*(s:ℝ) := by
  have hsum : (∑ z ∈ R, col (related inc) q z) = ((neighbors R inc q).card:ℝ) := by
    classical
    unfold neighbors
    rw [Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
    apply Finset.sum_congr rfl
    intro z _
    by_cases h : related inc q z <;> simp [col,ind,h]
  rw [hsum,neighbor_card_exact R S inc h4 hs s t hd he q hq]
  push_cast <;> ring

end Geometry

section Budgets
variable {U V X : Type*} [DecidableEq U] [DecidableEq V]
  [DecidableEq X] [Fintype X]

theorem overlap_nonneg (R : Finset U) (rel : U → U → Prop)
    (label : U → Finset X) : 0 ≤ overlapMass R rel label := by
  unfold overlapMass
  apply Finset.sum_nonneg
  intro x _
  apply Finset.sum_nonneg
  intro q _
  apply Finset.sum_nonneg
  intro z _
  exact mul_nonneg (ind_nonneg _) (mul_nonneg (ind_nonneg _) (ind_nonneg _))

/-- The actual ordered overlap and actual Gram of one original side.
No assumed regular adjacency, overlap estimate, or Gram estimate.
Size and minimal alphabet envelopes are explicit inputs at this layer. -/
theorem source_side_budgets (R : Finset U) (S : Finset V) (inc : U → V → Prop)
    (label : U → Finset X) (W : U → U → ℝ)
    (hR : R.Nonempty) (h4 : NoFour inc) (h6 : NoSix inc)
    (hs : ∀ p l, inc p l → l ∈ S)
    (s t : ℕ) (hs1 : 1 ≤ s)
    (hd : ∀ p ∈ R, (incident S inc p).card = t+1)
    (he : ∀ l ∈ S, (onLine R inc l).card = s+1)
    (hi : Function.Injective label) (hp : ∀ q ∈ R, (label q).card = 2)
    (b v0 a0 ell M j0 G0 r u : ℝ)
    (hb : 0 ≤ b) (hv0 : 0 ≤ v0) (ha0 : 0 ≤ a0) (hell : 0 ≤ ell)
    (hj0 : 0 ≤ j0) (hG0 : 0 ≤ G0)
    (hr : 1 ≤ r) (hu : 1 ≤ u) (hsqrt : u^2=r)
    (hsb : (s:ℝ) ≤ b*r) (htb : (t:ℝ) ≤ b*r)
    (hV : (R.card:ℝ) ≤ v0*r^3)
    (ha : (Fintype.card X:ℝ) ≤ a0*r*u)
    (hW : sourcePSD R W)
    (hdom : sourcePSD R (fun q z =>
      W q z-centeredCutoff R (col (related inc)) (ell*r) q z))
    (hbudget : localBudget R W (2*(Fintype.card X-2)) ≤ M*r^4)
    (hj : 2*(b*(b+1))*a0+2*ell*v0+M ≤ 2*j0)
    (hG : 2*v0*(b*(b+1))+2*(b+2)*j0+2*(b+1)*v0*a0 ≤ G0) :
    overlapMass R (related inc) label ≤ 2*j0*r^4 ∧
    (gram R (rowCount R (related inc) label):ℝ)^2 ≤ G0^2*r^11 := by
  let k : ℝ := ((t:ℝ)+1)*(s:ℝ)
  let theta : ℝ := max 0 ((s:ℝ)-(t:ℝ)-2)
  let mu : ℝ := (t:ℝ)+1
  have hr0 : 0 ≤ r := by linarith
  have hk : 0 ≤ k := by dsimp [k]; positivity
  have ht : 0 ≤ theta := le_max_left _ _
  have hm : 0 ≤ mu := by dsimp [mu]; positivity
  have hmu : mu ≤ (b+1)*r := by
    dsimp [mu]
    calc
      _ ≤ b*r+r := by linarith
      _ = _ := by ring
  have hkcap : k ≤ (b*(b+1))*r^2 := by
    calc
      k ≤ ((b+1)*r)*(b*r) := mul_le_mul hmu hsb (by positivity) (by positivity)
      _ = _ := by ring
  have htheta : theta ≤ (b+2)*r := by
    have htn : 0 ≤ (t:ℝ) := by positivity
    have hbr : 0 ≤ b*r := mul_nonneg hb hr0
    dsimp [theta]
    apply max_le (by positivity)
    linarith
  have hO := regular_overlap_cap R (related inc) label W hR hi hp
    k (ell*r) (M*r^4) hk (mul_nonneg hell hr0)
    (fun q _ z _ => col_symmetric inc q z)
    (col_row_sum_exact R S inc h4 hs s t hd he)
    hW hdom hbudget
  have ha1 : ((Fintype.card X-1:ℕ):ℝ) ≤ a0*r*u := by
    apply le_trans _ ha
    exact_mod_cast Nat.sub_le (Fintype.card X) 1
  have hOcap := overlap_scale (overlapMass R (related inc) label)
    k ((Fintype.card X-1:ℕ):ℝ) (ell*r) (R.card:ℝ) (M*r^4)
    (b*(b+1)) a0 ell v0 M j0 r u
    hk (by positivity) (by positivity) (by positivity)
    (by positivity) ha0 hell hv0 hr hu hsqrt hO hkcap ha1 le_rfl hV le_rfl hj
  have hgram := gram_from_kernel_envelope R (related inc) label hi hp k theta mu hm
    (common_kernel_envelope R S inc h4 h6 hs s t hs1
      (fun p h => (hd p h).le) (fun l h => (he l h).le))
  refine ⟨hOcap,?_⟩
  exact gram_scale_square _ _ k theta _ mu _ v0 (b*(b+1)) (b+2) j0 b a0 G0 r u
    (by positivity) (by positivity) hk ht (overlap_nonneg R (related inc) label)
    hm (by positivity) hv0 (by positivity) (by positivity) hj0 hb ha0 hG0 hr hu hsqrt
    hgram hV hkcap htheta hOcap hmu ha hG

end Budgets

section Typed
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- Exact row sums for the existing point and line collinearity. -/
theorem point_row_sum_exact (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (s t : ℕ)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card = t+1)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card = s+1)
    (p : P) (hp : p ∈ points I) :
    (∑ q ∈ points I, col (pointCollinear I) p q) = ((t:ℝ)+1)*(s:ℝ) :=
  col_row_sum_exact (points I) (lines I) (sourceInc I) h4
    (fun p l h => (mem_lines I l).mpr ⟨p,h⟩) s t hd he p hp

theorem line_row_sum_exact (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (s t : ℕ)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card = t+1)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card = s+1)
    (l : L) (hl : l ∈ lines I) :
    (∑ m ∈ lines I, col (lineCollinear I) l m) = ((s:ℝ)+1)*(t:ℝ) :=
  col_row_sum_exact (lines I) (points I) (fun l p => sourceInc I p l)
    (no_four_dual _ h4) (fun l p h => (mem_points I p).mpr ⟨l,h⟩) t s he hd l hl

/-- Both original typed budgets simultaneously with the F3 constants.
The source sizes and alphabet size bounds are explicit, not Gram or
overlap premises; no independence or restriction on f/g correlation. -/
theorem original_typed_budgets (I : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (WP : P → P → ℝ) (WL : L → L → ℝ)
    (hI : I.Nonempty) (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I))
    (s t : ℕ) (hs1 : 1 ≤ s) (ht1 : 1 ≤ t)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card = t+1)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card = s+1)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ p ∈ points I, (f p).card = 2) (hg : ∀ l ∈ lines I, (g l).card = 2)
    (b v0 a0 ell M j0 G0 r u : ℝ)
    (hb : 0 ≤ b) (hv0 : 0 ≤ v0) (ha0 : 0 ≤ a0) (hell : 0 ≤ ell)
    (hj0 : 0 ≤ j0) (hG0 : 0 ≤ G0)
    (hr : 1 ≤ r) (hu : 1 ≤ u) (hsqrt : u^2=r)
    (hsb : (s:ℝ) ≤ b*r) (htb : (t:ℝ) ≤ b*r)
    (hVP : ((points I).card:ℝ) ≤ v0*r^3)
    (hVL : ((lines I).card:ℝ) ≤ v0*r^3)
    (haP : (Fintype.card X:ℝ) ≤ a0*r*u)
    (haL : (Fintype.card Y:ℝ) ≤ a0*r*u)
    (hWP : sourcePSD (points I) WP) (hWL : sourcePSD (lines I) WL)
    (hDP : sourcePSD (points I) (fun p q =>
      WP p q-centeredCutoff (points I) (col (pointCollinear I)) (ell*r) p q))
    (hDL : sourcePSD (lines I) (fun l m =>
      WL l m-centeredCutoff (lines I) (col (lineCollinear I)) (ell*r) l m))
    (hBP : localBudget (points I) WP (2*(Fintype.card X-2)) ≤ M*r^4)
    (hBL : localBudget (lines I) WL (2*(Fintype.card Y-2)) ≤ M*r^4)
    (hj : 2*(b*(b+1))*a0+2*ell*v0+M ≤ 2*j0)
    (hG : 2*v0*(b*(b+1))+2*(b+2)*j0+2*(b+1)*v0*a0 ≤ G0) :
    overlapMass (points I) (pointCollinear I) f ≤ 2*j0*r^4 ∧
    overlapMass (lines I) (lineCollinear I) g ≤ 2*j0*r^4 ∧
    (pointGram I f:ℝ)^2 ≤ G0^2*r^11 ∧
    (lineGram I g:ℝ)^2 ≤ G0^2*r^11 := by
  obtain ⟨⟨p,l⟩,hm⟩ := hI
  have hP : (points I).Nonempty := ⟨p,(mem_points I p).mpr ⟨l,hm⟩⟩
  have hL : (lines I).Nonempty := ⟨l,(mem_lines I l).mpr ⟨p,hm⟩⟩
  have bp := source_side_budgets (points I) (lines I) (sourceInc I) f WP
    hP h4 h6 (fun p l h => (mem_lines I l).mpr ⟨p,h⟩) s t hs1 hd he hfi hf
    b v0 a0 ell M j0 G0 r u hb hv0 ha0 hell hj0 hG0 hr hu hsqrt hsb htb hVP haP
    hWP hDP hBP hj hG
  have bl := source_side_budgets (lines I) (points I) (fun l p => sourceInc I p l) g WL
    hL (no_four_dual _ h4) (no_six_dual _ h6)
    (fun l p h => (mem_points I p).mpr ⟨l,h⟩) t s ht1 he hd hgi hg
    b v0 a0 ell M j0 G0 r u hb hv0 ha0 hell hj0 hG0 hr hu hsqrt htb hsb hVL haL
    hWL hDL hBL hj hG
  exact ⟨bp.1,bl.1,bp.2,bl.2⟩

end Typed

#print axioms related_symmetric
#print axioms col_symmetric
#print axioms neighbor_card_exact
#print axioms col_row_sum_exact
#print axioms overlap_nonneg
#print axioms source_side_budgets
#print axioms point_row_sum_exact
#print axioms line_row_sum_exact
#print axioms original_typed_budgets
end Mathlab.GIO003.G6F17C4
