import Gio003F13A
import Mathlib.Combinatorics.SimpleGraph.AdjMatrix
import Mathlib.LinearAlgebra.Matrix.Trace
import Mathlib.Analysis.Convex.Integral
import Mathlib.Analysis.Convex.SpecificFunctions.Deriv

/-! G6-F13-B: actual proper source 2/3-walk counts and the selected
adjacency fourth/sixth moment transfer on the fixed F11 law.
Candidate until exact-head kernel acceptance. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F13B

open MeasureTheory ProbabilityTheory Set
open scoped BigOperators
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11
open Mathlab.GIO003.G6F12A Mathlab.GIO003.G6F12B Mathlab.GIO003.G6F13A

section FiniteIndicators
variable {Ω ι : Type*} [MeasurableSpace Ω] [Fintype ι]

noncomputable def eventIndicator (E : Set Ω) : Ω → ℝ :=
  E.indicator (fun _ => 1)

noncomputable def eventCount (E : ι → Set Ω) (ω : Ω) : ℝ :=
  ∑ j : ι, eventIndicator (E j) ω

noncomputable def eligibleCount (ok : ι → Prop) : ℝ := by
  classical
  exact ∑ j : ι, if ok j then (1 : ℝ) else 0

theorem event_indicator_bounds (E : Set Ω) (ω : Ω) :
    0 ≤ eventIndicator E ω ∧ eventIndicator E ω ≤ 1 := by
  classical
  by_cases h : ω ∈ E <;> simp [eventIndicator,h]

theorem event_count_bounds (E : ι → Set Ω) (ω : Ω) :
    0 ≤ eventCount E ω ∧ eventCount E ω ≤ (Fintype.card ι : ℝ) := by
  constructor
  · exact Finset.sum_nonneg (fun j _ => (event_indicator_bounds (E j) ω).1)
  · calc
      eventCount E ω ≤ ∑ _j : ι, (1 : ℝ) :=
        Finset.sum_le_sum (fun j _ => (event_indicator_bounds (E j) ω).2)
      _ = _ := by simp

theorem event_count_measurable (E : ι → Set Ω)
    (hm : ∀ j, MeasurableSet (E j)) : Measurable (eventCount E) := by
  unfold eventCount
  apply Finset.measurable_fun_sum
  intro j _
  exact measurable_const.indicator (hm j)

theorem event_count_integrable (μ : Measure Ω) [IsProbabilityMeasure μ]
    (E : ι → Set Ω) (hm : ∀ j, MeasurableSet (E j)) :
    Integrable (eventCount E) μ := by
  apply Integrable.of_bound (event_count_measurable E hm).aestronglyMeasurable
    (Fintype.card ι : ℝ)
  filter_upwards [] with ω
  rw [Real.norm_eq_abs, abs_of_nonneg (event_count_bounds E ω).1]
  exact (event_count_bounds E ω).2

theorem event_count_square_integrable (μ : Measure Ω) [IsProbabilityMeasure μ]
    (E : ι → Set Ω) (hm : ∀ j, MeasurableSet (E j)) :
    Integrable (fun ω => eventCount E ω ^ 2) μ := by
  apply Integrable.of_bound ((event_count_measurable E hm).pow_const 2).aestronglyMeasurable
    ((Fintype.card ι : ℝ)^2)
  filter_upwards [] with ω
  have hb := event_count_bounds E ω
  rw [Real.norm_eq_abs, abs_of_nonneg (sq_nonneg _)]
  exact pow_le_pow_left₀ hb.1 hb.2 2

theorem event_count_integral (μ : Measure Ω) [IsProbabilityMeasure μ]
    (E : ι → Set Ω) (hm : ∀ j, MeasurableSet (E j)) :
    (∫ ω, eventCount E ω ∂μ) = ∑ j : ι, μ.real (E j) := by
  have hi (j : ι) : Integrable (eventIndicator (E j)) μ := by
    unfold eventIndicator
    exact (integrable_const (1 : ℝ)).indicator (hm j)
  unfold eventCount
  rw [integral_finsetSum (μ := μ) (f := fun j => eventIndicator (E j))
    Finset.univ (fun j _ => hi j)]
  apply Finset.sum_congr rfl
  intro j _
  unfold eventIndicator
  rw [integral_indicator_const (1 : ℝ) (hm j)]
  simp

