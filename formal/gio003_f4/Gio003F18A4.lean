import Gio003F18A3

/-! G6-F18-A4: literal Frontier C2-Mixed heavy outer-pencil
endpoint charging. All occupancies and anchors are frozen on I. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F18A4
open scoped BigOperators Classical
open Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F17C2
open Mathlab.GIO003.G6F17C5 Mathlab.GIO003.G6F17E
open Mathlab.GIO003.G6F18A1 Mathlab.GIO003.G6F18A2 Mathlab.GIO003.G6F18A3

section Generic
variable {U V X T : Type*} [DecidableEq U] [DecidableEq V]
  [DecidableEq X] [Fintype X] [DecidableEq T]

noncomputable def heavyKeys (R : Finset U) (S : Finset V)
    (inc : U → V → Prop) (label : U → Finset X) (H : ℕ) : Finset (V × X) :=
  (S ×ˢ (Finset.univ : Finset X)).filter (fun k => H < pencilCount R inc label k.1 k.2)

/-- Forget the symbol after charging each actual heavy incidence.
Union/image may identify occurrences; no multiplicity is hidden. -/
noncomputable def heavyFlags (R : Finset U) (S : Finset V)
    (inc : U → V → Prop) (label : U → Finset X) (H : ℕ)
    (pack : U → V → T) : Finset T :=
  (heavyKeys R S inc label H).biUnion (fun k =>
    (R.filter (fun q => inc q k.1 ∧ k.2 ∈ label q)).image (fun q => pack q k.1))

theorem mem_heavy_flags (R : Finset U) (S : Finset V)
    (inc : U → V → Prop) (label : U → Finset X) (H : ℕ)
    (pack : U → V → T) (a : T) :
    a ∈ heavyFlags R S inc label H pack ↔
      ∃ q ∈ R, ∃ l ∈ S, ∃ x : X,
        inc q l ∧ x ∈ label q ∧ H < pencilCount R inc label l x ∧ pack q l=a := by
  classical
  constructor
  · intro ha
    obtain ⟨k,hk,hm⟩ := Finset.mem_biUnion.mp ha
    obtain ⟨hkS,hH⟩ := Finset.mem_filter.mp hk
    obtain ⟨q,hq,he⟩ := Finset.mem_image.mp hm
    obtain ⟨hqR,hinc,hx⟩ := Finset.mem_filter.mp hq
    exact ⟨q,hqR,k.1,(Finset.mem_product.mp hkS).1,k.2,hinc,hx,hH,he⟩
  · rintro ⟨q,hq,l,hl,x,hinc,hx,hH,he⟩
    exact Finset.mem_biUnion.mpr ⟨(l,x),
      Finset.mem_filter.mpr ⟨Finset.mem_product.mpr ⟨hl,Finset.mem_univ _⟩,hH⟩,
      Finset.mem_image.mpr ⟨q,Finset.mem_filter.mpr ⟨hq,hinc,hx⟩,he⟩⟩

theorem heavy_flags_mass_cap (R : Finset U) (S : Finset V)
    (inc : U → V → Prop) (label : U → Finset X) (H : ℕ)
    (pack : U → V → T) :
    ((heavyFlags R S inc label H pack).card:ℝ) ≤ heavyPencilMass R S inc label H := by
  classical
  have hn : (heavyFlags R S inc label H pack).card ≤
      ∑ k ∈ heavyKeys R S inc label H,pencilCount R inc label k.1 k.2 := by
    unfold heavyFlags
    calc
      _ ≤ ∑ k ∈ heavyKeys R S inc label H,
        ((R.filter (fun q => inc q k.1 ∧ k.2 ∈ label q)).image (fun q => pack q k.1)).card :=
        Finset.card_biUnion_le
      _ ≤ _ := by
        apply Finset.sum_le_sum
        intro k _
        exact Finset.card_image_le
  calc
    _ ≤ ∑ k ∈ heavyKeys R S inc label H,(pencilCount R inc label k.1 k.2:ℝ) := by
      exact_mod_cast hn
    _ = _ := by
      unfold heavyKeys heavyPencilMass
      rw [Finset.sum_filter,Finset.sum_product]

