import Gio003F17C4
import Mathlib.Data.Nat.Choose.Basic

/-! G6-F17-C5: literal original flag counts, Moore-excess size
envelopes and minimal unordered-pair alphabet envelopes. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17C5
open scoped BigOperators Classical
open Mathlab.GIO003.G6F15C Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F17C1
open Mathlab.GIO003.G6F17C2 Mathlab.GIO003.G6F17C3A Mathlab.GIO003.G6F17C3B
open Mathlab.GIO003.G6F17C4

section Count
variable {P L : Type*} [DecidableEq P] [DecidableEq L]

theorem point_flag_fiber (I : Finset (P × L)) (p : P) :
    (I.filter (fun a => a.1=p)).card =
      (incident (lines I) (sourceInc I) p).card := by
  classical
  have h : (I.filter (fun a => a.1=p)) =
      (incident (lines I) (sourceInc I) p).image (fun l => (p,l)) := by
    ext a
    constructor
    · intro ha
      obtain ⟨hm,he⟩ := Finset.mem_filter.mp ha
      refine Finset.mem_image.mpr ⟨a.2,?_,?_⟩
      · apply Finset.mem_filter.mpr
        exact ⟨(mem_lines I a.2).mpr ⟨a.1,hm⟩,by
          change (p,a.2) ∈ I
          rw [← he]
          exact hm⟩
      · exact Prod.ext he.symm rfl
    · intro ha
      obtain ⟨l,hl,rfl⟩ := Finset.mem_image.mp ha
      exact Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hl).2,rfl⟩
  rw [h,Finset.card_image_of_injective]
  intro l m he
  exact congrArg Prod.snd he

theorem line_flag_fiber (I : Finset (P × L)) (l : L) :
    (I.filter (fun a => a.2=l)).card =
      (onLine (points I) (sourceInc I) l).card := by
  classical
  have h : (I.filter (fun a => a.2=l)) =
      (onLine (points I) (sourceInc I) l).image (fun p => (p,l)) := by
    ext a
    constructor
    · intro ha
      obtain ⟨hm,he⟩ := Finset.mem_filter.mp ha
      refine Finset.mem_image.mpr ⟨a.1,?_,?_⟩
      · apply Finset.mem_filter.mpr
        exact ⟨(mem_points I a.1).mpr ⟨a.2,hm⟩,by
          change (a.1,l) ∈ I
          rw [← he]
          exact hm⟩
      · exact Prod.ext rfl he.symm
    · intro ha
      obtain ⟨p,hp,rfl⟩ := Finset.mem_image.mp ha
      exact Finset.mem_filter.mpr ⟨(Finset.mem_filter.mp hp).2,rfl⟩
  rw [h,Finset.card_image_of_injective]
  intro p q he
  exact congrArg Prod.fst he

theorem flags_count_points (I : Finset (P × L)) (t : ℕ)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card=t+1) :
    I.card=(points I).card*(t+1) := by
  classical
  calc
    _ = ∑ p ∈ points I, (I.filter (fun a => a.1=p)).card :=
      Finset.card_eq_sum_card_fiberwise
        (fun a ha => (mem_points I a.1).mpr ⟨a.2,ha⟩)
    _ = ∑ _p ∈ points I, (t+1) := by
      apply Finset.sum_congr rfl
      intro p hp
      rw [point_flag_fiber,hd p hp]
    _ = _ := by simp

theorem flags_count_lines (I : Finset (P × L)) (s : ℕ)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card=s+1) :
    I.card=(lines I).card*(s+1) := by
  classical
  calc
    _ = ∑ l ∈ lines I, (I.filter (fun a => a.2=l)).card :=
      Finset.card_eq_sum_card_fiberwise
        (fun a ha => (mem_lines I a.2).mpr ⟨a.1,ha⟩)
    _ = ∑ _l ∈ lines I, (s+1) := by
      apply Finset.sum_congr rfl
      intro l hl
      rw [line_flag_fiber,he l hl]
    _ = _ := by simp

end Count

section Scalar

noncomputable def sourceV0 (b C : ℝ) : ℝ := (b+1)*(b^2+1+C)
noncomputable def sourceN0 (b C : ℝ) : ℝ := (b+1)*sourceV0 b C
noncomputable def sourceA0 (b C : ℝ) : ℝ := 2*sourceV0 b C+3

