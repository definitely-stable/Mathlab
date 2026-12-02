import Gio003F11

/-! G6-F12-A: exact singleton local-minimum and selected-owner
marginals on the SAME global selector law. Candidate until kernel CI.
No assumption of independent owner winner events. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F12A

open MeasureTheory ProbabilityTheory Set
open scoped BigOperators
open Mathlab.GIO003.G6F7 Mathlab.GIO003.G6F8
open Mathlab.GIO003.G6F9 Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11

section Relation
variable {ι κ : Type*} [Fintype ι] [Fintype κ] [Subsingleton ι]
variable (adj : κ → ι → Prop) [∀ j i, Decidable (adj j i)]

/-- With at most one target there can be no shared-target loss:
each external competitor has either one threshold or none. -/
theorem singleton_competitor_exact (t : ι → ℝ) (j : κ)
    (ht0 : ∀ i, 0 ≤ t i) (ht1 : ∀ i, t i ≤ 1) :
    ENNReal.ofReal (∏ i : ι, if adj j i then 1 - t i else 1) =
      uniformPriority (allowed adj t j) := by
  classical
  by_cases hn : ∃ i : ι, adj j i
  · obtain ⟨i, ha⟩ := hn
    have heq : allowed adj t j = Set.Ioi (t i) := by
      ext u
      constructor
      · intro h
        exact h i ha
      · intro h k hk
        have hki : k = i := Subsingleton.elim _ _
        subst k
        exact h
    rw [heq, exact_uniform_competitor_tail _ (ht0 i) (ht1 i)]
    have hp : (∏ k : ι, if adj j k then 1 - t k else 1) = 1 - t i := by
      rw [Finset.prod_eq_single i]
      · simp [ha]
      · intro k _ hki
        exact (hki (Subsingleton.elim _ _)).elim
      · intro hi
        exact (hi (Finset.mem_univ _)).elim
    rw [hp]
  · have hnone : ∀ i : ι, ¬ adj j i := fun i hi => hn ⟨i, hi⟩
    have heq : allowed adj t j = Set.univ := by
      ext u
      simp [allowed, hnone]
    simp [heq, hnone]

theorem singleton_conditional_exact (t : ι → ℝ)
    (ht0 : ∀ i, 0 ≤ t i) (ht1 : ∀ i, t i ≤ 1) :
    ENNReal.ofReal (lowerProduct adj t) =
      ∏ j : κ, uniformPriority (allowed adj t j) := by
  classical
  have hprod := Mathlab.GIO003.G6F6.global_competitor_product_eq_neighbor_degree
    (Finset.univ : Finset ι) (Finset.univ : Finset κ) adj t
  unfold lowerProduct externalDegree
  rw [← hprod]
  rw [ENNReal.ofReal_prod_of_nonneg (by
    intro j _
    apply Finset.prod_nonneg
    intro i _
    split_ifs
    · exact sub_nonneg.mpr (ht1 i)
    · norm_num)]
  apply Finset.prod_congr rfl
  intro j _
  exact singleton_competitor_exact adj t j ht0 ht1

/-- Genuine equality in F9's Tonelli proof, including an empty target type. -/
theorem singleton_integrated_exact :
    splitGlobalLaw ι κ (jointEvent adj) =
      ENNReal.ofReal (∏ i : ι, (1 / ((externalDegree adj i : ℝ) + 1))) := by
  classical
  haveI : IsProbabilityMeasure (targetLaw ι) := by
    change IsProbabilityMeasure (Measure.pi (fun _ : ι => uniformPriority))
    infer_instance
  have hcube := target_cube_ae (ι := ι)
  have hnon : 0 ≤ᵐ[targetLaw ι] lowerProduct adj := by
    filter_upwards [hcube] with t ht
    unfold lowerProduct
    exact Finset.prod_nonneg (fun i _ => pow_nonneg (sub_nonneg.mpr (ht i).2) _)
  have hb : ∀ᵐ t ∂targetLaw ι, ‖lowerProduct adj t‖ ≤ (1 : ℝ) := by
    filter_upwards [hcube, hnon] with t ht hn
    rw [Real.norm_eq_abs, abs_of_nonneg hn]
    unfold lowerProduct
    apply Finset.prod_le_one₀
    · intro i _
      exact pow_nonneg (sub_nonneg.mpr (ht i).2) _
    · intro i _
      exact pow_le_one₀ (sub_nonneg.mpr (ht i).2) (by linarith [(ht i).1])
  have hm : Measurable (lowerProduct adj) := by
    unfold lowerProduct
    fun_prop
  have hi : Integrable (lowerProduct adj) (targetLaw ι) :=
    Integrable.of_bound hm.aestronglyMeasurable 1 hb
  have hmoment : (∫ t, lowerProduct adj t ∂targetLaw ι) =
      ∏ i : ι, (1 / ((externalDegree adj i : ℝ) + 1)) := by
    change (∫ t, lowerProduct adj t ∂globalOwnerPriorities ι) = _
    exact global_actual_joint_target_power_expectation (externalDegree adj)
  rw [← hmoment, ofReal_integral_eq_lintegral_ofReal hi hnon,
    joint_event_probability adj]
  apply lintegral_congr_ae
  filter_upwards [hcube] with t ht
  exact (singleton_conditional_exact adj t (fun i => (ht i).1.le)
    (fun i => (ht i).2)).symm

