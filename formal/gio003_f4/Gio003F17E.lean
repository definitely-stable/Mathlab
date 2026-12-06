import Gio003F17D

/-! G6-F17-E: unified original source resource certificate and literal
inner LOW transfer. No input Gram, conflict, size or alphabet budget. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17E
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F14B
open Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F16E1 Mathlab.GIO003.G6F16E2
open Mathlab.GIO003.G6F16F Mathlab.GIO003.G6F17B Mathlab.GIO003.G6F17C1
open Mathlab.GIO003.G6F17C2 Mathlab.GIO003.G6F17C3A Mathlab.GIO003.G6F17C3B
open Mathlab.GIO003.G6F17C4 Mathlab.GIO003.G6F17C5 Mathlab.GIO003.G6F17D

/-- Fixed F3 source constants. M is integral, so (M+1)/2 is the
exact ceiling, with no numerical approximation. -/
noncomputable def sourceJsmall (b C ell : ℝ) (M : ℕ) : ℝ :=
  b*(b+1)*sourceA0 b C+ell*sourceV0 b C+(((M+1)/2:ℕ):ℝ)

noncomputable def sourceJ (b C ell : ℝ) (M : ℕ) : ℝ :=
  2*sourceJsmall b C ell M

noncomputable def sourceG (b C ell : ℝ) (M : ℕ) : ℝ :=
  2*sourceV0 b C*(b*(b+1))+2*(b+2)*sourceJsmall b C ell M+
    2*(b+1)*sourceV0 b C*sourceA0 b C

theorem half_budget_ceiling (M : ℕ) : (M:ℝ) ≤ 2*(((M+1)/2:ℕ):ℝ) := by
  have hn : M ≤ 2*((M+1)/2) := by omega
  exact_mod_cast hn

theorem source_constant_gate (b C ell : ℝ) (M : ℕ) :
    2*(b*(b+1))*sourceA0 b C+2*ell*sourceV0 b C+(M:ℝ) ≤
      2*sourceJsmall b C ell M := by
  unfold sourceJsmall
  linarith only [half_budget_ceiling M]

theorem source_constants_nonneg (b C ell : ℝ) (M : ℕ)
    (hb : 1 ≤ b) (hC : 0 ≤ C) (hell : 0 ≤ ell) :
    0 ≤ sourceV0 b C ∧ 0 ≤ sourceN0 b C ∧ 0 ≤ sourceA0 b C ∧
    0 ≤ sourceJsmall b C ell M ∧ 0 ≤ sourceJ b C ell M ∧
    0 ≤ sourceG b C ell M := by
  have hb0 : 0 ≤ b := by linarith
  unfold sourceG sourceJ sourceJsmall sourceN0 sourceA0 sourceV0
  exact ⟨by positivity,by positivity,by positivity,by positivity,by positivity,by positivity⟩