/-- Literal double count plus the exact F3 line Moore-excess interval.
This is valid without a completion or an assumption of equal s,t. -/
theorem moore_size_envelopes (VP VL N s t r b C : ℝ)
    (hr : 1 ≤ r) (hb : 1 ≤ b) (hC : 0 ≤ C)
    (hrs : r ≤ s) (hrt : r ≤ t) (hsb : s ≤ b*r) (htb : t ≤ b*r)
    (hNP : N=(t+1)*VP) (hNL : N=(s+1)*VL)
    (hlo : (t+1)*(s*t+1) ≤ VL)
    (hhi : VL ≤ (t+1)*(s*t+1)+C*r^2) :
    VP ≤ sourceV0 b C*r^3 ∧ VL ≤ sourceV0 b C*r^3 ∧
      r^4 ≤ N ∧ N ≤ sourceN0 b C*r^4 := by
  have hr0 : 0 ≤ r := by linarith
  have hb0 : 0 ≤ b := by linarith
  have hs0 : 0 ≤ s := by linarith
  have ht0 : 0 ≤ t := by linarith
  have hsp : s+1 ≤ (b+1)*r := by linarith
  have htp : t+1 ≤ (b+1)*r := by linarith
  have hst : s*t ≤ b^2*r^2 := by
    calc
      _ ≤ (b*r)*(b*r) := mul_le_mul hsb htb ht0 (mul_nonneg hb0 hr0)
      _ = _ := by ring
  have hr2 : 1 ≤ r^2 := by nlinarith [sq_nonneg (r-1)]
  let Q : ℝ := s*t+1+C*r^2
  have hQ0 : 0 ≤ Q := by
    dsimp [Q]
    positivity
  have hQ : Q ≤ (b^2+1+C)*r^2 := by
    dsimp [Q]
    nlinarith only [hst,hr2]
  have hL : VL ≤ (t+1)*Q := by
    calc
      _ ≤ _ := hhi
      _ ≤ _ := by
        dsimp [Q]
        nlinarith only [mul_nonneg ht0 (mul_nonneg hC (sq_nonneg r))]
  have hPmul : (t+1)*VP ≤ (t+1)*((s+1)*Q) := by
    calc
      _ = (s+1)*VL := hNP.symm.trans hNL
      _ ≤ (s+1)*((t+1)*Q) := mul_le_mul_of_nonneg_left hL (by linarith)
      _ = _ := by ring
  have hP : VP ≤ (s+1)*Q := by
    by_contra! hbad
    have hstrict : (t+1)*((s+1)*Q) < (t+1)*VP :=
      mul_lt_mul_of_pos_left hbad (show 0 < t+1 by linarith)
    exact (not_lt_of_ge hPmul) hstrict
  have hPQ : VP ≤ sourceV0 b C*r^3 := by
    calc
      _ ≤ _ := hP
      _ ≤ ((b+1)*r)*((b^2+1+C)*r^2) :=
        mul_le_mul hsp hQ hQ0 (by positivity)
      _ = _ := by unfold sourceV0; ring
  have hLQ : VL ≤ sourceV0 b C*r^3 := by
    calc
      _ ≤ _ := hL
      _ ≤ ((b+1)*r)*((b^2+1+C)*r^2) :=
        mul_le_mul htp hQ hQ0 (by positivity)
      _ = _ := by unfold sourceV0; ring
  have hstlo : r*r ≤ s*t := mul_le_mul hrs hrt hr0 hs0
  have hlow : r^4 ≤ N := by
    calc
      _ = (r*r)*(r*r) := by ring
      _ ≤ ((s+1)*(t+1))*(s*t+1) := by
        apply mul_le_mul
        · exact mul_le_mul (by linarith : r ≤ s+1)
            (by linarith : r ≤ t+1) hr0 (by linarith)
        · linarith
        · positivity
        · positivity
      _ = (s+1)*((t+1)*(s*t+1)) := by ring
      _ ≤ (s+1)*VL := mul_le_mul_of_nonneg_left hlo (by linarith)
      _ = N := hNL.symm
  have hVL0 : 0 ≤ VL :=
    (show 0 ≤ (t+1)*(s*t+1) by positivity).trans hlo
  have hu : N ≤ sourceN0 b C*r^4 := by
    rw [hNL]
    calc
      _ ≤ ((b+1)*r)*(sourceV0 b C*r^3) :=
        mul_le_mul hsp hLQ hVL0 (by positivity)
      _ = _ := by unfold sourceN0; ring
  exact ⟨hPQ,hLQ,hlow,hu⟩