end Relation

section Graph
variable {V : Type*} [Fintype V] [DecidableEq V]
variable (G : SimpleGraph V) [DecidableRel G.Adj]

def minimumEvent (v : V) : Set (V → ℝ) :=
  {u | ∀ w, G.Adj v w → u v < u w}

theorem singleton_independent (v : V) :
    IndependentTargets G ({v} : Finset V) := by
  intro a ha b hb
  have hav : a = v := Finset.mem_singleton.mp ha
  have hbv : b = v := Finset.mem_singleton.mp hb
  subst a
  subst b
  intro h
  exact (G.ne_of_adj h) rfl

theorem singleton_event_eq (v : V) :
    globalMinEvent G ({v} : Finset V) = minimumEvent G v := by
  ext u
  constructor
  · intro h
    exact h v (Finset.mem_singleton.mpr rfl)
  · intro h a ha
    have hav : a = v := Finset.mem_singleton.mp ha
    subst a
    exact h

theorem minimum_event_measurable (v : V) :
    MeasurableSet (minimumEvent G v) := by
  have heq : minimumEvent G v =
      ⋂ w : V, if G.Adj v w then {u : V → ℝ | u v < u w}
        else Set.univ := by
    ext u
    simp only [minimumEvent, Set.mem_setOf_eq, Set.mem_iInter]
    constructor
    · intro h w
      by_cases hw : G.Adj v w
      · simpa [hw] using h w hw
      · simp [hw]
    · intro h w hw
      simpa [hw] using h w
  rw [heq]
  apply MeasurableSet.iInter
  intro w
  split_ifs
  · exact measurableSet_lt (measurable_pi_apply v) (measurable_pi_apply w)
  · exact MeasurableSet.univ

/-- Exact probability on the original unsplit iid owner array. -/
theorem global_minimum_exact (v : V) :
    globalOwnerPriorities V (minimumEvent G v) =
      ENNReal.ofReal (1 / ((G.degree v : ℝ) + 1)) := by
  classical
  let S : Finset V := {v}
  have hv (i : S) : i.val = v := Finset.mem_singleton.mp i.property
  haveI : Subsingleton (↥S) := ⟨fun a b =>
    Subtype.ext ((hv a).trans (hv b).symm)⟩
  have hind : IndependentTargets G S := singleton_independent G v
  have h := singleton_integrated_exact (crossAdj G S)
  rw [← graph_event_eq G S hind, ← graph_probability_same_global G S hind] at h
  simp only [external_degree_eq_graph_degree G S hind] at h
  have hc : S.card = 1 := by simp [S]
  have hprod : (∏ i : S, (1 / ((G.degree i.val : ℝ) + 1))) =
      1 / ((G.degree v : ℝ) + 1) := by
    calc
      _ = ∏ _i : S, (1 / ((G.degree v : ℝ) + 1)) := by
        apply Finset.prod_congr rfl
        intro i _
        exact congrArg (fun w : V => (1 / ((G.degree w : ℝ) + 1))) (hv i)
      _ = _ := by simp [hc]
  rw [hprod] at h
  change globalOwnerPriorities V (globalMinEvent G ({v} : Finset V)) = _ at h
  rw [singleton_event_eq] at h
  exact h

end Graph

section Pair
variable {A : Type*} [Fintype A] [DecidableEq A]

def pairCutEvent (s : Finset A) : Set (A → ℝ) :=
  {u | pairCrosses u s}

def pairSequence (a b : A) : Fin 2 → A := ![a,b]