end Generic

section Typed
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

noncomputable def pointHeavyFlags (I : Finset (P × L)) (f : P → Finset X) (H : ℕ) :
    Finset (P × L) :=
  heavyFlags (points I) (lines I) (sourceInc I) f H (fun p l => (p,l))

noncomputable def lineHeavyFlags (I : Finset (P × L)) (g : L → Finset Y) (H : ℕ) :
    Finset (P × L) :=
  heavyFlags (lines I) (points I) (fun l p => sourceInc I p l) g H (fun l p => (p,l))

def pointHeavy (I : Finset (P × L)) (f : P → Finset X) (H : ℕ) (q : P) (l : L) : Prop :=
  ∃ x ∈ f q,H < pencilCount (points I) (sourceInc I) f l x

def lineHeavy (I : Finset (P × L)) (g : L → Finset Y) (H : ℕ) (p : P) (z : L) : Prop :=
  ∃ y ∈ g z,H < pencilCount (lines I) (fun l p => sourceInc I p l) g p y

theorem mem_point_heavy_flags (I : Finset (P × L)) (f : P → Finset X) (H : ℕ)
    (a : P × L) :
    a ∈ pointHeavyFlags I f H ↔ a ∈ I ∧ pointHeavy I f H a.1 a.2 := by
  classical
  unfold pointHeavyFlags
  rw [mem_heavy_flags]
  constructor
  · rintro ⟨q,_,l,_,x,hi,hx,hH,he⟩
    subst a
    exact ⟨hi,x,hx,hH⟩
  · rintro ⟨ha,x,hx,hH⟩
    exact ⟨a.1,(mem_points I a.1).mpr ⟨a.2,ha⟩,
      a.2,(mem_lines I a.2).mpr ⟨a.1,ha⟩,x,ha,hx,hH,rfl⟩

theorem mem_line_heavy_flags (I : Finset (P × L)) (g : L → Finset Y) (H : ℕ)
    (a : P × L) :
    a ∈ lineHeavyFlags I g H ↔ a ∈ I ∧ lineHeavy I g H a.1 a.2 := by
  classical
  unfold lineHeavyFlags
  rw [mem_heavy_flags]
  constructor
  · rintro ⟨z,_,p,_,y,hi,hy,hH,he⟩
    subst a
    exact ⟨hi,y,hy,hH⟩
  · rintro ⟨ha,y,hy,hH⟩
    exact ⟨a.2,(mem_lines I a.2).mpr ⟨a.1,ha⟩,
      a.1,(mem_points I a.1).mpr ⟨a.2,ha⟩,y,ha,hy,hH,rfl⟩