/-- Only individual survival probabilities are used. No joint-event
independence is assumed, even when the indexed events coincide. -/
theorem finite_survival_first (μ : Measure Ω) [IsProbabilityMeasure μ]
    (E : ι → Set Ω) (ok : ι → Prop) (q : ℝ) (hq : 0 < q)
    (hm : ∀ j, MeasurableSet (E j))
    (hp : ∀ j, ok j → 1 ≤ q * μ.real (E j)) :
    eligibleCount ok ≤ q * (∫ ω, eventCount E ω ∂μ) := by
  classical
  rw [event_count_integral μ E hm, Finset.mul_sum]
  unfold eligibleCount
  apply Finset.sum_le_sum
  intro j _
  by_cases h : ok j
  · simpa [h] using hp j h
  · simp only [if_neg h]
    exact mul_nonneg hq.le ENNReal.toReal_nonneg

theorem event_count_jensen (μ : Measure Ω) [IsProbabilityMeasure μ]
    (E : ι → Set Ω) (hm : ∀ j, MeasurableSet (E j)) :
    (∫ ω, eventCount E ω ∂μ)^2 ≤ ∫ ω, eventCount E ω ^ 2 ∂μ := by
  have hc : ConvexOn ℝ (Set.Ici (0:ℝ)) (fun t : ℝ => t^2) :=
    (strictConvexOn_pow (by decide : 2 ≤ (2:ℕ))).convexOn
  exact hc.map_integral_le (continuous_id.pow 2).continuousOn isClosed_Ici
    (ae_of_all _ (fun ω => (event_count_bounds E ω).1))
    (event_count_integrable μ E hm) (event_count_square_integrable μ E hm)

theorem finite_survival_second (μ : Measure Ω) [IsProbabilityMeasure μ]
    (E : ι → Set Ω) (ok : ι → Prop) (q : ℝ) (hq : 0 < q)
    (hm : ∀ j, MeasurableSet (E j))
    (hp : ∀ j, ok j → 1 ≤ q * μ.real (E j)) :
    eligibleCount ok ^ 2 ≤ q^2 * (∫ ω, eventCount E ω ^ 2 ∂μ) := by
  classical
  have h := finite_survival_first μ E ok q hq hm hp
  have h0 : 0 ≤ eligibleCount ok := by
    unfold eligibleCount
    exact Finset.sum_nonneg (fun j _ => by split_ifs <;> norm_num)
  have hs : eligibleCount ok ^ 2 ≤ (q * (∫ ω, eventCount E ω ∂μ))^2 := by
    exact pow_le_pow_left₀ h0 h 2
  calc
    _ ≤ _ := hs
    _ = q^2 * (∫ ω, eventCount E ω ∂μ)^2 := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_left (event_count_jensen μ E hm) (sq_nonneg q)

end FiniteIndicators

section GraphMatrix
variable {V : Type*} [Fintype V] [DecidableEq V]

/-- Matrix trace is the sum of squared entries of the half power;
this is the actual matrix trace, not an assumed spectral moment. -/
theorem symmetric_trace_even (M : Matrix V V ℝ) (hM : M.IsSymm) (n : ℕ) :
    Matrix.trace (M^(2*n)) = ∑ u : V, ∑ v : V, ((M^n) u v)^2 := by
  rw [show 2*n = n+n by omega, pow_add]
  simp only [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply]
  apply Finset.sum_congr rfl
  intro u _
  apply Finset.sum_congr rfl
  intro v _
  rw [(hM.pow n).apply u v, pow_two]

end GraphMatrix

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- Proper source walks are actual host walks with both typed
coordinate sequences injective. The owner sequence is derived. -/
def properHost (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n : ℕ} (z : Fin (n+1) → X × Y) : Prop :=
  Function.Injective (fun i => (z i).1) ∧
  Function.Injective (fun i => (z i).2) ∧
  ∀ i : Fin n, (hostGraph C f g).Adj (z i.castSucc) (z i.succ)

def pathEvent (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n : ℕ} (z : Fin (n+1) → X × Y) :
    Set (Sample (X := X) (Y := Y) C) :=
  physicalPathEvent C f g (fun i => (z i).1) (fun i => (z i).2)

theorem path_event_mem (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n : ℕ} (z : Fin (n+1) → X × Y)
    (ω : Sample (X := X) (Y := Y) C) :
    ω ∈ pathEvent C f g z ↔
      ∀ i : Fin n, (physicalGraph C f g ω).Adj (z i.castSucc) (z i.succ) := by
  rfl

theorem path_event_measurable (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n : ℕ} (z : Fin (n+1) → X × Y)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    MeasurableSet (pathEvent C f g z) :=
  physical_path_event_measurable C f g _ _ hf hg