theorem pair_sequence_injective (a b : A) (hab : a ≠ b) :
    Function.Injective (pairSequence a b) := by
  intro i j h
  fin_cases i <;> fin_cases j <;> simp_all [pairSequence]

theorem pair_cut_event_eq (a b : A) :
    pairCutEvent ({a,b} : Finset A) = cutEvent (pairSequence a b) := by
  ext u
  change pairCrosses u {a,b} ↔ _
  rw [pair_crosses_iff]
  constructor
  · intro h i
    fin_cases i
    simpa [pairSequence] using h
  · intro h
    have hh := h (0 : Fin 1)
    simpa [pairSequence] using hh

theorem pair_cut_measurable (s : Finset A) (hs : s.card = 2) :
    MeasurableSet (pairCutEvent s) := by
  obtain ⟨a,b,hab,rfl⟩ := Finset.card_eq_two.mp hs
  rw [pair_cut_event_eq]
  exact cut_event_measurable (pairSequence a b)

theorem pair_cut_exact (s : Finset A) (hs : s.card = 2) :
    globalOwnerPriorities A (pairCutEvent s) = half := by
  obtain ⟨a,b,hab,rfl⟩ := Finset.card_eq_two.mp hs
  rw [pair_cut_event_eq, cut_event_probability _ (pair_sequence_injective a b hab)]
  simp

end Pair

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

def selectedEvent (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (a : Owner C) :
    Set ((Owner C → ℝ) × ((X → ℝ) × (Y → ℝ))) :=
  {ω | ownerSelected C f g ω a}

theorem selected_event_product (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (a : Owner C) :
    selectedEvent C f g a =
      minimumEvent (ownerGraph C f g) a ×ˢ
        (pairCutEvent (f a.val.1) ×ˢ pairCutEvent (g a.val.2)) := by
  rfl

theorem selected_event_measurable (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (a : Owner C)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : (f a.val.1).card = 2) (hg : (g a.val.2).card = 2) :
    MeasurableSet (selectedEvent C f g a) := by
  rw [selected_event_product]
  exact (minimum_event_measurable (ownerGraph C f g) a).prod
    ((pair_cut_measurable _ hf).prod (pair_cut_measurable _ hg))

/-- Exact owner marginal, including the two independent typed cuts.
The same selectorLaw applies to every a, not separately resampled. -/
theorem selected_owner_probability_factor (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (a : Owner C)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : (f a.val.1).card = 2) (hg : (g a.val.2).card = 2) :
    selectorLaw C (selectedEvent C f g a) =
      ENNReal.ofReal (1 / (((ownerGraph C f g).degree a : ℝ) + 1)) *
        (half * half) := by
  haveI := global_law_is_probability (Owner C)
  haveI := global_law_is_probability X
  haveI := global_law_is_probability Y
  rw [selected_event_product]
  unfold selectorLaw
  rw [Measure.prod_prod, Measure.prod_prod,
    global_minimum_exact, pair_cut_exact _ hf, pair_cut_exact _ hg]

theorem selected_owner_probability_exact (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (a : Owner C)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : (f a.val.1).card = 2) (hg : (g a.val.2).card = 2) :
    selectorLaw C (selectedEvent C f g a) =
      ENNReal.ofReal (1 / (4 * (((ownerGraph C f g).degree a : ℝ) + 1))) := by
  rw [selected_owner_probability_factor C f g a hf hg]
  unfold half
  rw [← ENNReal.ofReal_mul (by norm_num : (0 : ℝ) ≤ 1 / 2),
    ← ENNReal.ofReal_mul (by positivity)]
  congr 1
  have hd : (0 : ℝ) < ((ownerGraph C f g).degree a : ℝ) + 1 := by
    positivity
  field_simp [ne_of_gt hd] <;> ring

end Source

#print axioms singleton_competitor_exact
#print axioms singleton_conditional_exact
#print axioms singleton_integrated_exact
#print axioms singleton_independent
#print axioms singleton_event_eq
#print axioms minimum_event_measurable
#print axioms global_minimum_exact
#print axioms pair_sequence_injective
#print axioms pair_cut_event_eq
#print axioms pair_cut_measurable
#print axioms pair_cut_exact
#print axioms selected_event_product
#print axioms selected_event_measurable
#print axioms selected_owner_probability_factor
#print axioms selected_owner_probability_exact

end Mathlab.GIO003.G6F12A