/-- Only the outer roles, not the middle role, contribute the heavy
pencil predicate of Frontier C2-Mixed. -/
noncomputable def heavyEndpoints (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (H : ℕ) : Finset (P × L) :=
  ((pointHeavyFlags I f H).biUnion (leftAnchor I)) ∪
    ((lineHeavyFlags I g H).biUnion (rightAnchor I))

theorem mem_heavy_endpoints (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (H : ℕ) (e : P × L) :
    e ∈ heavyEndpoints I f g H ↔ ∃ p l, sourceProjection I e.1 e.2 p l ∧
      (pointHeavy I f H e.1 l ∨ lineHeavy I g H p e.2) := by
  classical
  constructor
  · intro he
    rcases Finset.mem_union.mp he with he | he
    · obtain ⟨a,ha,hm⟩ := Finset.mem_biUnion.mp he
      obtain ⟨haI,hh⟩ := (mem_point_heavy_flags I f H a).mp ha
      obtain ⟨hq,p,hp⟩ := (mem_left_anchor I a e haI).mp hm
      exact ⟨p,a.2,hp,Or.inl (by rw [hq]; exact hh)⟩
    · obtain ⟨a,ha,hm⟩ := Finset.mem_biUnion.mp he
      obtain ⟨haI,hh⟩ := (mem_line_heavy_flags I g H a).mp ha
      obtain ⟨hz,l,hl⟩ := (mem_right_anchor I a e haI).mp hm
      exact ⟨a.1,l,hl,Or.inr (by rw [hz]; exact hh)⟩
  · rintro ⟨p,l,hp,hh | hh⟩
    · exact Finset.mem_union.mpr (Or.inl (Finset.mem_biUnion.mpr
        ⟨(e.1,l),(mem_point_heavy_flags I f H (e.1,l)).mpr ⟨hp.2.2.1,hh⟩,
          (mem_left_anchor I (e.1,l) e hp.2.2.1).mpr ⟨rfl,p,hp⟩⟩))
    · exact Finset.mem_union.mpr (Or.inr (Finset.mem_biUnion.mpr
        ⟨(p,e.2),(mem_line_heavy_flags I g H (p,e.2)).mpr ⟨hp.2.2.2.2,hh⟩,
          (mem_right_anchor I (p,e.2) e hp.2.2.2.2).mpr ⟨rfl,l,hp⟩⟩))

theorem heavy_endpoints_subset_projected (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (H : ℕ) : heavyEndpoints I f g H ⊆ projectedEndpoints I := by
  intro e he
  obtain ⟨p,l,hp,_⟩ := (mem_heavy_endpoints I f g H e).mp he
  exact (mem_projected_endpoints I e).mpr ⟨p,l,hp⟩

/-- For an existing unique projection, avoidance of the literal heavy
set is exactly the two outer-pencil guards, with full-I counts. -/
theorem projection_avoids_heavy_iff (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (H : ℕ) (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I))
    (q : P) (z : L) (p : P) (l : L) (hp : sourceProjection I q z p l) :
    (q,z) ∉ heavyEndpoints I f g H ↔
      (∀ x ∈ f q,pencilCount (points I) (sourceInc I) f l x ≤ H) ∧
      (∀ y ∈ g z,pencilCount (lines I) (fun l p => sourceInc I p l) g p y ≤ H) := by
  classical
  constructor
  · intro hn
    constructor
    · intro x hx
      by_contra! hbad
      exact hn ((mem_heavy_endpoints I f g H (q,z)).mpr ⟨p,l,hp,Or.inl ⟨x,hx,hbad⟩⟩)
    · intro y hy
      by_contra! hbad
      exact hn ((mem_heavy_endpoints I f g H (q,z)).mpr ⟨p,l,hp,Or.inr ⟨y,hy,hbad⟩⟩)
  · rintro ⟨hP,hL⟩ he
    obtain ⟨p',l',hp',hh⟩ := (mem_heavy_endpoints I f g H (q,z)).mp he
    obtain ⟨heP,heL⟩ := original_projection_unique I h4 h6 q z p p' l l' hp hp'
    subst p'
    subst l'
    rcases hh with ⟨x,hx,hH⟩ | ⟨y,hy,hH⟩
    · exact (not_lt_of_ge (hP x hx)) hH
    · exact (not_lt_of_ge (hL y hy)) hH

theorem heavy_endpoint_card_cap (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (H s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1) :
    (heavyEndpoints I f g H).card ≤
      (s*t)*((pointHeavyFlags I f H).card+(lineHeavyFlags I g H).card) := by
  classical
  let B := pointHeavyFlags I f H
  let D := lineHeavyFlags I g H
  have hP : (B.biUnion (leftAnchor I)).card ≤ B.card*(s*t) := by
    calc
      _ ≤ ∑ a ∈ B,(leftAnchor I a).card := Finset.card_biUnion_le
      _ ≤ ∑ _a ∈ B,s*t := by
        apply Finset.sum_le_sum
        intro a ha
        exact left_anchor_cap I s t hd he a ((mem_point_heavy_flags I f H a).mp ha).1
      _ = _ := by simp
  have hL : (D.biUnion (rightAnchor I)).card ≤ D.card*(s*t) := by
    calc
      _ ≤ ∑ a ∈ D,(rightAnchor I a).card := Finset.card_biUnion_le
      _ ≤ ∑ _a ∈ D,s*t := by
        apply Finset.sum_le_sum
        intro a ha
        exact right_anchor_cap I s t hd he a ((mem_line_heavy_flags I g H a).mp ha).1
      _ = _ := by simp
  change ((B.biUnion (leftAnchor I)) ∪ (D.biUnion (rightAnchor I))).card ≤
    (s*t)*(B.card+D.card)
  calc
    _ ≤ (B.biUnion (leftAnchor I)).card+(D.biUnion (rightAnchor I)).card :=
      Finset.card_union_le _ _
    _ ≤ B.card*(s*t)+D.card*(s*t) := add_le_add hP hL
    _ = _ := by ring

theorem heavy_endpoint_mass_cap (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (H s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1) :
    ((heavyEndpoints I f g H).card:ℝ) ≤
      ((s:ℝ)*(t:ℝ))*(pointHeavyPencil I f H+lineHeavyPencil I g H) := by
  have hp := heavy_flags_mass_cap (points I) (lines I) (sourceInc I) f H
    (fun p l => (p,l))
  have hl := heavy_flags_mass_cap (lines I) (points I) (fun l p => sourceInc I p l) g H
    (fun l p => (p,l))
  change ((pointHeavyFlags I f H).card:ℝ) ≤ pointHeavyPencil I f H at hp
  change ((lineHeavyFlags I g H).card:ℝ) ≤ lineHeavyPencil I g H at hl
  calc
    _ ≤ ((s:ℝ)*(t:ℝ))*(((pointHeavyFlags I f H).card:ℝ)+((lineHeavyFlags I g H).card:ℝ)) := by
      exact_mod_cast heavy_endpoint_card_cap I f g H s t hd he
    _ ≤ _ := mul_le_mul_of_nonneg_left (add_le_add hp hl) (by positivity)

theorem original_heavy_endpoint_budget (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (WP : P → P → ℝ) (WL : L → L → ℝ) (s t : ℕ)
    (b C ell : ℝ) (M H : ℕ) (r u : ℝ)
    (h : SourceInput I f g WP WL s t b C ell M r u) :
    ((H:ℝ)+1)*((heavyEndpoints I f g H).card:ℝ) ≤
      b^2*(4*sourceN0 b C+2*sourceJ b C ell M)*r^6 := by
  have hmass := heavy_endpoint_mass_cap I f g H s t h.point_regular h.line_regular
  have htail := original_heavy_pencil_budget I f g WP WL s t b C ell M H r u h
  obtain ⟨_,hn,_,_,hJ,_⟩ := source_constants_nonneg b C ell M h.balance h.excess h.cutoff
  have hb : 0 ≤ b := by linarith [h.balance]
  have hr : 0 ≤ r := by linarith [h.scale]
  have hst : (s:ℝ)*(t:ℝ) ≤ b^2*r^2 := by
    calc
      _ ≤ (b*r)*(b*r) := mul_le_mul h.s_upper h.t_upper (by positivity) (mul_nonneg hb hr)
      _ = _ := by ring
  calc
    _ ≤ ((H:ℝ)+1)*(((s:ℝ)*(t:ℝ))*(pointHeavyPencil I f H+lineHeavyPencil I g H)) :=
      mul_le_mul_of_nonneg_left hmass (by positivity)
    _ = ((s:ℝ)*(t:ℝ))*(((H:ℝ)+1)*(pointHeavyPencil I f H+lineHeavyPencil I g H)) := by ring
    _ ≤ ((s:ℝ)*(t:ℝ))*((4*sourceN0 b C+2*sourceJ b C ell M)*r^4) :=
      mul_le_mul_of_nonneg_left htail (by positivity)
    _ ≤ (b^2*r^2)*((4*sourceN0 b C+2*sourceJ b C ell M)*r^4) :=
      mul_le_mul_of_nonneg_right hst (by positivity)
    _ = _ := by ring

end Typed

#print axioms mem_heavy_flags
#print axioms heavy_flags_mass_cap
#print axioms mem_point_heavy_flags
#print axioms mem_line_heavy_flags
#print axioms mem_heavy_endpoints
#print axioms heavy_endpoints_subset_projected
#print axioms projection_avoids_heavy_iff
#print axioms heavy_endpoint_card_cap
#print axioms heavy_endpoint_mass_cap
#print axioms original_heavy_endpoint_budget
end Mathlab.GIO003.G6F18A4
