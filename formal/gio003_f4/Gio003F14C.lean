import Gio003F14B

/-! G6-F14-C: the actual FULL source sixsets bound the expected
selected cycle count on the fixed global selector law. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F14C

open MeasureTheory ProbabilityTheory Set
open scoped BigOperators
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13B Mathlab.GIO003.G6F13C1
open Mathlab.GIO003.G6F13C1B Mathlab.GIO003.G6F13C2
open Mathlab.GIO003.G6F14A Mathlab.GIO003.G6F14B

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- Index by the literal FULL sixsets, not rooted physical embeddings. -/
abbrev SourceIndex (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) := ↥(sourceSixsets A f g)

theorem source_witness (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : SourceIndex A f g) :
    ∃ (z : Fin 6 → X × Y) (o : Fin 6 → P × L),
      properLabels f g z o ∧ flagsOf o = S.val :=
  ((mem_source_sixsets A f g S.val).mp S.property).2

/-- Fixed before sampling, with no arbitrary witness for an invalid S. -/
noncomputable def sourceRepresentative (A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (S : SourceIndex A f g) :
    Fin 6 → X × Y :=
  Classical.choose (source_witness A f g S)

theorem representative_spec (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : SourceIndex A f g) :
    ∃ o : Fin 6 → P × L,
      properLabels f g (sourceRepresentative A f g S) o ∧ flagsOf o = S.val :=
  Classical.choose_spec (source_witness A f g S)

theorem representative_proper (A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : SourceIndex A f g) :
    Function.Injective (fun i => (sourceRepresentative A f g S i).1) ∧
      Function.Injective (fun i => (sourceRepresentative A f g S i).2) := by
  obtain ⟨o,h,_⟩ := representative_spec A f g S
  exact ⟨h.1,h.2.1⟩

/-- Any selected witness with the same original sixset has exactly
the fixed representative's orbit, pointwise and across samples. -/
theorem selected_representative_orbit (A C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (S : SourceIndex A f g)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z : Fin 6 → X × Y) (hz : z ∈ rootedSix (physicalGraph C f g ω))
    (o : Fin 6 → Owner C) (ho : cycleOwnerWitness C f g ω z o)
    (he : originalSix o = S.val) :
    cycleOrbit z = cycleOrbit (sourceRepresentative A f g S) := by
  obtain ⟨t,ht,htS⟩ := representative_spec A f g S
  exact same_flags_same_orbit f g z _ (fun i => (o i).val) t
    (selected_proper_labels C f g ω hfi hgi z hz o ho) ht
    (he.trans htS.symm)

/-- The necessary cut event uses the SAME full priority arrays as
F11. The owner-priority component is unrestricted. Five successive
cuts suffice as an upper-bound event for a selected six-cycle. -/
def sourceCutEvent (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : SourceIndex A f g) :
    Set (Sample (X := X) (Y := Y) C) :=
  Set.univ ×ˢ
    (cutEvent (n := 5) (fun i => (sourceRepresentative A f g S i).1) ×ˢ
     cutEvent (n := 5) (fun i => (sourceRepresentative A f g S i).2))

theorem source_cut_measurable (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : SourceIndex A f g) :
    MeasurableSet (sourceCutEvent A C f g S) := by
  unfold sourceCutEvent
  exact MeasurableSet.univ.prod
    ((cut_event_measurable _).prod (cut_event_measurable _))

theorem source_cut_probability (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : SourceIndex A f g) :
    selectorLaw C (sourceCutEvent A C f g S) = half ^ 5 * half ^ 5 := by
  haveI := Mathlab.GIO003.G6F7.global_law_is_probability (Owner C)
  haveI := Mathlab.GIO003.G6F7.global_law_is_probability X
  haveI := Mathlab.GIO003.G6F7.global_law_is_probability Y
  have h := representative_proper A f g S
  unfold selectorLaw sourceCutEvent
  rw [Measure.prod_prod, Measure.prod_prod, measure_univ, one_mul,
    cut_event_probability _ h.1, cut_event_probability _ h.2]

theorem source_cut_probability_real (A C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (S : SourceIndex A f g) :
    (selectorLaw C).real (sourceCutEvent A C f g S) = (1/1024 : ℝ) := by
  change (selectorLaw C (sourceCutEvent A C f g S)).toReal = _
  rw [source_cut_probability]
  simp only [ENNReal.toReal_mul, ENNReal.toReal_pow, half]
  rw [ENNReal.toReal_ofReal (by norm_num : (0:ℝ) ≤ 1/2)]
  norm_num

/-- Invariance under the choice of proper representative follows from
actual orbit closure, not from an assumed invariant event. -/
theorem representative_selected_cut (A C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (S : SourceIndex A f g)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (z : Fin 6 → X × Y) (hz : z ∈ rootedSix (physicalGraph C f g ω))
    (o : Fin 6 → Owner C) (ho : cycleOwnerWitness C f g ω z o)
    (he : originalSix o = S.val) :
    ω ∈ sourceCutEvent A C f g S := by
  let w := sourceRepresentative A f g S
  have horb : cycleOrbit z = cycleOrbit w :=
    selected_representative_orbit A C f g S ω hfi hgi z hz o ho he
  have hwmem : w ∈ cycleOrbit z := by
    rw [horb]
    exact self_mem_orbit w
  have hw := (mem_rooted_six _ w).mp
    (orbit_subset_rooted (physicalGraph C f g ω) z hz hwmem)
  have hcut (i : Fin 5) :
      bit (ω.2.1 (w i.castSucc).1) ≠ bit (ω.2.1 (w i.succ).1) ∧
      bit (ω.2.2 (w i.castSucc).2) ≠ bit (ω.2.2 (w i.succ).2) := by
    have hh : i.castSucc + 1 = i.succ := by
      fin_cases i <;> decide
    have ha := hw.1 i.castSucc
    rw [hh] at ha
    exact physical_graph_two_cuts C f g ω _ _ ha
  change ω.1 ∈ (Set.univ : Set (Owner C → ℝ)) ∧
    ω.2.1 ∈ cutEvent (n := 5) (fun i => (w i).1) ∧
    ω.2.2 ∈ cutEvent (n := 5) (fun i => (w i).2)
  exact ⟨Set.mem_univ _,fun i => (hcut i).1,fun i => (hcut i).2⟩

noncomputable def eligibleSources (A C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C) : Finset (SourceIndex A f g) := by
  classical
  exact Finset.univ.filter (fun S => ω ∈ sourceCutEvent A C f g S)

theorem mem_eligible_sources (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C)
    (S : SourceIndex A f g) :
    S ∈ eligibleSources A C f g ω ↔ ω ∈ sourceCutEvent A C f g S := by
  classical
  simp [eligibleSources]

/-- Coverage by the image of eligible source indices suffices: no
surjectivity from all sources to selected cycles and no unjustified
injectivity of the forward map are required. -/
theorem selected_classes_covered (A C : Finset (P × L)) (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g) :
    cycleClasses (physicalGraph C f g ω) ⊆
      (eligibleSources A C f g ω).image
        (fun S => cycleOrbit (sourceRepresentative A f g S)) := by
  classical
  intro c hc
  unfold cycleClasses at hc
  obtain ⟨z,hz,hzc⟩ := Finset.mem_image.mp hc
  obtain ⟨o,ho,_⟩ := cycle_owner_exists_unique C f g ω hfi hgi z hz
  let S : SourceIndex A f g :=
    ⟨originalSix o, selected_original_mem_full A C hCA f g ω hfi hgi z hz o ho⟩
  have he : originalSix o = S.val := rfl
  have hcut := representative_selected_cut A C f g S ω hfi hgi z hz o ho he
  have horb := selected_representative_orbit A C f g S ω hfi hgi z hz o ho he
  exact Finset.mem_image.mpr
    ⟨S,(mem_eligible_sources A C f g ω S).mpr hcut,horb.symm.trans hzc⟩

theorem selected_cycle_count_le (A C : Finset (P × L)) (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y)
    (ω : Sample (X := X) (Y := Y) C)
    (hfi : Function.Injective f) (hgi : Function.Injective g) :
    cycleCount C f g ω ≤ eventCount (sourceCutEvent A C f g) ω := by
  classical
  have hn : (cycleClasses (physicalGraph C f g ω)).card ≤
      (eligibleSources A C f g ω).card :=
    le_trans (Finset.card_le_card (selected_classes_covered A C hCA f g ω hfi hgi))
      Finset.card_image_le
  rw [event_count_card (sourceCutEvent A C f g) ω
    (eligibleSources A C f g ω) (mem_eligible_sources A C f g ω)]
  unfold cycleCount
  exact_mod_cast hn

/-- Exact expectation of the dominating cut count. Distinct source
events need not be independent, nor even distinct as sets. -/
theorem expected_source_cut_count (A C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) :
    (∫ ω, eventCount (sourceCutEvent A C f g) ω ∂selectorLaw C) =
      ((sourceSixsets A f g).card : ℝ) / 1024 := by
  classical
  haveI := selector_probability (X := X) (Y := Y) C
  rw [event_count_integral (selectorLaw C) _ (source_cut_measurable A C f g)]
  simp only [source_cut_probability_real, Finset.sum_const, Finset.card_univ,
    Fintype.card_coe, nsmul_eq_mul]
  ring

theorem expected_cycle_source_bound (A C : Finset (P × L)) (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y)
    [DecidableRel (ownerGraph C f g).Adj]
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    (∫ ω, cycleCount C f g ω ∂selectorLaw C) ≤
      ((sourceSixsets A f g).card : ℝ) / 1024 := by
  haveI := selector_probability (X := X) (Y := Y) C
  have h := integral_mono (cycle_count_integrable C f g hf hg)
    (event_count_integrable (selectorLaw C) (sourceCutEvent A C f g)
      (source_cut_measurable A C f g))
    (fun ω => selected_cycle_count_le A C hCA f g ω hfi hgi)
  rw [expected_source_cut_count A C f g] at h
  exact h

theorem expected_trace_source_bound (A C : Finset (P × L)) (hCA : C ⊆ A)
    (f : P → Finset X) (g : L → Finset Y) (D : ℕ)
    [DecidableRel (ownerGraph C f g).Adj]
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2)
    (hD : ∀ (ω : Sample (X := X) (Y := Y) C) v,
      degreeN (physicalGraph C f g ω) v ≤ D) :
    (∫ ω, Matrix.trace (sampledAdj C f g ω ^ 6) ∂selectorLaw C) ≤
      (3/128 : ℝ) * ((sourceSixsets A f g).card : ℝ) +
        36 * (D:ℝ)^2 * coreWeight C f g := by
  have hc := expected_cycle_source_bound A C hCA f g hfi hgi hf hg
  have ht := expected_sixth_trace_bound C f g D hfi hgi hf hg hD
  linarith only [ht,hc]

/-- Final F3 §5 spectral estimate with the literal FULL source count
and the actual frozen CORE, on the unchanged selectorLaw. -/
theorem frozen_expected_trace_source_bound (I A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (D K : ℕ)
    [DecidableRel (ownerGraph (frozenCore I A f g D K) f g).Adj]
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner (frozenCore I A f g D K), (f a.val.1).card = 2)
    (hg : ∀ a : Owner (frozenCore I A f g D K), (g a.val.2).card = 2) :
    let C := frozenCore I A f g D K
    (∫ ω, Matrix.trace (sampledAdj C f g ω ^ 6) ∂selectorLaw C) ≤
      (3/128 : ℝ) * ((sourceSixsets A f g).card : ℝ) +
        36 * (D:ℝ)^2 * coreWeight C f g := by
  dsimp only
  exact expected_trace_source_bound A _ (frozen_core_subset_full I A f g D K)
    f g D hfi hgi hf hg (fun ω => (frozen_core_degree_bounds I A f g D K ω).2.1)

end Source

#print axioms source_witness
#print axioms representative_spec
#print axioms representative_proper
#print axioms selected_representative_orbit
#print axioms source_cut_measurable
#print axioms source_cut_probability
#print axioms source_cut_probability_real
#print axioms representative_selected_cut
#print axioms mem_eligible_sources
#print axioms selected_classes_covered
#print axioms selected_cycle_count_le
#print axioms expected_source_cut_count
#print axioms expected_cycle_source_bound
#print axioms expected_trace_source_bound
#print axioms frozen_expected_trace_source_bound

end Mathlab.GIO003.G6F14C