/-- Exact predecessor threshold for a minimal complete alphabet.
For a positive number of rows this is the usual least a>=2
with choose(a,2)>=V. -/
def MinimalPairAlphabet (V a : ℕ) : Prop :=
  2 ≤ a ∧ V ≤ a.choose 2 ∧ (a-1).choose 2 < V

theorem minimal_alphabet_from_least (V a : ℕ) (hV : 0 < V)
    (ha : 2 ≤ a) (hcap : V ≤ a.choose 2)
    (hmin : ∀ z : ℕ, 2 ≤ z → z < a → z.choose 2 < V) :
    MinimalPairAlphabet V a := by
  refine ⟨ha,hcap,?_⟩
  by_cases h : a=2
  · subst a
    simpa using hV
  · exact hmin (a-1) (by omega) (by omega)

/-- Root-free algebraic upper envelope using the predecessor capacity.
The lower capacity is retained in the definition, not needed here. -/
theorem minimal_alphabet_scale (V a : ℕ) (v0 r u : ℝ)
    (hmin : MinimalPairAlphabet V a) (hv0 : 0 ≤ v0)
    (hr : 1 ≤ r) (hu : 1 ≤ u) (hsqrt : u^2=r)
    (hV : (V:ℝ) ≤ v0*r^3) :
    (a:ℝ) ≤ (2*v0+3)*r*u := by
  have ha := hmin.1
  have hprev := hmin.2.2
  rw [Nat.choose_two_right] at hprev
  have hn : (a-1)*(a-2) < 2*V := by
    rw [show a-1-1=a-2 by omega] at hprev
    omega
  have hcast : ((a-1:ℕ):ℝ)*((a-2:ℕ):ℝ) < 2*(V:ℝ) := by
    exact_mod_cast hn
  rw [Nat.cast_sub (by omega : 1 ≤ a),Nat.cast_sub ha] at hcast
  norm_num at hcast
  have ha2 : 0 ≤ (a:ℝ)-2 := by
    have hh : (2:ℝ) ≤ (a:ℝ) := by exact_mod_cast ha
    linarith
  have hr0 : 0 ≤ r := by linarith
  have hu0 : 0 ≤ u := by linarith
  have hru : 1 ≤ r*u := by
    simpa using mul_le_mul hr hu (show 0 ≤ (1:ℝ) by norm_num) hr0
  have hsq : ((a:ℝ)-2)^2 ≤ ((2*v0+1)*r*u)^2 := by
    calc
      _ ≤ 2*(V:ℝ) := by nlinarith only [hcast,ha2]
      _ ≤ 2*(v0*r^3) := by linarith only [hV]
      _ = (2*v0)*r^3 := by ring
      _ ≤ (2*v0+1)^2*r^3 :=
        mul_le_mul_of_nonneg_right (by nlinarith [sq_nonneg v0]) (by positivity)
      _ = _ := by
        symm
        calc
          _ = (2*v0+1)^2*r^2*u^2 := by ring
          _ = _ := by rw [hsqrt]; ring
  have hle : (a:ℝ)-2 ≤ (2*v0+1)*r*u := by
    by_contra! hbad
    have hpos := mul_pos (sub_pos.mpr hbad)
      (show 0 < ((a:ℝ)-2)+(2*v0+1)*r*u by
        have h0 : 0 ≤ (2*v0+1)*r*u := by positivity
        linarith)
    nlinarith only [hpos,hsq]
  nlinarith only [hle,hru]

theorem alphabet_product_scale (aP aL a0 r u : ℝ)
    (haP : 0 ≤ aP) (haL : 0 ≤ aL) (ha0 : 0 ≤ a0)
    (hr : 1 ≤ r) (hu : 1 ≤ u) (hsqrt : u^2=r)
    (hp : aP ≤ a0*r*u) (hl : aL ≤ a0*r*u) :
    aP*aL ≤ a0^2*r^3 := by
  have hr0 : 0 ≤ r := by linarith
  have hu0 : 0 ≤ u := by linarith
  calc
    _ ≤ (a0*r*u)*(a0*r*u) := mul_le_mul hp hl haL (by positivity)
    _ = a0^2*r^2*u^2 := by ring
    _ = _ := by rw [hsqrt]; ring

