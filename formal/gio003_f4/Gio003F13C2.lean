import Gio003F13C1B
import Gio003F4
import Mathlib.Combinatorics.SimpleGraph.DegreeSum
import Mathlib.Analysis.Real.Sqrt
import Mathlib.Algebra.Order.BigOperators.Ring.Finset

/-! G6-F13-C2: literal adjacency sixth-moment bound and its
expectation on the fixed selector law. Candidate until hosted CI. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F13C2

open MeasureTheory ProbabilityTheory Set
open scoped BigOperators
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13B Mathlab.GIO003.G6F13C1
open Mathlab.GIO003.G6F13C1B

section Matrix
variable {V : Type*} [Fintype V] [DecidableEq V]

theorem even_trace_nonneg (M : Matrix V V ℝ) (hM : M.IsSymm) (n : ℕ) :
    0 ≤ Matrix.trace (M ^ (2*n)) := by
  rw [symmetric_trace_even M hM n]
  exact Finset.sum_nonneg (fun _ _ => Finset.sum_nonneg (fun _ _ => sq_nonneg _))

/-- The actual fourth trace as the Frobenius pairing of M and M^3. -/
theorem trace_four_pairing (M : Matrix V V ℝ) (hM : M.IsSymm) :
    Matrix.trace (M ^ 4) = ∑ u : V, ∑ v : V, M u v * (M ^ 3) u v := by
  have hp : M ^ 4 = M * M ^ 3 := by
    calc
      _ = M ^ (1+3) := rfl
      _ = M * M ^ 3 := by rw [pow_add, pow_one]
  rw [hp]
  simp only [Matrix.trace, Matrix.diag_apply, Matrix.mul_apply]
  apply Finset.sum_congr rfl
  intro u _
  apply Finset.sum_congr rfl
  intro v _
  exact congrArg (fun x : ℝ => M u v * x) ((hM.pow 3).apply u v)

