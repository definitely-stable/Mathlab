import Gio003F16E1

/-! G6-F16-E2: reversal on actual directed walks, four overlapping
inner blocker classes, and an exact eighth-power LOW gate. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F16E2
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13B
open Mathlab.GIO003.G6F13C1B Mathlab.GIO003.G6F13C2
open Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F16E1

section Generic
variable {V : Type*} [Fintype V] [DecidableEq V]

def reverseWalk (a : NamedWalk V) : NamedWalk V :=
  ⟨(a.1.2.2,a.2,a.1.1),a.1.2.1⟩

theorem reverse_walk_involutive : Function.Involutive (reverseWalk : NamedWalk V → NamedWalk V) := by
  rintro ⟨⟨u,v,z⟩,w⟩
  rfl

theorem reverse_walk_card (G : SimpleGraph V) (ok ok' : Triple V → V → Prop)
    (h : ∀ u v w z, ok (u,v,z) w ↔ ok' (z,w,u) v) :
    (literalWalks G ok).card = (literalWalks G ok').card := by
  classical
  apply Finset.card_bij (fun a _ => reverseWalk a)
  · rintro ⟨⟨u,v,z⟩,w⟩ ha
    obtain ⟨h0,h1,h2,h3⟩ := (mem_literal_walks G ok (u,v,z) w).mp ha
    exact (mem_literal_walks G ok' (z,w,u) v).mpr ⟨h2,h1.symm,h0,(h u v w z).mp h3⟩
  · intro a _ b _ he
    exact reverse_walk_involutive.injective he
  · rintro ⟨⟨z,w,u⟩,v⟩ ha
    obtain ⟨h0,h1,h2,h3⟩ := (mem_literal_walks G ok' (z,w,u) v).mp ha
    exact ⟨⟨(u,v,z),w⟩,(mem_literal_walks G ok (u,v,z) w).mpr
      ⟨h2,h1.symm,h0,(h u v w z).mpr h3⟩,rfl⟩

theorem literal_four_union_bound (G : SimpleGraph V)
    (a b c d : Triple V → V → Prop) :
    (literalWalks G (fun t w => a t w ∨ b t w ∨ c t w ∨ d t w)).card ≤
      (literalWalks G a).card + (literalWalks G b).card +
      (literalWalks G c).card + (literalWalks G d).card := by
  classical
  let A := literalWalks G a
  let B := literalWalks G b
  let C := literalWalks G c
  let D := literalWalks G d
  have hs : literalWalks G (fun t w => a t w ∨ b t w ∨ c t w ∨ d t w) ⊆
      ((A ∪ B) ∪ C) ∪ D := by
    rintro ⟨t,w⟩ ht
    obtain ⟨h0,h1,h2,ha | hb | hc | hd⟩ := (mem_literal_walks G _ t w).mp ht
    · exact Finset.mem_union.mpr (Or.inl (Finset.mem_union.mpr (Or.inl
        (Finset.mem_union.mpr (Or.inl ((mem_literal_walks G a t w).mpr ⟨h0,h1,h2,ha⟩))))))
    · exact Finset.mem_union.mpr (Or.inl (Finset.mem_union.mpr (Or.inl
        (Finset.mem_union.mpr (Or.inr ((mem_literal_walks G b t w).mpr ⟨h0,h1,h2,hb⟩))))))
    · exact Finset.mem_union.mpr (Or.inl (Finset.mem_union.mpr (Or.inr
        ((mem_literal_walks G c t w).mpr ⟨h0,h1,h2,hc⟩))))
    · exact Finset.mem_union.mpr (Or.inr ((mem_literal_walks G d t w).mpr ⟨h0,h1,h2,hd⟩))
  calc
    _ ≤ (((A ∪ B) ∪ C) ∪ D).card := Finset.card_le_card hs
    _ ≤ ((A ∪ B) ∪ C).card + D.card := Finset.card_union_le _ _
    _ ≤ (A ∪ B).card + C.card + D.card :=
      Nat.add_le_add_right (Finset.card_union_le _ _) _
    _ ≤ _ := Nat.add_le_add_right (Nat.add_le_add_right (Finset.card_union_le A B) _) _

end Generic

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

theorem clean_projection_reverse (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u z : X × Y) (p : P) (l : L) :
    cleanProjection A f g u z p l ↔ cleanProjection A f g z u p l := by
  constructor <;> rintro ⟨q,r,hpq,hlr,hql,hpl,hpr,hq,hr,h0,h3,h0',h3'⟩
  · exact ⟨q,r,hpq,hlr,hql,hpl,hpr,
      by rw [hq,Finset.pair_comm],by rw [hr,Finset.pair_comm],h3,h0,h3',h0'⟩
  · exact ⟨q,r,hpq,hlr,hql,hpl,hpr,
      by rw [hq,Finset.pair_comm],by rw [hr,Finset.pair_comm],h3,h0,h3',h0'⟩

theorem proper_reverse_forward (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u v w z : X × Y)
    (h : properHost C f g (seq3 u z (v,w))) :
    properHost C f g (seq3 z u (w,v)) := by
  let rev : Fin 4 → Fin 4 := fun i => i.rev
  have hi : Function.Injective rev := by
    intro i j he
    have hh := congrArg (fun k : Fin 4 => k.rev) he
    simpa [rev] using hh
  have he (i : Fin 4) : seq3 z u (w,v) i = seq3 u z (v,w) (rev i) := by
    fin_cases i <;> rfl
  refine ⟨?_,?_,?_⟩
  · intro i j hh
    apply hi
    apply h.1
    simpa only [he] using hh
  · intro i j hh
    apply hi
    apply h.2.1
    simpa only [he] using hh
  · intro i
    fin_cases i
    · have h2 := h.2.2 (2 : Fin 3)
      exact h2.symm
    · have h1 := h.2.2 (1 : Fin 3)
      exact h1.symm
    · have h0 := h.2.2 (0 : Fin 3)
      exact h0.symm

theorem proper_reverse (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u v w z : X × Y) :
    properHost C f g (seq3 u z (v,w)) ↔ properHost C f g (seq3 z u (w,v)) :=
  ⟨proper_reverse_forward C f g u v w z,proper_reverse_forward C f g z w v u⟩

def secondPoint (A C : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (t : Triple (X × Y)) (w : X × Y) : Prop :=
  properHost C f g (seq3 t.1 t.2.2 (t.2.1,w)) ∧
    ∃ p l, cleanProjection A f g t.1 t.2.2 p l ∧ w.1 ∈ f p

def secondLine (A C : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (t : Triple (X × Y)) (w : X × Y) : Prop :=
  properHost C f g (seq3 t.1 t.2.2 (t.2.1,w)) ∧
    ∃ p l, cleanProjection A f g t.1 t.2.2 p l ∧ w.2 ∈ g l

theorem point_reverse_predicate (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u v w z : X × Y) :
    firstPoint A C f g (u,v,z) w ↔ secondPoint A C f g (z,w,u) v := by
  constructor
  · rintro ⟨hp,p,l,hproj,hinner⟩
    exact ⟨(proper_reverse C f g u v w z).mp hp,p,l,
      (clean_projection_reverse A f g u z p l).mp hproj,hinner⟩
  · rintro ⟨hp,p,l,hproj,hinner⟩
    exact ⟨(proper_reverse C f g u v w z).mpr hp,p,l,
      (clean_projection_reverse A f g u z p l).mpr hproj,hinner⟩

theorem line_reverse_predicate (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u v w z : X × Y) :
    firstLine A C f g (u,v,z) w ↔ secondLine A C f g (z,w,u) v := by
  constructor
  · rintro ⟨hp,p,l,hproj,hinner⟩
    exact ⟨(proper_reverse C f g u v w z).mp hp,p,l,
      (clean_projection_reverse A f g u z p l).mp hproj,hinner⟩
  · rintro ⟨hp,p,l,hproj,hinner⟩
    exact ⟨(proper_reverse C f g u v w z).mpr hp,p,l,
      (clean_projection_reverse A f g u z p l).mpr hproj,hinner⟩

theorem point_reverse_card (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    (literalWalks (hostGraph C f g) (firstPoint A C f g)).card =
      (literalWalks (hostGraph C f g) (secondPoint A C f g)).card :=
  reverse_walk_card _ _ _ (point_reverse_predicate A C f g)

theorem line_reverse_card (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    (literalWalks (hostGraph C f g) (firstLine A C f g)).card =
      (literalWalks (hostGraph C f g) (secondLine A C f g)).card :=
  reverse_walk_card _ _ _ (line_reverse_predicate A C f g)

theorem second_point_walk_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (D : ℕ)
    (hD : ∀ v, degreeN (hostGraph C f g) v ≤ D) :
    ((literalWalks (hostGraph C f g) (secondPoint A C f g)).card : ℝ)^2 ≤
      (pointBook I A C f g : ℝ) * (D : ℝ) * Matrix.trace (realAdj (hostGraph C f g)^4) := by
  rw [← point_reverse_card]
  exact first_point_walk_bound I A C f g hAI D hD

theorem second_line_walk_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (D : ℕ)
    (hD : ∀ v, degreeN (hostGraph C f g) v ≤ D) :
    ((literalWalks (hostGraph C f g) (secondLine A C f g)).card : ℝ)^2 ≤
      (lineBook I A C f g : ℝ) * (D : ℝ) * Matrix.trace (realAdj (hostGraph C f g)^4) := by
  rw [← line_reverse_card]
  exact first_line_walk_bound I A C f g hAI D hD

/-- At least one of the four inner obstructions, on a single surviving
original projection with clean outer symbols. -/
def anyInner (A C : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (t : Triple (X × Y)) (w : X × Y) : Prop :=
  properHost C f g (seq3 t.1 t.2.2 (t.2.1,w)) ∧
    ∃ p l, cleanProjection A f g t.1 t.2.2 p l ∧
      (t.2.1.1 ∈ f p ∨ t.2.1.2 ∈ g l ∨ w.1 ∈ f p ∨ w.2 ∈ g l)

theorem any_inner_iff (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (t : Triple (X × Y)) (w : X × Y) :
    anyInner A C f g t w ↔ firstPoint A C f g t w ∨ firstLine A C f g t w ∨
      secondPoint A C f g t w ∨ secondLine A C f g t w := by
  constructor
  · rintro ⟨hp,p,l,hproj,h1 | h2 | h3 | h4⟩
    · exact Or.inl ⟨hp,p,l,hproj,h1⟩
    · exact Or.inr (Or.inl ⟨hp,p,l,hproj,h2⟩)
    · exact Or.inr (Or.inr (Or.inl ⟨hp,p,l,hproj,h3⟩))
    · exact Or.inr (Or.inr (Or.inr ⟨hp,p,l,hproj,h4⟩))
  · rintro (⟨hp,p,l,hproj,h1⟩ | ⟨hp,p,l,hproj,h2⟩ |
      ⟨hp,p,l,hproj,h3⟩ | ⟨hp,p,l,hproj,h4⟩)
    · exact ⟨hp,p,l,hproj,Or.inl h1⟩
    · exact ⟨hp,p,l,hproj,Or.inr (Or.inl h2)⟩
    · exact ⟨hp,p,l,hproj,Or.inr (Or.inr (Or.inl h3))⟩
    · exact ⟨hp,p,l,hproj,Or.inr (Or.inr (Or.inr h4))⟩

theorem any_inner_card (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    (literalWalks (hostGraph C f g) (anyInner A C f g)).card ≤
      2 * (literalWalks (hostGraph C f g) (firstPoint A C f g)).card +
      2 * (literalWalks (hostGraph C f g) (firstLine A C f g)).card := by
  have he : anyInner A C f g = (fun t w => firstPoint A C f g t w ∨
      firstLine A C f g t w ∨ secondPoint A C f g t w ∨ secondLine A C f g t w) := by
    funext t w
    exact propext (any_inner_iff A C f g t w)
  rw [he]
  have h := literal_four_union_bound (hostGraph C f g) (firstPoint A C f g)
    (firstLine A C f g) (secondPoint A C f g) (secondLine A C f g)
  rw [← point_reverse_card,← line_reverse_card] at h
  omega

end Source

section Arithmetic

/-- No fractional powers or floating arithmetic: r^(47/8) is
represented by an eighth-power certificate. -/
theorem blocker_eighth (i B D Q BK T L4 r : ℝ)
    (hi : 0 ≤ i) (hB : 0 ≤ B) (hD : 0 ≤ D) (hQ : 0 ≤ Q)
    (hBK : 0 ≤ BK) (hT : 0 ≤ T) (hL : 0 ≤ L4) (hr : 0 ≤ r)
    (h1 : i^2 ≤ B*D*Q) (h2 : B^4 ≤ BK^4*r^23)
    (h3 : D ≤ T*r) (h4 : Q ≤ L4*r^5) :
    i^8 ≤ BK^4*T^4*L4^4*r^47 := by
  have hs := pow_le_pow_left₀ (sq_nonneg i) h1 4
  have hd := pow_le_pow_left₀ hD h3 4
  have hq := pow_le_pow_left₀ hQ h4 4
  calc
    i^8 = (i^2)^4 := by ring
    _ ≤ (B*D*Q)^4 := hs
    _ = B^4*D^4*Q^4 := by ring
    _ ≤ (BK^4*r^23)*(T*r)^4*(L4*r^5)^4 := by
      exact mul_le_mul (mul_le_mul h2 hd (by positivity) (by positivity))
        hq (by positivity) (by positivity)
    _ = _ := by ring

/-- Obtain the book fourth-power certificate directly from the
mixed Cauchy bound and the original source Gram square budget. -/
theorem book_fourth_certificate (B G c G0 BK r : ℝ)
    (hB : 0 ≤ B) (hG : 0 ≤ G) (hc : 0 ≤ c) (hG0 : 0 ≤ G0)
    (hBK : 0 ≤ BK) (hr : 0 ≤ r)
    (h1 : B^2 ≤ c*r^6*G) (h2 : G^2 ≤ G0^2*r^11)
    (h3 : c*G0 ≤ BK^2) :
    B^4 ≤ BK^4*r^23 := by
  have hs := pow_le_pow_left₀ (sq_nonneg B) h1 2
  have ht := pow_le_pow_left₀ (mul_nonneg hc hG0) h3 2
  calc
    B^4 = (B^2)^2 := by ring
    _ ≤ (c*r^6*G)^2 := hs
    _ = (c*r^6)^2*G^2 := by ring
    _ ≤ (c*r^6)^2*(G0^2*r^11) :=
      mul_le_mul_of_nonneg_left h2 (by positivity)
    _ = (c*G0)^2*r^23 := by ring
    _ ≤ (BK^2)^2*r^23 := mul_le_mul_of_nonneg_right ht (by positivity)
    _ = _ := by ring

theorem nonneg_square_order (a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (h : a^2 ≤ b^2) : a ≤ b := by
  by_contra! hlt
  have hp := mul_pos (sub_pos.mpr hlt) (show 0 < a+b by linarith)
  nlinarith only [hp,h]

theorem eighth_order (a b : ℝ) (ha : 0 ≤ a) (hb : 0 ≤ b)
    (h : a^8 ≤ b^8) : a ≤ b := by
  have h4 : a^4 ≤ b^4 := nonneg_square_order _ _ (by positivity) (by positivity)
    (by rw [← pow_mul,← pow_mul]; exact h)
  have h2 : a^2 ≤ b^2 := nonneg_square_order _ _ (by positivity) (by positivity)
    (by rw [← pow_mul,← pow_mul]; exact h4)
  exact nonneg_square_order _ _ ha hb h2

theorem four_blocker_low_gate (N x y BK T L4 eps r : ℝ)
    (hN : 0 ≤ N) (hx : 0 ≤ x) (hy : 0 ≤ y) (he : 0 ≤ eps) (hr : 0 ≤ r)
    (hU : N ≤ 2*x+2*y)
    (hX : x^8 ≤ BK^4*T^4*L4^4*r^47)
    (hY : y^8 ≤ BK^4*T^4*L4^4*r^47)
    (hgate : 4^8*BK^4*T^4*L4^4 ≤ eps^8*r) :
    N ≤ eps*r^6 := by
  have hlim : BK^4*T^4*L4^4*r^47 ≤ (eps*r^6/4)^8 := by
    have hpos : (0 : ℝ) < 4^8 := by norm_num
    -- use the same positive factor on both sides, without rounding
    have h' : (4:ℝ)^8*(BK^4*T^4*L4^4*r^47) ≤ (4:ℝ)^8*(eps*r^6/4)^8 := by
      calc
        _ = (4:ℝ)^8*BK^4*T^4*L4^4*r^47 := by ring
        _ ≤ eps^8*r*r^47 := by
          exact mul_le_mul_of_nonneg_right hgate (by positivity)
        _ = _ := by ring
    exact le_of_mul_le_mul_left h' hpos
  have hxx := eighth_order x (eps*r^6/4) hx (by positivity) (hX.trans hlim)
  have hyy := eighth_order y (eps*r^6/4) hy (by positivity) (hY.trans hlim)
  linarith

end Arithmetic

#print axioms reverse_walk_involutive
#print axioms reverse_walk_card
#print axioms literal_four_union_bound
#print axioms clean_projection_reverse
#print axioms proper_reverse_forward
#print axioms proper_reverse
#print axioms point_reverse_predicate
#print axioms line_reverse_predicate
#print axioms point_reverse_card
#print axioms line_reverse_card
#print axioms second_point_walk_bound
#print axioms second_line_walk_bound
#print axioms any_inner_iff
#print axioms any_inner_card
#print axioms blocker_eighth
#print axioms book_fourth_certificate
#print axioms nonneg_square_order
#print axioms eighth_order
#print axioms four_blocker_low_gate
end Mathlab.GIO003.G6F16E2
