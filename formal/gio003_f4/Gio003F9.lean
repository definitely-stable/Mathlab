import Gio003F5
import Gio003F6
import Gio003F7
import Gio003F8

/-! G6-F9 candidate: the joint graph local-minimum event on one split
array of all original vertices. Direct cylinder fibers avoid having
to choose measurable maximizers. No winner-event independence. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F9

open MeasureTheory ProbabilityTheory Set
open scoped BigOperators
open Mathlab.GIO003.G6F8

section Relation
variable {ι κ : Type*} [Fintype ι] [Fintype κ]
variable (adj : κ → ι → Prop) [∀ j i, Decidable (adj j i)]

/-- One coordinate per original target and per original external owner. -/
def jointEvent : Set ((ι → ℝ) × (κ → ℝ)) :=
  {ω | ∀ j i, adj j i → ω.1 i < ω.2 j}

def allowed (t : ι → ℝ) (j : κ) : Set ℝ :=
  {u | ∀ i, adj j i → t i < u}

theorem joint_event_measurable : MeasurableSet (jointEvent adj) := by
  classical
  have heq : jointEvent adj =
      ⋂ j : κ, ⋂ i : ι, if adj j i then
        {ω : (ι → ℝ) × (κ → ℝ) | ω.1 i < ω.2 j} else Set.univ := by
    ext ω
    simp only [jointEvent, Set.mem_setOf_eq, Set.mem_iInter]
    constructor
    · intro h j i
      by_cases ha : adj j i
      · simpa [ha] using h j i ha
      · simp [ha]
    · intro h j i ha
      simpa [ha] using h j i
  rw [heq]
  apply MeasurableSet.iInter
  intro j
  apply MeasurableSet.iInter
  intro i
  split_ifs
  · exact measurableSet_lt ((measurable_pi_apply i).comp measurable_fst)
      ((measurable_pi_apply j).comp measurable_snd)
  · exact MeasurableSet.univ

theorem joint_event_fiber (t : ι → ℝ) :
    Prod.mk t ⁻¹' jointEvent adj = Set.univ.pi (allowed adj t) := by
  ext u
  simp [jointEvent, allowed, Set.mem_pi]

theorem joint_event_probability :
    splitGlobalLaw ι κ (jointEvent adj) =
      ∫⁻ t : ι → ℝ, (∏ j : κ, uniformPriority (allowed adj t j))
        ∂targetLaw ι := by
  haveI : IsProbabilityMeasure (competitorLaw κ) := by
    change IsProbabilityMeasure (Measure.pi (fun _ : κ => uniformPriority))
    infer_instance
  change (targetLaw ι).prod (competitorLaw κ) (jointEvent adj) = _
  rw [Measure.prod_apply (joint_event_measurable adj)]
  congr 1
  funext t
  rw [joint_event_fiber adj t]
  exact Measure.pi_pi (fun _ : κ => uniformPriority) (allowed adj t)

/-- For a fixed target sample, a shared competitor uses exactly one
coordinate. Non-neighbor competitors have an unconstrained fiber. -/
theorem one_competitor_lower (t : ι → ℝ) (j : κ)
    (ht0 : ∀ i, 0 ≤ t i) (ht1 : ∀ i, t i ≤ 1) :
    ENNReal.ofReal (∏ i : ι, if adj j i then 1 - t i else 1) ≤
      uniformPriority (allowed adj t j) := by
  classical
  by_cases hn : (Finset.univ.filter (fun i : ι => adj j i)).Nonempty
  · obtain ⟨i, hi, hmax⟩ := Finset.exists_max_image
      (Finset.univ.filter (fun i : ι => adj j i)) t hn
    have ha : adj j i := (Finset.mem_filter.mp hi).2
    have heq : allowed adj t j = Set.Ioi (t i) := by
      ext u
      constructor
      · intro h
        exact h i ha
      · intro h k hk
        exact lt_of_le_of_lt (hmax k (Finset.mem_filter.mpr
          ⟨Finset.mem_univ _, hk⟩)) h
    rw [heq, exact_uniform_competitor_tail _ (ht0 i) (ht1 i)]
    apply ENNReal.ofReal_le_ofReal
    have hp := Mathlab.GIO003.G6F5.product_bounded_by_any_factor
      (Finset.univ : Finset ι) (fun k => if adj j k then 1 - t k else 1)
      (by
        intro k _
        split_ifs
        · exact sub_nonneg.mpr (ht1 k)
        · norm_num)
      (by
        intro k _
        split_ifs
        · linarith [ht0 k]
        · norm_num)
      i (Finset.mem_univ i)
    simpa [ha] using hp
  · have hnone : ∀ i : ι, ¬ adj j i := by
      intro i ha
      exact hn ⟨i, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ha⟩⟩
    have heq : allowed adj t j = Set.univ := by
      ext u
      simp [allowed, hnone]
    simp [heq, hnone]

def externalDegree (i : ι) : ℕ :=
  (Finset.univ.filter (fun j : κ => adj j i)).card

noncomputable def lowerProduct (t : ι → ℝ) : ℝ :=
  ∏ i : ι, (1 - t i) ^ (externalDegree adj i)

theorem conditional_degree_lower (t : ι → ℝ)
    (ht0 : ∀ i, 0 ≤ t i) (ht1 : ∀ i, t i ≤ 1) :
    ENNReal.ofReal (lowerProduct adj t) ≤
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
  apply Finset.prod_le_prod'
  intro j _
  exact one_competitor_lower adj t j ht0 ht1