/-- Cauchy over actual matrix entries, without eigenvalues. -/
theorem trace_four_cauchy (M : Matrix V V ℝ) (hM : M.IsSymm) :
    Matrix.trace (M ^ 4) ^ 2 ≤
      Matrix.trace (M ^ 2) * Matrix.trace (M ^ 6) := by
  have h := Finset.sum_mul_sq_le_sq_mul_sq (Finset.univ : Finset (V × V))
    (fun p => M p.1 p.2) (fun p => (M ^ 3) p.1 p.2)
  rw [Fintype.sum_prod_type' (fun u v : V => M u v * (M ^ 3) u v),
    Fintype.sum_prod_type' (fun u v : V => (M u v)^2),
    Fintype.sum_prod_type' (fun u v : V => ((M ^ 3) u v)^2)] at h
  have h2 := symmetric_trace_even M hM 1
  have h6 := symmetric_trace_even M hM 3
  norm_num [pow_one] at h2 h6
  rw [← trace_four_pairing M hM, ← h2, ← h6] at h
  exact h

end Matrix

section Graph
variable {V : Type*} [Fintype V] [DecidableEq V]

/-- The literal edgeFinset count, not a weighted or directed count. -/
noncomputable def edgeCount (G : SimpleGraph V) : ℕ := by
  classical
  exact G.edgeFinset.card

theorem real_adj_symm (G : SimpleGraph V) : (realAdj G).IsSymm := by
  classical
  unfold realAdj
  exact SimpleGraph.isSymm_adjMatrix _

theorem trace_two_edges (G : SimpleGraph V) :
    Matrix.trace (realAdj G ^ 2) = 2 * (edgeCount G : ℝ) := by
  classical
  unfold realAdj edgeCount
  rw [pow_two]
  simp only [Matrix.trace, Matrix.diag_apply]
  have hsum : (∑ v : V, (G.adjMatrix ℝ * G.adjMatrix ℝ) v v) =
      ∑ v : V, (G.degree v : ℝ) := by
    apply Finset.sum_congr rfl
    intro v _
    exact G.adjMatrix_mul_self_apply_self v
  rw [hsum, ← Nat.cast_sum, G.sum_degrees_eq_twice_card_edges]
  norm_num

/-- Plug actual graph quantities into the earlier arithmetic Young
lemma. This also covers zero edges or zero sixth trace. -/
theorem trace_six_young_bound (G : SimpleGraph V) (color : V → Bool)
    (hc : ∀ {u v}, G.Adj u v → color u ≠ color v)
    (D : ℕ) (hD : ∀ v, degreeN G v ≤ D) :
    Matrix.trace (realAdj G ^ 6) ≤
      24 * ((cycleClasses G).card : ℝ) +
        72 * (edgeCount G : ℝ) * (D : ℝ)^2 := by
  let M := realAdj G
  let t := Matrix.trace (M ^ 6)
  let e : ℝ := edgeCount G
  let u := Real.sqrt t
  let m := Real.sqrt (2*e)
  have ht : 0 ≤ t := even_trace_nonneg M (real_adj_symm G) 3
  have he : 0 ≤ e := by dsimp [e]; positivity
  have hu : u^2 = t := Real.sq_sqrt ht
  have hm : m^2 = 2*e := Real.sq_sqrt (mul_nonneg (by norm_num) he)
  have hnon : 0 ≤ u*m := mul_nonneg (Real.sqrt_nonneg _) (Real.sqrt_nonneg _)
  have hcs := trace_four_cauchy M (real_adj_symm G)
  have htwo : Matrix.trace (M ^ 2) = 2*e := trace_two_edges G
  rw [htwo] at hcs
  have hsq : Matrix.trace (M ^ 4)^2 ≤ (u*m)^2 := by
    rw [mul_pow,hu,hm]
    exact hcs.trans_eq (mul_comm _ _)
  have hfour : Matrix.trace (M ^ 4) ≤ u*m := by
    by_contra hn
    have hh : u*m < Matrix.trace (M ^ 4) := lt_of_not_ge hn
    have hpos : 0 < Matrix.trace (M ^ 4) - u*m := sub_pos.mpr hh
    have hpos' : 0 < Matrix.trace (M ^ 4) + u*m := by linarith
    have hdiff := mul_pos hpos hpos'
    nlinarith only [hdiff,hsq]
  have hDnon : (0 : ℝ) ≤ 6 * (D : ℝ) := by positivity
  have hb := trace_six_bound G color hc D hD
  have hwalk : u^2 ≤ 12 * ((cycleClasses G).card : ℝ) + 6*(D:ℝ)*u*m := by
    rw [hu]
    calc
      t ≤ 12 * ((cycleClasses G).card : ℝ) + 6*(D:ℝ)*Matrix.trace (M^4) := hb
      _ ≤ 12 * ((cycleClasses G).card : ℝ) + 6*(D:ℝ)*(u*m) :=
        add_le_add (le_refl (12 * ((cycleClasses G).card : ℝ)))
          (mul_le_mul_of_nonneg_left hfour hDnon)
      _ = _ := by ring
  have hy := Mathlab.GIO003.G6F4.sixth_walk_young u
    ((cycleClasses G).card : ℝ) (D : ℝ) m e hwalk hm
  rw [hu] at hy
  exact hy

end Graph

section FiniteIndicators
variable {Ω ι : Type*} [MeasurableSpace Ω] [Fintype ι]

theorem event_count_card (E : ι → Set Ω) (ω : Ω) (s : Finset ι)
    (hs : ∀ j, j ∈ s ↔ ω ∈ E j) :
    eventCount E ω = (s.card : ℝ) := by
  classical
  have he : s = Finset.univ.filter (fun j => ω ∈ E j) := by
    ext j
    simp [hs j]
  rw [he,Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
  unfold eventCount
  apply Finset.sum_congr rfl
  intro j _
  by_cases hj : ω ∈ E j
  · simp [eventIndicator,hj]
  · simp [eventIndicator,hj]

end FiniteIndicators

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

noncomputable def cycleCount (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) : ℝ :=
  (cycleClasses (physicalGraph C f g ω)).card

theorem sampled_trace_six_young_bound (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D : ℕ) (ω : Sample (X := X) (Y := Y) C)
    (hD : ∀ v, degreeN (physicalGraph C f g ω) v ≤ D) :
    Matrix.trace (sampledAdj C f g ω ^ 6) ≤
      24 * cycleCount C f g ω + 72 * (physicalEdgeCount C f g ω : ℝ) * (D:ℝ)^2 := by
  have h := trace_six_young_bound (physicalGraph C f g ω)
    (fun v => bit (ω.2.1 v.1))
    (fun h => (physical_graph_two_cuts C f g ω _ _ h).1) D hD
  exact h

theorem frozen_trace_six_young_bound (I A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (D K : ℕ)
    (ω : Sample (X := X) (Y := Y) (frozenCore I A f g D K)) :
    let C := frozenCore I A f g D K
    Matrix.trace (sampledAdj C f g ω ^ 6) ≤
      24 * cycleCount C f g ω + 72 * (physicalEdgeCount C f g ω : ℝ) * (D:ℝ)^2 := by
  dsimp only
  exact sampled_trace_six_young_bound _ f g D ω
    (frozen_core_degree_bounds I A f g D K ω).2.1

/-- Events of literal cyclic sequences on the same global law. -/
def closedEvent (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n : ℕ} [NeZero n] (z : Fin n → X × Y) :
    Set (Sample (X := X) (Y := Y) C) :=
  {ω | closedSeq (physicalGraph C f g ω) z}

def rootedEvent (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (z : Fin 6 → X × Y) :
    Set (Sample (X := X) (Y := Y) C) :=
  {ω | closedSeq (physicalGraph C f g ω) z ∧ Function.Injective z}

theorem closed_event_measurable (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) {n : ℕ} [NeZero n] (z : Fin n → X × Y)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    MeasurableSet (closedEvent C f g z) := by
  have he : closedEvent C f g z =
      ⋂ i : Fin n, adjacencyEvent C f g (z i) (z (i+1)) := by
    ext ω
    simp [closedEvent,closedSeq,adjacencyEvent]
  rw [he]
  exact MeasurableSet.iInter (fun i => adjacency_event_measurable C f g _ _ hf hg)

theorem rooted_event_measurable (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (z : Fin 6 → X × Y)
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    MeasurableSet (rootedEvent C f g z) := by
  classical
  by_cases hz : Function.Injective z
  · have he : rootedEvent C f g z = closedEvent C f g z := by
      ext ω
      simp [rootedEvent,closedEvent,hz]
    rw [he]
    exact closed_event_measurable C f g z hf hg
  · have he : rootedEvent C f g z = ∅ := by
      ext ω
      simp [rootedEvent,hz]
    rw [he]
    exact MeasurableSet.empty

theorem sampled_trace_count (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C)
    (n : ℕ) [NeZero n] :
    Matrix.trace (sampledAdj C f g ω ^ n) =
      eventCount (closedEvent C f g (n := n)) ω := by
  change Matrix.trace (realAdj (physicalGraph C f g ω) ^ n) = _
  rw [trace_closed_card]
  symm
  apply event_count_card
  intro z
  exact mem_closed _ z

theorem rooted_count_exact (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    eventCount (rootedEvent C f g) ω = 12 * cycleCount C f g ω := by
  have h := event_count_card (rootedEvent C f g) ω
    (rootedSix (physicalGraph C f g ω)) (fun z => mem_rooted_six _ z)
  rw [h,rooted_six_card_exact]
  unfold cycleCount
  norm_num

theorem cycle_count_indicator (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (ω : Sample (X := X) (Y := Y) C) :
    cycleCount C f g ω = (1/12:ℝ) * eventCount (rootedEvent C f g) ω := by
  rw [rooted_count_exact]
  ring

theorem sampled_trace_integrable (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (n : ℕ) [NeZero n]
    [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    Integrable (fun ω => Matrix.trace (sampledAdj C f g ω ^ n)) (selectorLaw C) := by
  haveI := selector_probability (X := X) (Y := Y) C
  have hi := event_count_integrable (selectorLaw C) (closedEvent C f g (n := n))
    (fun z => closed_event_measurable C f g z hf hg)
  exact hi.congr (ae_of_all _ (fun ω => (sampled_trace_count C f g ω n).symm))

theorem cycle_count_integrable (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    Integrable (cycleCount C f g) (selectorLaw C) := by
  haveI := selector_probability (X := X) (Y := Y) C
  have hi := event_count_integrable (selectorLaw C) (rootedEvent C f g)
    (fun z => rooted_event_measurable C f g z hf hg)
  exact (hi.const_mul (1/12:ℝ)).congr
    (ae_of_all _ (fun ω => (cycle_count_indicator C f g ω).symm))

theorem physical_edge_count_integrable (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) [DecidableRel (ownerGraph C f g).Adj]
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    Integrable (fun ω => (physicalEdgeCount C f g ω : ℝ)) (selectorLaw C) := by
  have hi := (sampled_trace_integrable C f g 2 hf hg).const_mul (1/2:ℝ)
  apply hi.congr
  apply ae_of_all
  intro ω
  change (1/2:ℝ) * Matrix.trace (sampledAdj C f g ω ^ 2) =
    (physicalEdgeCount C f g ω : ℝ)
  have he : Matrix.trace (sampledAdj C f g ω ^ 2) =
      2 * (physicalEdgeCount C f g ω : ℝ) := trace_two_edges (physicalGraph C f g ω)
  rw [he]
  ring

/-- Integrate the actual pointwise graph bound. E[m]=W_C/2 comes from
F12-B; neither integrability nor a cycle probability is assumed. -/
theorem expected_sixth_trace_bound (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D : ℕ) [DecidableRel (ownerGraph C f g).Adj]
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2)
    (hD : ∀ (ω : Sample (X := X) (Y := Y) C) v,
      degreeN (physicalGraph C f g ω) v ≤ D) :
    (∫ ω, Matrix.trace (sampledAdj C f g ω ^ 6) ∂selectorLaw C) ≤
      24 * (∫ ω, cycleCount C f g ω ∂selectorLaw C) +
        36 * (D:ℝ)^2 * coreWeight C f g := by
  have ht := sampled_trace_integrable C f g 6 hf hg
  have hc := (cycle_count_integrable C f g hf hg).const_mul (24:ℝ)
  have he := (physical_edge_count_integrable C f g hf hg).const_mul (72*(D:ℝ)^2)
  have hpoint (ω : Sample (X := X) (Y := Y) C) :
      Matrix.trace (sampledAdj C f g ω ^ 6) ≤
        24 * cycleCount C f g ω + (72*(D:ℝ)^2) * (physicalEdgeCount C f g ω : ℝ) := by
    have h := sampled_trace_six_young_bound C f g D ω (hD ω)
    calc
      _ ≤ _ := h
      _ = _ := by ring
  have h := integral_mono ht (hc.add he) hpoint
  change (∫ ω, Matrix.trace (sampledAdj C f g ω ^ 6) ∂selectorLaw C) ≤
    ∫ ω, 24 * cycleCount C f g ω +
      (72*(D:ℝ)^2) * (physicalEdgeCount C f g ω : ℝ) ∂selectorLaw C at h
  rw [integral_add hc he,integral_const_mul,integral_const_mul,
    physical_edge_expectation C f g hfi hgi hf hg] at h
  calc
    _ ≤ _ := h
    _ = _ := by ring

/-- The actual frozen CORE discharges the degree cap. -/
theorem frozen_expected_sixth_trace_bound (I A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (D K : ℕ)
    [DecidableRel (ownerGraph (frozenCore I A f g D K) f g).Adj]
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner (frozenCore I A f g D K), (f a.val.1).card = 2)
    (hg : ∀ a : Owner (frozenCore I A f g D K), (g a.val.2).card = 2) :
    let C := frozenCore I A f g D K
    (∫ ω, Matrix.trace (sampledAdj C f g ω ^ 6) ∂selectorLaw C) ≤
      24 * (∫ ω, cycleCount C f g ω ∂selectorLaw C) +
        36 * (D:ℝ)^2 * coreWeight C f g := by
  dsimp only
  exact expected_sixth_trace_bound _ f g D hfi hgi hf hg
    (fun ω => (frozen_core_degree_bounds I A f g D K ω).2.1)

end Source

#print axioms even_trace_nonneg
#print axioms trace_four_pairing
#print axioms trace_four_cauchy
#print axioms real_adj_symm
#print axioms trace_two_edges
#print axioms trace_six_young_bound
#print axioms event_count_card
#print axioms sampled_trace_six_young_bound
#print axioms frozen_trace_six_young_bound
#print axioms closed_event_measurable
#print axioms rooted_event_measurable
#print axioms sampled_trace_count
#print axioms rooted_count_exact
#print axioms cycle_count_indicator
#print axioms sampled_trace_integrable
#print axioms cycle_count_integrable
#print axioms physical_edge_count_integrable
#print axioms expected_sixth_trace_bound
#print axioms frozen_expected_sixth_trace_bound

end Mathlab.GIO003.G6F13C2