section Original
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- The F3 original-source input; no derived resource caps.
The two PSD witnesses refer to the literal original collinearity,
and minimality is the exact predecessor threshold. -/
structure SourceInput (I : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (WP : P → P → ℝ) (WL : L → L → ℝ) (s t : ℕ)
    (b C ell : ℝ) (M : ℕ) (r u : ℝ) : Prop where
  balance : 1 ≤ b
  excess : 0 ≤ C
  cutoff : 0 ≤ ell
  scale : 1 ≤ r
  root : 1 ≤ u
  root_sq : u^2=r
  s_lower : r ≤ (s:ℝ)
  t_lower : r ≤ (t:ℝ)
  s_upper : (s:ℝ) ≤ b*r
  t_upper : (t:ℝ) ≤ b*r
  no4 : NoFour (sourceInc I)
  no6 : NoSix (sourceInc I)
  point_regular : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card=t+1
  line_regular : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card=s+1
  moore_lower : ((t:ℝ)+1)*((s:ℝ)*(t:ℝ)+1) ≤ ((lines I).card:ℝ)
  moore_upper : ((lines I).card:ℝ) ≤ ((t:ℝ)+1)*((s:ℝ)*(t:ℝ)+1)+C*r^2
  point_minimal : MinimalPairAlphabet (points I).card (Fintype.card X)
  line_minimal : MinimalPairAlphabet (lines I).card (Fintype.card Y)
  point_injective : Function.Injective f
  line_injective : Function.Injective g
  point_pair : ∀ p ∈ points I, (f p).card=2
  line_pair : ∀ l ∈ lines I, (g l).card=2
  point_psd : sourcePSD (points I) WP
  line_psd : sourcePSD (lines I) WL
  point_dom : sourcePSD (points I) (fun p q =>
    WP p q-centeredCutoff (points I) (col (pointCollinear I)) (ell*r) p q)
  line_dom : sourcePSD (lines I) (fun l m =>
    WL l m-centeredCutoff (lines I) (col (lineCollinear I)) (ell*r) l m)
  point_budget : localBudget (points I) WP (2*(Fintype.card X-2)) ≤ (M:ℝ)*r^4
  line_budget : localBudget (lines I) WL (2*(Fintype.card Y-2)) ≤ (M:ℝ)*r^4

/-- The derived literal resources, with source constants fixed
independently of label maps and without deleted-source substitution. -/
structure SourceCertificate (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (s t : ℕ) (b C ell : ℝ) (M : ℕ) (r u : ℝ) : Prop where
  points_cap : ((points I).card:ℝ) ≤ sourceV0 b C*r^3
  lines_cap : ((lines I).card:ℝ) ≤ sourceV0 b C*r^3
  flags_lower : r^4 ≤ (I.card:ℝ)
  flags_upper : (I.card:ℝ) ≤ sourceN0 b C*r^4
  point_alphabet : (Fintype.card X:ℝ) ≤ sourceA0 b C*r*u
  line_alphabet : (Fintype.card Y:ℝ) ≤ sourceA0 b C*r*u
  physical_cap : (Fintype.card X:ℝ)*(Fintype.card Y:ℝ) ≤ (sourceA0 b C)^2*r^3
  point_degree : ∀ p : P, (I.filter (fun a => a.1=p)).card ≤ t+1
  line_degree : ∀ l : L, (I.filter (fun a => a.2=l)).card ≤ s+1
  point_overlap : overlapMass (points I) (pointCollinear I) f ≤ sourceJ b C ell M*r^4
  line_overlap : overlapMass (lines I) (lineCollinear I) g ≤ sourceJ b C ell M*r^4
  point_gram : (pointGram I f:ℝ)^2 ≤ (sourceG b C ell M)^2*r^11
  line_gram : (lineGram I g:ℝ)^2 ≤ (sourceG b C ell M)^2*r^11
  conflict : ((ownerGraph I f g).edgeFinset.card:ℝ) ≤ sourceJ b C ell M*r^4

theorem original_point_degree_cap (I : Finset (P × L)) (t : ℕ)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card=t+1)
    (p : P) : (I.filter (fun a => a.1=p)).card ≤ t+1 := by
  classical
  by_cases hp : p ∈ points I
  · rw [point_flag_fiber,hd p hp]
  · have he : I.filter (fun a => a.1=p) = ∅ := by
      apply Finset.eq_empty_iff_forall_notMem.mpr
      intro a ha
      obtain ⟨hm,hp'⟩ := Finset.mem_filter.mp ha
      exact hp ((mem_points I p).mpr ⟨a.2,by rw [← hp']; exact hm⟩)
    simp [he]

theorem original_line_degree_cap (I : Finset (P × L)) (s : ℕ)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card=s+1)
    (l : L) : (I.filter (fun a => a.2=l)).card ≤ s+1 := by
  classical
  by_cases hl : l ∈ lines I
  · rw [line_flag_fiber,he l hl]
  · have hz : I.filter (fun a => a.2=l) = ∅ := by
      apply Finset.eq_empty_iff_forall_notMem.mpr
      intro a ha
      obtain ⟨hm,hl'⟩ := Finset.mem_filter.mp ha
      exact hl ((mem_lines I l).mpr ⟨a.1,by rw [← hl']; exact hm⟩)
    simp [hz]

theorem original_source_certificate (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (WP : P → P → ℝ) (WL : L → L → ℝ) (s t : ℕ)
    (b C ell : ℝ) (M : ℕ) (r u : ℝ)
    (h : SourceInput I f g WP WL s t b C ell M r u) :
    SourceCertificate I f g s t b C ell M r u := by
  obtain ⟨hVP,hVL,hNlo,hNhi,haP,haL,hprod⟩ :=
    original_source_envelopes (X:=X) (Y:=Y) I s t h.point_regular h.line_regular
      b C r u h.balance h.excess h.scale h.root h.root_sq
      h.s_lower h.t_lower h.s_upper h.t_upper h.moore_lower h.moore_upper
      h.point_minimal h.line_minimal
  obtain ⟨hv,hn,ha,hj,hJ,hG⟩ := source_constants_nonneg b C ell M h.balance h.excess h.cutoff
  have hb : 0 ≤ b := by linarith [h.balance]
  have hs : 1 ≤ s := by exact_mod_cast (h.scale.trans h.s_lower)
  have ht : 1 ≤ t := by exact_mod_cast (h.scale.trans h.t_lower)
  have hI : I.Nonempty := by
    by_contra hnI
    rw [Finset.not_nonempty_iff_eq_empty.mp hnI] at hNlo
    simp at hNlo
    have hrp : 0 < r^4 := pow_pos (by linarith [h.scale]) _
    linarith
  obtain ⟨hOP,hOL,hGP,hGL⟩ :=
    original_typed_budgets I f g WP WL hI h.no4 h.no6 s t hs ht
      h.point_regular h.line_regular h.point_injective h.line_injective h.point_pair h.line_pair
      b (sourceV0 b C) (sourceA0 b C) ell (M:ℝ)
      (sourceJsmall b C ell M) (sourceG b C ell M) r u
      hb hv ha h.cutoff hj hG h.scale h.root h.root_sq h.s_upper h.t_upper
      hVP hVL haP haL h.point_psd h.line_psd h.point_dom h.line_dom h.point_budget h.line_budget
      (source_constant_gate b C ell M) (by unfold sourceG; exact le_rfl)
  have hconf := original_conflict_budget I f g h.no4 h.point_injective h.line_injective
    h.point_pair h.line_pair (sourceJsmall b C ell M) r hOP hOL
  exact ⟨hVP,hVL,hNlo,hNhi,haP,haL,hprod,
    original_point_degree_cap I t h.point_regular,
    original_line_degree_cap I s h.line_regular,hOP,hOL,hGP,hGL,hconf⟩

/-- The literal inner LOW bound from the actual original F3 assumptions.
Only the LOW sixset premise and fixed scalar moment/threshold gates
remain, not the derived geometry or source budgets. -/
theorem frozen_inner_low_from_original (I A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (WP : P → P → ℝ) (WL : L → L → ℝ)
    (hAI : A ⊆ I) (s t D K : ℕ) (b C ell : ℝ) (M : ℕ) (r u : ℝ)
    (h : SourceInput I f g WP WL s t b C ell M r u)
    (T BK L6 E4 L4 U eps r0 : ℝ)
    (hT : 0 ≤ T) (hBK : 0 ≤ BK) (hE4 : 0 ≤ E4) (hL4 : 0 ≤ L4)
    (heps : 0 ≤ eps) (hcap : (D:ℝ) ≤ T*r)
    (hSix : ((sourceSixsets A f g).card:ℝ) ≤ r^6)
    (hL6 : 1+36*sourceN0 b C*T^2 ≤ L6)
    (hE4cap : sourceN0 b C*L6 ≤ E4^2)
    (hBKcap : 16*(b+1)*((K:ℝ)+1)*sourceN0 b C*T*sourceG b C ell M ≤ BK^2)
    (hLcap : (twoPenalty K)^2*E4+T*(8*sourceN0 b C+4*sourceJ b C ell M) ≤ L4)
    (hU : 16*BK*T*L4 ≤ U^2) (hthreshold : U^8 ≤ eps^8*r0) (hr0 : r0 ≤ r) :
    let core := frozenCore I A f g D K
    ((literalWalks (hostGraph core f g) (anyInner A core f g)).card:ℝ) ≤ eps*r^6 := by
  have cert := original_source_certificate I f g WP WL s t b C ell M r u h
  obtain ⟨_,hn,_,_,hj,hG⟩ := source_constants_nonneg b C ell M h.balance h.excess h.cutoff
  have hdp : ((t+1:ℕ):ℝ) ≤ (b+1)*r := by
    push_cast
    linarith [h.t_upper,h.scale]
  have hdl : ((s+1:ℕ):ℝ) ≤ (b+1)*r := by
    push_cast
    linarith [h.s_upper,h.scale]
  exact frozen_inner_low_uniform_threshold I A f g hAI (t+1) (s+1) D K
    cert.point_degree cert.line_degree h.point_injective h.line_injective
    (fun a => h.point_pair _ ((mem_points I a.val.1).mpr ⟨a.val.2,a.property⟩))
    (fun a => h.line_pair _ ((mem_lines I a.val.2).mpr ⟨a.val.1,a.property⟩))
    b (sourceN0 b C) (sourceJ b C ell M) T (sourceG b C ell M)
    BK L6 E4 L4 U eps r0 r (by linarith [h.balance]) hn hj hT hG hBK hE4 hL4
    heps (by linarith [h.scale]) hdp hdl cert.flags_upper hcap cert.point_gram
    cert.line_gram cert.conflict hSix hL6 hE4cap hBKcap hLcap hU hthreshold hr0

end Original

#print axioms half_budget_ceiling
#print axioms source_constant_gate
#print axioms source_constants_nonneg
#print axioms original_point_degree_cap
#print axioms original_line_degree_cap
#print axioms original_source_certificate
#print axioms frozen_inner_low_from_original
end Mathlab.GIO003.G6F17E