theorem target_cube_ae :
    ∀ᵐ t : ι → ℝ ∂targetLaw ι, ∀ i, t i ∈ Set.Ioc (0 : ℝ) 1 := by
  haveI : IsProbabilityMeasure (targetLaw ι) := by
    change IsProbabilityMeasure (Measure.pi (fun _ : ι => uniformPriority))
    infer_instance
  let cube : Set (ι → ℝ) := Set.univ.pi (fun _ : ι => Set.Ioc (0 : ℝ) 1)
  have heq : cube = ⋂ i : ι, {t : ι → ℝ | t i ∈ Set.Ioc (0 : ℝ) 1} := by
    ext t
    simp [cube, Set.mem_pi]
  have hm : MeasurableSet cube := by
    rw [heq]
    apply MeasurableSet.iInter
    intro i
    exact measurableSet_Ioc.preimage (measurable_pi_apply i)
  have hmass : targetLaw ι cube = 1 := by
    change Measure.pi (fun _ : ι => uniformPriority)
      (Set.univ.pi (fun _ : ι => Set.Ioc (0 : ℝ) 1)) = 1
    rw [Measure.pi_pi]
    simp [uniformPriority, Measure.restrict_apply, Real.volume_Ioc]
  have hae : cube ∈ ae (targetLaw ι) :=
    (mem_ae_iff_prob_eq_one hm).2 hmass
  filter_upwards [hae] with t ht
  simpa [cube, Set.mem_pi] using ht

theorem integrated_degree_lower :
    ENNReal.ofReal (∏ i : ι, (1 / ((externalDegree adj i : ℝ) + 1))) ≤
      splitGlobalLaw ι κ (jointEvent adj) := by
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
    change (∫ t, lowerProduct adj t ∂Mathlab.GIO003.G6F7.globalOwnerPriorities ι) = _
    exact Mathlab.GIO003.G6F7.global_actual_joint_target_power_expectation
      (externalDegree adj)
  rw [← hmoment, ofReal_integral_eq_lintegral_ofReal hi hnon, joint_event_probability adj]
  apply lintegral_mono_ae
  filter_upwards [hcube] with t ht
  exact conditional_degree_lower adj t (fun i => (ht i).1.le) (fun i => (ht i).2)

end Relation

section Graph
variable {V : Type*} [Fintype V] [DecidableEq V]
variable (G : SimpleGraph V) [DecidableRel G.Adj] (S : Finset V)

abbrev Outside := {v : V // v ∉ S}

def crossAdj (j : Outside S) (i : S) : Prop := G.Adj i.val j.val
instance : ∀ j i, Decidable (crossAdj G S j i) := fun j i =>
  inferInstanceAs (Decidable (G.Adj i.val j.val))

/-- The actual independent-set premise forbids every internal edge. -/
def IndependentTargets : Prop := ∀ v ∈ S, ∀ w ∈ S, ¬ G.Adj v w

/-- Assemble the two arrays into priorities on ALL original vertices. -/
def assemble (ω : (S → ℝ) × (Outside S → ℝ)) (v : V) : ℝ :=
  if h : v ∈ S then ω.1 ⟨v,h⟩ else ω.2 ⟨v,h⟩

def graphMinEvent : Set ((S → ℝ) × (Outside S → ℝ)) :=
  {ω | ∀ v ∈ S, ∀ w, G.Adj v w → assemble S ω v < assemble S ω w}

theorem graph_event_eq (hind : IndependentTargets G S) :
    graphMinEvent G S = jointEvent (crossAdj G S) := by
  ext ω
  constructor
  · intro h j i ha
    have hh := h i.val i.property j.val ha
    simpa [assemble, i.property, j.property] using hh
  · intro h v hv w hadj
    have hw : w ∉ S := fun hmem => hind v hv w hmem hadj
    have hh := h ⟨w, hw⟩ ⟨v, hv⟩ hadj
    simpa [assemble, hv, hw] using hh

theorem external_degree_eq_graph_degree (hind : IndependentTargets G S) (i : S) :
    externalDegree (crossAdj G S) i = G.degree i.val := by
  classical
  unfold externalDegree
  rw [← G.card_neighborFinset_eq_degree]
  apply Finset.card_bij (fun j _ => j.val)
  · intro j hj
    exact (G.mem_neighborFinset i.val j.val).mpr ((Finset.mem_filter.mp hj).2)
  · intro j hj k hk heq
    exact Subtype.ext heq
  · intro w hw
    have ha : G.Adj i.val w := (G.mem_neighborFinset i.val w).mp hw
    have hn : w ∉ S := fun hm => hind i.val i.property w hm ha
    exact ⟨⟨w, hn⟩, Finset.mem_filter.mpr ⟨Finset.mem_univ _, ha⟩, rfl⟩

/-- Candidate end-to-end graph theorem on the actual split iid law
over all original vertices; no arbitrary threshold or degree hypotheses. -/
theorem simultaneous_graph_local_minima (hind : IndependentTargets G S) :
    ENNReal.ofReal (∏ i : S, (1 / ((G.degree i.val : ℝ) + 1))) ≤
      splitGlobalLaw S (Outside S) (graphMinEvent G S) := by
  rw [graph_event_eq G S hind]
  have h := integrated_degree_lower (crossAdj G S)
  simpa only [external_degree_eq_graph_degree G S hind] using h

end Graph

#print axioms joint_event_measurable
#print axioms joint_event_fiber
#print axioms joint_event_probability
#print axioms one_competitor_lower
#print axioms conditional_degree_lower
#print axioms target_cube_ae
#print axioms integrated_degree_lower
#print axioms graph_event_eq
#print axioms external_degree_eq_graph_degree
#print axioms simultaneous_graph_local_minima

end Mathlab.GIO003.G6F9
