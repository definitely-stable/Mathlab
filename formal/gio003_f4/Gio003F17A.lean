import Gio003F16F

/-! G6-F17-A: integrate the actual matrix fourth-moment inequality on
one global selector; derive the LOW fourth-moment cap from literal
source sixsets. No stochastic independence between moments. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17A
open MeasureTheory ProbabilityTheory
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13B
open Mathlab.GIO003.G6F13C1B Mathlab.GIO003.G6F13C2
open Mathlab.GIO003.G6F14B Mathlab.GIO003.G6F14C
open Mathlab.GIO003.G6F16F

section Integral

/-- A nonnegative 2-by-2 quadratic form, including zero diagonal. -/
theorem pointwise_quadratic (a b c t : ℝ)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c) (h : b^2 ≤ a*c) :
    2*t*b ≤ t^2*a+c := by
  by_cases hz : a = 0
  · have hb2 : b^2 ≤ (0:ℝ)^2 := by simpa [hz] using h
    have hb0 := Mathlab.GIO003.G6F16E2.nonneg_square_order b 0 hb (by norm_num) hb2
    have he : b = 0 := le_antisymm hb0 hb
    simpa [hz,he] using hc
  · have hap : 0 < a := lt_of_le_of_ne ha (Ne.symm hz)
    have hp : 0 ≤ a*(t^2*a+c-2*t*b) := by
      nlinarith only [sq_nonneg (t*a-b),h]
    by_contra! hbad
    have hn := mul_neg_of_pos_of_neg hap (sub_neg.mpr hbad)
    linarith only [hp,hn]

/-- Recover determinant nonnegativity from every quadratic test.
No division by a vanishing expectation. -/
theorem quadratic_implies_square (a b c : ℝ)
    (ha : 0 ≤ a) (hb : 0 ≤ b) (hc : 0 ≤ c)
    (h : ∀ t : ℝ, 2*t*b ≤ t^2*a+c) : b^2 ≤ a*c := by
  by_cases hz : a = 0
  · by_cases hbz : b = 0
    · simp [hz,hbz]
    · have hbn : b ≠ 0 := hbz
      have hh := h ((c+1)/(2*b))
      have he : 2*((c+1)/(2*b))*b = c+1 := by
        field_simp [hbn] <;> ring
      rw [he,hz,mul_zero,zero_add] at hh
      linarith
  · have hh := mul_le_mul_of_nonneg_right (h (b/a)) ha
    have hleft : 2*(b/a)*b*a = 2*b^2 := by
      field_simp [hz] <;> ring
    have hright : ((b/a)^2*a+c)*a = b^2+a*c := by
      field_simp [hz] <;> ring
    rw [hleft,hright] at hh
    linarith

variable {Ω : Type*} [MeasurableSpace Ω]

/-- Integrate linear combinations of the three original functions.
Works for any measure with the stated integrability, including zero moments. -/
theorem integrated_moment_cauchy (μ : Measure Ω) (a b c : Ω → ℝ)
    (ha : Integrable a μ) (hb : Integrable b μ) (hc : Integrable c μ)
    (ha0 : ∀ ω, 0 ≤ a ω) (hb0 : ∀ ω, 0 ≤ b ω) (hc0 : ∀ ω, 0 ≤ c ω)
    (hp : ∀ ω, b ω ^ 2 ≤ a ω * c ω) :
    (∫ ω, b ω ∂μ)^2 ≤ (∫ ω, a ω ∂μ)*(∫ ω, c ω ∂μ) := by
  apply quadratic_implies_square _ _ _ (integral_nonneg ha0)
    (integral_nonneg hb0) (integral_nonneg hc0)
  intro t
  have h := integral_mono (hb.const_mul (2*t)) ((ha.const_mul (t^2)).add hc)
    (fun ω => pointwise_quadratic (a ω) (b ω) (c ω) t (ha0 ω) (hb0 ω) (hc0 ω) (hp ω))
  change (∫ ω, (2*t)*b ω ∂μ) ≤ ∫ ω, t^2*a ω+c ω ∂μ at h
  rw [integral_add (ha.const_mul (t^2)) hc,integral_const_mul,integral_const_mul] at h
  exact h

end Integral

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