noncomputable def pathPenalty (K n : ℕ) : ℝ :=
  (4 * ((K : ℝ)+1))^n

theorem path_penalty_pos (K n : ℕ) : 0 < pathPenalty K n := by
  unfold pathPenalty
  positivity

theorem path_penalty_two (K : ℕ) : pathPenalty K 2 = 16*((K:ℝ)+1)^2 := by
  unfold pathPenalty
  ring

theorem path_penalty_three (K : ℕ) : pathPenalty K 3 = 64*((K:ℝ)+1)^3 := by
  unfold pathPenalty
  ring

/-- Derive the F11 bound for an actual host walk with no assumed
owner list: select its genuine witnesses from host adjacency. -/
theorem proper_host_path_probability (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n K : ℕ} (z : Fin (n+1) → X × Y)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hK : ∀ a : Owner C, degreeN (ownerGraph C f g) a ≤ K)
    (hz : properHost C f g z) :
    1 ≤ pathPenalty K n * (selectorLaw C).real (pathEvent C f g z) := by
  classical
  haveI := selector_probability (X := X) (Y := Y) C
  obtain ⟨hx,hy,hw⟩ := hz
  have hown (i : Fin n) : ∃ a : Owner C,
      labelsMatch C f g a (z i.castSucc) (z i.succ) := (hw i).2.2
  choose o ho using hown
  have hp := physical_path_probability C f g (fun i => (z i).1) (fun i => (z i).2)
    o hx hy hfi hgi (fun i => (ho i).1) (fun i => (ho i).2) hK
  change _ ≤ selectorLaw C (pathEvent C f g z) at hp
  have hr := ENNReal.toReal_mono (measure_ne_top (selectorLaw C) (pathEvent C f g z)) hp
  simp only [ENNReal.toReal_mul, ENNReal.toReal_pow] at hr
  have hk : (0 : ℝ) ≤ (1 / ((K:ℝ)+1))^n := by positivity
  have hh : (0 : ℝ) ≤ 1/2 := by norm_num
  rw [ENNReal.toReal_ofReal hk] at hr
  unfold half at hr
  rw [ENNReal.toReal_ofReal hh] at hr
  change _ ≤ (selectorLaw C).real (pathEvent C f g z) at hr
  have heq : pathPenalty K n * ((1/((K:ℝ)+1))^n *
      ((1/2:ℝ)^n * (1/2:ℝ)^n)) = 1 := by
    unfold pathPenalty
    rw [← mul_pow, ← mul_pow, ← mul_pow]
    have hbase : (4 * ((K:ℝ)+1)) * ((1/((K:ℝ)+1)) * ((1/2)*(1/2))) = 1 := by
      have hd : (0:ℝ) < (K:ℝ)+1 := by positivity
      field_simp [ne_of_gt hd] <;> ring
    rw [hbase, one_pow]
  calc
    1 = pathPenalty K n * ((1/((K:ℝ)+1))^n *
        ((1/2:ℝ)^n * (1/2:ℝ)^n)) := heq.symm
    _ ≤ _ := mul_le_mul_of_nonneg_left hr (path_penalty_pos K n).le

def seq2 (u a v : X × Y) : Fin 3 → X × Y := ![u,a,v]
def seq3 (u v : X × Y) (ab : (X × Y) × (X × Y)) : Fin 4 → X × Y :=
  ![u,ab.1,ab.2,v]