end Scalar

section Typed
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L] [Fintype X] [Fintype Y]

/-- All F3 source cardinality envelopes, derived on literal active
original flags. The Moore-excess interval is the F3 input. -/
theorem original_source_envelopes (I : Finset (P × L))
    (s t : ℕ)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card=s+1)
    (b C r u : ℝ) (hb : 1 ≤ b) (hC : 0 ≤ C)
    (hr : 1 ≤ r) (hu : 1 ≤ u) (hsqrt : u^2=r)
    (hrs : r ≤ (s:ℝ)) (hrt : r ≤ (t:ℝ))
    (hsb : (s:ℝ) ≤ b*r) (htb : (t:ℝ) ≤ b*r)
    (hlo : ((t:ℝ)+1)*((s:ℝ)*(t:ℝ)+1) ≤ ((lines I).card:ℝ))
    (hhi : ((lines I).card:ℝ) ≤ ((t:ℝ)+1)*((s:ℝ)*(t:ℝ)+1)+C*r^2)
    (haP : MinimalPairAlphabet (points I).card (Fintype.card X))
    (haL : MinimalPairAlphabet (lines I).card (Fintype.card Y)) :
    ((points I).card:ℝ) ≤ sourceV0 b C*r^3 ∧
    ((lines I).card:ℝ) ≤ sourceV0 b C*r^3 ∧
    r^4 ≤ (I.card:ℝ) ∧ (I.card:ℝ) ≤ sourceN0 b C*r^4 ∧
    (Fintype.card X:ℝ) ≤ sourceA0 b C*r*u ∧
    (Fintype.card Y:ℝ) ≤ sourceA0 b C*r*u ∧
    (Fintype.card X:ℝ)*(Fintype.card Y:ℝ) ≤ (sourceA0 b C)^2*r^3 := by
  have hNP : (I.card:ℝ) = ((t:ℝ)+1)*((points I).card:ℝ) := by
    rw [flags_count_points I t hd]
    push_cast <;> ring
  have hNL : (I.card:ℝ) = ((s:ℝ)+1)*((lines I).card:ℝ) := by
    rw [flags_count_lines I s he]
    push_cast <;> ring
  obtain ⟨hP,hL,hNlo,hNhi⟩ := moore_size_envelopes
    ((points I).card:ℝ) ((lines I).card:ℝ) (I.card:ℝ) (s:ℝ) (t:ℝ) r b C
    hr hb hC hrs hrt hsb htb hNP hNL hlo hhi
  have hb0 : 0 ≤ b := by linarith
  have hv0 : 0 ≤ sourceV0 b C := by unfold sourceV0; positivity
  have hap := minimal_alphabet_scale (points I).card (Fintype.card X)
    (sourceV0 b C) r u haP hv0 hr hu hsqrt hP
  have hal := minimal_alphabet_scale (lines I).card (Fintype.card Y)
    (sourceV0 b C) r u haL hv0 hr hu hsqrt hL
  change (Fintype.card X:ℝ) ≤ sourceA0 b C*r*u at hap
  change (Fintype.card Y:ℝ) ≤ sourceA0 b C*r*u at hal
  have hprod := alphabet_product_scale (Fintype.card X:ℝ) (Fintype.card Y:ℝ)
    (sourceA0 b C) r u (by positivity) (by positivity)
    (by unfold sourceA0; positivity) hr hu hsqrt hap hal
  exact ⟨hP,hL,hNlo,hNhi,hap,hal,hprod⟩

end Typed

#print axioms point_flag_fiber
#print axioms line_flag_fiber
#print axioms flags_count_points
#print axioms flags_count_lines
#print axioms moore_size_envelopes
#print axioms minimal_alphabet_from_least
#print axioms minimal_alphabet_scale
#print axioms alphabet_product_scale
#print axioms original_source_envelopes
end Mathlab.GIO003.G6F17C5