noncomputable def selectedSecond (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : ℝ :=
  ∫ ω, Matrix.trace (sampledAdj C f g ω ^ 2) ∂selectorLaw C

noncomputable def selectedSixth (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : ℝ :=
  ∫ ω, Matrix.trace (sampledAdj C f g ω ^ 6) ∂selectorLaw C

theorem selected_even_nonneg (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (n : ℕ) :
    0 ≤ Matrix.trace (sampledAdj C f g ω ^ (2*n)) :=
  even_trace_nonneg _ (sampled_adj_symm C f g ω) n

theorem selected_moment_cauchy (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    selectedFourth C f g ^ 2 ≤ selectedSecond C f g * selectedSixth C f g := by
  classical
  exact integrated_moment_cauchy (selectorLaw C)
    (fun ω => Matrix.trace (sampledAdj C f g ω ^ 2))
    (fun ω => Matrix.trace (sampledAdj C f g ω ^ 4))
    (fun ω => Matrix.trace (sampledAdj C f g ω ^ 6))
    (sampled_trace_integrable C f g 2 hf hg)
    (sampled_trace_integrable C f g 4 hf hg)
    (sampled_trace_integrable C f g 6 hf hg)
    (fun ω => selected_even_nonneg C f g ω 1)
    (fun ω => selected_even_nonneg C f g ω 2)
    (fun ω => selected_even_nonneg C f g ω 3)
    (fun ω => trace_four_cauchy _ (sampled_adj_symm C f g ω))

theorem selected_second_exact (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) [DecidableRel (ownerGraph C f g).Adj]
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    selectedSecond C f g = coreWeight C f g := by
  unfold selectedSecond
  have he (ω : Sample (X := X) (Y := Y) C) :
      Matrix.trace (sampledAdj C f g ω ^ 2) =
        2*(physicalEdgeCount C f g ω:ℝ) :=
    trace_two_edges (physicalGraph C f g ω)
  simp_rw [he]
  rw [integral_const_mul,physical_edge_expectation C f g hfi hgi hf hg]
  ring

theorem core_weight_budget (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) [DecidableRel (ownerGraph C f g).Adj] :
    0 ≤ coreWeight C f g ∧ coreWeight C f g ≤ (C.card:ℝ) := by
  classical
  unfold coreWeight
  constructor
  · exact Finset.sum_nonneg (fun _ _ => by positivity)
  · calc
      _ ≤ ∑ _ : Owner C, (1:ℝ) := by
        apply Finset.sum_le_sum
        intro a _
        apply (div_le_iff₀ (by positivity : 0 < ((ownerGraph C f g).degree a:ℝ)+1)).mpr
        have hn : 0 ≤ ((ownerGraph C f g).degree a:ℝ) := by positivity
        linarith
      _ = _ := by simp [Owner]

theorem selected_source_moment_caps (A C : Finset (P × L)) (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y) (D : ℕ)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2)
    (hD : ∀ (ω : Sample (X := X) (Y := Y) C) v,
      degreeN (physicalGraph C f g ω) v ≤ D)
    (n0 T L6 r : ℝ) (hn : 0 ≤ n0) (hT : 0 ≤ T) (hr : 0 ≤ r)
    (hN : (A.card:ℝ) ≤ n0*r^4) (hcap : (D:ℝ) ≤ T*r)
    (hSix : ((sourceSixsets A f g).card:ℝ) ≤ r^6)
    (hL6 : 1+36*n0*T^2 ≤ L6) :
    (0 ≤ selectedSecond C f g ∧ selectedSecond C f g ≤ n0*r^4) ∧
    (0 ≤ selectedSixth C f g ∧ selectedSixth C f g ≤ L6*r^6) := by
  classical
  obtain ⟨hW0,hW⟩ := core_weight_budget C f g
  have hc : (C.card:ℝ) ≤ (A.card:ℝ) := by
    exact_mod_cast Finset.card_le_card hCA
  have hWcap := hW.trans (hc.trans hN)
  have h2 := selected_second_exact C f g hfi hgi hf hg
  have h6 := expected_trace_source_bound A C hCA f g D hfi hgi hf hg hD
  change selectedSixth C f g ≤ (3/128:ℝ)*((sourceSixsets A f g).card:ℝ) +
    36*(D:ℝ)^2*coreWeight C f g at h6
  refine ⟨⟨by rw [h2]; exact hW0,by rw [h2]; exact hWcap⟩,⟨?_,?_⟩⟩
  · exact integral_nonneg (fun ω => selected_even_nonneg C f g ω 3)
  · calc
      _ ≤ _ := h6
      _ ≤ (3/128:ℝ)*r^6 + 36*(T*r)^2*(n0*r^4) := by
        gcongr
      _ ≤ r^6 + 36*(T*r)^2*(n0*r^4) := by
        have h := mul_le_mul_of_nonneg_right (show (3/128:ℝ) ≤ 1 by norm_num)
          (show 0 ≤ r^6 by positivity)
        linarith only [h]
      _ = (1+36*n0*T^2)*r^6 := by ring
      _ ≤ L6*r^6 := mul_le_mul_of_nonneg_right hL6 (by positivity)

theorem selected_fourth_source_cap (A C : Finset (P × L)) (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y) (D : ℕ)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2)
    (hD : ∀ (ω : Sample (X := X) (Y := Y) C) v,
      degreeN (physicalGraph C f g ω) v ≤ D)
    (n0 T L6 E4 r : ℝ) (hn : 0 ≤ n0) (hT : 0 ≤ T) (he : 0 ≤ E4) (hr : 0 ≤ r)
    (hN : (A.card:ℝ) ≤ n0*r^4) (hcap : (D:ℝ) ≤ T*r)
    (hSix : ((sourceSixsets A f g).card:ℝ) ≤ r^6)
    (hL6 : 1+36*n0*T^2 ≤ L6) (hE4 : n0*L6 ≤ E4^2) :
    selectedFourth C f g ≤ E4*r^5 := by
  classical
  obtain ⟨⟨h20,h2⟩,⟨h60,h6⟩⟩ := selected_source_moment_caps A C hCA f g D
    hfi hgi hf hg hD n0 T L6 r hn hT hr hN hcap hSix hL6
  apply Mathlab.GIO003.G6F16E2.nonneg_square_order _ _
    (integral_nonneg (fun ω => selected_even_nonneg C f g ω 2)) (by positivity)
  calc
    selectedFourth C f g ^ 2 ≤ selectedSecond C f g * selectedSixth C f g :=
      selected_moment_cauchy C f g hf hg
    _ ≤ (n0*r^4)*(L6*r^6) :=
      mul_le_mul h2 h6 h60 (by positivity)
    _ = (n0*L6)*r^10 := by ring
    _ ≤ E4^2*r^10 := mul_le_mul_of_nonneg_right hE4 (by positivity)
    _ = (E4*r^5)^2 := by ring

theorem frozen_selected_fourth_cap (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (D K : ℕ)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner I, (f a.val.1).card = 2)
    (hg : ∀ a : Owner I, (g a.val.2).card = 2)
    (n0 T L6 E4 r : ℝ) (hn : 0 ≤ n0) (hT : 0 ≤ T) (he : 0 ≤ E4) (hr : 0 ≤ r)
    (hN : (I.card:ℝ) ≤ n0*r^4) (hcap : (D:ℝ) ≤ T*r)
    (hSix : ((sourceSixsets A f g).card:ℝ) ≤ r^6)
    (hL6 : 1+36*n0*T^2 ≤ L6) (hE4 : n0*L6 ≤ E4^2) :
    selectedFourth (frozenCore I A f g D K) f g ≤ E4*r^5 := by
  classical
  let C := frozenCore I A f g D K
  have hCA : C ⊆ A := frozen_core_subset_full I A f g D K
  have hCI : C ⊆ I := hCA.trans hAI
  have hN' : (A.card:ℝ) ≤ n0*r^4 := by
    have hh : (A.card:ℝ) ≤ (I.card:ℝ) := by exact_mod_cast Finset.card_le_card hAI
    exact hh.trans hN
  exact selected_fourth_source_cap A C hCA f g D hfi hgi
    (fun a => hf (ownerLift hCI a)) (fun a => hg (ownerLift hCI a))
    (fun ω => (frozen_core_degree_bounds I A f g D K ω).2.1)
    n0 T L6 E4 r hn hT he hr hN' hcap hSix hL6 hE4

end Source

#print axioms pointwise_quadratic
#print axioms quadratic_implies_square
#print axioms integrated_moment_cauchy
#print axioms selected_even_nonneg
#print axioms selected_moment_cauchy
#print axioms selected_second_exact
#print axioms core_weight_budget
#print axioms selected_source_moment_caps
#print axioms selected_fourth_source_cap
#print axioms frozen_selected_fourth_cap
end Mathlab.GIO003.G6F17A