noncomputable def sampledAdj (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    Matrix (X × Y) (X × Y) ℝ := by
  classical
  exact (physicalGraph C f g ω).adjMatrix ℝ

theorem sampled_adj_apply (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (u v : X × Y) :
    sampledAdj C f g ω u v =
      @ite ℝ ((physicalGraph C f g ω).Adj u v) (Classical.propDecidable _) 1 0 := by
  classical
  unfold sampledAdj
  rfl

theorem sampled_adj_symm (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    (sampledAdj C f g ω).IsSymm := by
  classical
  unfold sampledAdj
  exact SimpleGraph.isSymm_adjMatrix _

theorem path2_indicator_product (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (u a v : X × Y) :
    eventIndicator (pathEvent C f g (seq2 u a v)) ω =
      sampledAdj C f g ω u a * sampledAdj C f g ω a v := by
  classical
  have he : ω ∈ pathEvent C f g (seq2 u a v) ↔
      (physicalGraph C f g ω).Adj u a ∧ (physicalGraph C f g ω).Adj a v := by
    rw [path_event_mem]
    simp [Fin.forall_fin_succ,seq2]
  by_cases h0 : (physicalGraph C f g ω).Adj u a <;>
    by_cases h1 : (physicalGraph C f g ω).Adj a v <;>
    simp [eventIndicator,he,sampled_adj_apply,h0,h1]

theorem path3_indicator_product (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (u v : X × Y)
    (ab : (X × Y) × (X × Y)) :
    eventIndicator (pathEvent C f g (seq3 u v ab)) ω =
      (sampledAdj C f g ω u ab.1 * sampledAdj C f g ω ab.1 ab.2) *
        sampledAdj C f g ω ab.2 v := by
  classical
  have he : ω ∈ pathEvent C f g (seq3 u v ab) ↔
      (physicalGraph C f g ω).Adj u ab.1 ∧
      (physicalGraph C f g ω).Adj ab.1 ab.2 ∧
      (physicalGraph C f g ω).Adj ab.2 v := by
    rw [path_event_mem]
    simp [Fin.forall_fin_succ,seq3]
  by_cases h0 : (physicalGraph C f g ω).Adj u ab.1 <;>
    by_cases h1 : (physicalGraph C f g ω).Adj ab.1 ab.2 <;>
    by_cases h2 : (physicalGraph C f g ω).Adj ab.2 v <;>
    simp [eventIndicator,he,sampled_adj_apply,h0,h1,h2]

theorem path2_count_matrix (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (u v : X × Y) :
    eventCount (fun a : X × Y => pathEvent C f g (seq2 u a v)) ω =
      (sampledAdj C f g ω ^ 2) u v := by
  simp only [eventCount,path2_indicator_product,pow_two,Matrix.mul_apply]

theorem path3_count_matrix (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) (u v : X × Y) :
    eventCount (fun ab : (X × Y) × (X × Y) => pathEvent C f g (seq3 u v ab)) ω =
      (sampledAdj C f g ω ^ 3) u v := by
  -- Expand only the matrix power, not the dependent Fin length of seq3.
  have hpow : sampledAdj C f g ω ^ 3 =
      (sampledAdj C f g ω * sampledAdj C f g ω) * sampledAdj C f g ω := by
    rw [show (3:ℕ) = 2+1 by decide, pow_succ, pow_two]
  -- Expand the product of two PHYSICAL vertices exactly once.
  -- Each physical vertex itself is a product X × Y; a global simp
  -- with sum_prod_type also expands those inner vertex indices.
  calc
    _ = ∑ b : X × Y, ∑ a : X × Y,
        (sampledAdj C f g ω u a * sampledAdj C f g ω a b) *
          sampledAdj C f g ω b v := by
      unfold eventCount
      simp only [path3_indicator_product]
      exact Fintype.sum_prod_type_right' (fun a b : X × Y =>
        (sampledAdj C f g ω u a * sampledAdj C f g ω a b) *
          sampledAdj C f g ω b v)
    _ = _ := by
      rw [hpow]
      simp only [Matrix.mul_apply, Finset.sum_mul]

/-- General finite endpoint-family transfer, with explicit event
count identity. The two concrete families below discharge it. -/
theorem endpoint_moment_transfer {ι : Type*} [Fintype ι]
    (C : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (n K : ℕ) (z : (X × Y) → (X × Y) → ι → Fin (n+1) → X × Y)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hK : ∀ a : Owner C, degreeN (ownerGraph C f g) a ≤ K)
    (hmat : ∀ ω u v, eventCount (fun j => pathEvent C f g (z u v j)) ω =
      (sampledAdj C f g ω ^ n) u v) :
    (∑ u : X × Y, ∑ v : X × Y,
      (eligibleCount (fun j => properHost C f g (z u v j)))^2) ≤
      pathPenalty K n ^ 2 *
        (∫ ω, Matrix.trace (sampledAdj C f g ω ^ (2*n)) ∂selectorLaw C) := by
  classical
  haveI := selector_probability (X := X) (Y := Y) C
  let E := fun u v j => pathEvent C f g (z u v j)
  have hm (u v : X × Y) (j : ι) : MeasurableSet (E u v j) :=
    path_event_measurable C f g _ hf hg
  have hi (u v : X × Y) : Integrable
      (fun ω => eventCount (E u v) ω ^ 2) (selectorLaw C) :=
    event_count_square_integrable _ _ (hm u v)
  have htrace (ω : Sample (X := X) (Y := Y) C) :
      Matrix.trace (sampledAdj C f g ω ^ (2*n)) =
        ∑ u : X × Y, ∑ v : X × Y, eventCount (E u v) ω ^ 2 := by
    rw [symmetric_trace_even _ (sampled_adj_symm C f g ω) n]
    apply Finset.sum_congr rfl
    intro u _
    apply Finset.sum_congr rfl
    intro v _
    exact congrArg (fun t : ℝ => t^2) (hmat ω u v).symm
  have hsum (u : X × Y) : Integrable
      (fun ω => ∑ v : X × Y, eventCount (E u v) ω ^ 2) (selectorLaw C) :=
    integrable_finsetSum _ (fun v _ => hi u v)
  have hInt : (∫ ω, Matrix.trace (sampledAdj C f g ω ^ (2*n)) ∂selectorLaw C) =
      ∑ u : X × Y, ∑ v : X × Y, ∫ ω, eventCount (E u v) ω ^ 2 ∂selectorLaw C := by
    calc
      _ = ∫ ω, ∑ u : X × Y, ∑ v : X × Y,
          eventCount (E u v) ω ^ 2 ∂selectorLaw C :=
        integral_congr_ae (ae_of_all _ htrace)
      _ = ∑ u : X × Y, ∫ ω, ∑ v : X × Y,
          eventCount (E u v) ω ^ 2 ∂selectorLaw C :=
        integral_finsetSum _ (fun u _ => hsum u)
      _ = _ := by
        apply Finset.sum_congr rfl
        intro u _
        exact integral_finsetSum _ (fun v _ => hi u v)
  rw [hInt, Finset.mul_sum]
  apply Finset.sum_le_sum
  intro u _
  rw [Finset.mul_sum]
  apply Finset.sum_le_sum
  intro v _
  exact finite_survival_second (selectorLaw C) (E u v)
    (fun j => properHost C f g (z u v j)) (pathPenalty K n)
    (path_penalty_pos K n) (hm u v)
    (fun j hj => proper_host_path_probability C f g (z u v j) hfi hgi hK hj)

/-- Actual ordered proper 2-walk endpoint matrix, squared Frobenius
sum bounded by the actual expected fourth trace. -/
theorem proper_two_walk_moment (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (K : ℕ)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hK : ∀ a : Owner C, degreeN (ownerGraph C f g) a ≤ K) :
    (∑ u : X × Y, ∑ v : X × Y,
      (eligibleCount (fun a : X × Y => properHost C f g (seq2 u a v)))^2) ≤
      (16*((K:ℝ)+1)^2)^2 *
        (∫ ω, Matrix.trace (sampledAdj C f g ω ^ 4) ∂selectorLaw C) := by
  simpa [path_penalty_two] using
    endpoint_moment_transfer C f g 2 K (fun u v a => seq2 u a v)
      hf hg hfi hgi hK (path2_count_matrix C f g)

/-- Actual ordered proper 3-walk endpoint matrix, squared Frobenius
sum bounded by the actual expected sixth trace. -/
theorem proper_three_walk_moment (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (K : ℕ)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hK : ∀ a : Owner C, degreeN (ownerGraph C f g) a ≤ K) :
    (∑ u : X × Y, ∑ v : X × Y,
      (eligibleCount (fun ab : (X × Y) × (X × Y) =>
        properHost C f g (seq3 u v ab)))^2) ≤
      (64*((K:ℝ)+1)^3)^2 *
        (∫ ω, Matrix.trace (sampledAdj C f g ω ^ 6) ∂selectorLaw C) := by
  simpa [path_penalty_three] using
    endpoint_moment_transfer C f g 3 K seq3 hf hg hfi hgi hK
      (path3_count_matrix C f g)

end Source

#print axioms event_indicator_bounds
#print axioms event_count_bounds
#print axioms event_count_measurable
#print axioms event_count_integrable
#print axioms event_count_square_integrable
#print axioms event_count_integral
#print axioms finite_survival_first
#print axioms event_count_jensen
#print axioms finite_survival_second
#print axioms symmetric_trace_even
#print axioms path_event_mem
#print axioms path_event_measurable
#print axioms path_penalty_pos
#print axioms path_penalty_two
#print axioms path_penalty_three
#print axioms proper_host_path_probability
#print axioms sampled_adj_apply
#print axioms sampled_adj_symm
#print axioms path2_indicator_product
#print axioms path3_indicator_product
#print axioms path2_count_matrix
#print axioms path3_count_matrix
#print axioms endpoint_moment_transfer
#print axioms proper_two_walk_moment
#print axioms proper_three_walk_moment

end Mathlab.GIO003.G6F13B
