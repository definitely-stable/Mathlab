import Gio003F10

/-! G6-F11: genuine global fair typed cuts and the proper-path
survival bound. All randomness is sampled once on the same product
space. Candidate until exact-head hosted kernel acceptance. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F11

open MeasureTheory ProbabilityTheory Set
open scoped BigOperators
open Mathlab.GIO003.G6F9 Mathlab.GIO003.G6F10
open Mathlab.GIO003.G6F7

noncomputable def half : ENNReal := ENNReal.ofReal (1 / 2 : ℝ)

/-- Threshold an independent uniform coordinate into one fair bit. -/
noncomputable def bit (u : ℝ) : Bool := by
  classical
  exact decide ((1 / 2 : ℝ) < u)

def halfCell (b : Bool) : Set ℝ :=
  if b then Set.Ioi (1 / 2 : ℝ) else Set.Iic (1 / 2 : ℝ)

theorem half_cell_membership (u : ℝ) (b : Bool) :
    u ∈ halfCell b ↔ bit u = b := by
  classical
  cases b <;> simp [halfCell, bit, not_lt]

theorem half_cell_measurable (b : Bool) : MeasurableSet (halfCell b) := by
  cases b
  · exact measurableSet_Iic
  · exact measurableSet_Ioi

theorem half_cell_mass (b : Bool) : unitPriority (halfCell b) = half := by
  cases b
  · change unitPriority (Set.Iic (1 / 2 : ℝ)) = half
    have heq : Set.Iic (1 / 2 : ℝ) ∩ Set.Ioc (0 : ℝ) 1 =
        Set.Ioc (0 : ℝ) (1 / 2) := by
      ext u
      simp only [Set.mem_inter_iff, Set.mem_Iic, Set.mem_Ioc]
      constructor
      · rintro ⟨hu, h0, _⟩
        exact ⟨h0, hu⟩
      · rintro ⟨h0, hu⟩
        exact ⟨hu, h0, by linarith⟩
    unfold unitPriority
    rw [Measure.restrict_apply measurableSet_Iic, heq, Real.volume_Ioc]
    simp only [sub_zero, half]
  · change unitPriority (Set.Ioi (1 / 2 : ℝ)) = half
    rw [uniform_one_priority_tail _ (by norm_num) (by norm_num)]
    congr 1
    norm_num

theorem half_add_half : half + half = 1 := by
  unfold half
  rw [← ENNReal.ofReal_add (by norm_num : (0 : ℝ) ≤ 1 / 2)
    (by norm_num : (0 : ℝ) ≤ 1 / 2)]
  norm_num

section Cut
variable {A : Type*} [Fintype A] [DecidableEq A] {n : ℕ}

def parityBit (b : Bool) (k : ℕ) : Bool :=
  if k % 2 = 0 then b else !b

theorem parity_bit_next (b : Bool) (k : ℕ) :
    parityBit b (k+1) = !(parityBit b k) := by
  by_cases h : k % 2 = 0
  · have hn : (k+1) % 2 ≠ 0 := by omega
    simp [parityBit, h, hn]
  · have hn : (k+1) % 2 = 0 := by omega
    simp [parityBit, h, hn]

theorem bool_neq_iff_not (a b : Bool) : a ≠ b ↔ b = !a := by
  cases a <;> cases b <;> simp

/-- All assignments here are restrictions of the SAME full array on A. -/
def patternEvent (z : Fin (n+1) → A) (b : Bool) : Set (A → ℝ) :=
  {u | ∀ i, bit (u (z i)) = parityBit b i.val}

def cutEvent (z : Fin (n+1) → A) : Set (A → ℝ) :=
  {u | ∀ i : Fin n, bit (u (z i.castSucc)) ≠ bit (u (z i.succ))}

theorem pattern_event_measurable (z : Fin (n+1) → A) (b : Bool) :
    MeasurableSet (patternEvent z b) := by
  have heq : patternEvent z b =
      ⋂ i : Fin (n+1), (fun u : A → ℝ => u (z i)) ⁻¹'
        halfCell (parityBit b i.val) := by
    ext u
    simp [patternEvent, half_cell_membership]
  rw [heq]
  exact MeasurableSet.iInter (fun i =>
    (half_cell_measurable _).preimage (measurable_pi_apply (z i)))

/-- Cylinder mass on actual distinct symbols; unused symbols are free. -/
theorem pattern_event_probability (z : Fin (n+1) → A)
    (hz : Function.Injective z) (b : Bool) :
    globalOwnerPriorities A (patternEvent z b) = half ^ (n+1) := by
  classical
  let T : Finset A := Finset.univ.image z
  let p : A → Bool := fun a => parityBit b (Function.invFun z a).val
  have hp (i : Fin (n+1)) : p (z i) = parityBit b i.val := by
    simp [p, Function.leftInverse_invFun hz i]
  have heq : patternEvent z b = (T : Set A).pi (fun a => halfCell (p a)) := by
    ext u
    constructor
    · intro h
      change ∀ a ∈ (T : Set A), u a ∈ halfCell (p a)
      intro a ha
      obtain ⟨i, _, rfl⟩ := Finset.mem_image.mp (show a ∈ T from ha)
      rw [half_cell_membership, hp]
      exact h i
    · intro h i
      have ha : z i ∈ T := Finset.mem_image.mpr ⟨i, Finset.mem_univ _, rfl⟩
      have hh := h (z i) ha
      rwa [half_cell_membership, hp] at hh
  rw [heq]
  change Measure.pi (fun _ : A => unitPriority)
    ((T : Set A).pi (fun a => halfCell (p a))) = _
  rw [Measure.pi_pi_finset]
  simp only [half_cell_mass, Finset.prod_const]
  have hc : T.card = n+1 := by
    simp [T, Finset.card_image_of_injective _ hz]
  rw [hc]

/-- Every alternating chain has exactly one of its two initial phases.
This proof is pointwise and does not assume independent edge cuts. -/
theorem cut_event_two_phases (z : Fin (n+1) → A) :
    cutEvent z = patternEvent z false ∪ patternEvent z true := by
  ext u
  constructor
  · intro h
    let b := bit (u (z 0))
    have hh : ∀ i : Fin (n+1), bit (u (z i)) = parityBit b i.val := by
      intro i
      refine Fin.induction ?_ ?_ i
      · simp [parityBit, b]
      · intro j ih
        have hs := (bool_neq_iff_not _ _).mp (h j)
        change bit (u (z j.succ)) = parityBit b (j.val+1)
        change bit (u (z j.castSucc)) = parityBit b j.val at ih
        calc
          bit (u (z j.succ)) = !(bit (u (z j.castSucc))) := hs
          _ = !(parityBit b j.val) := congrArg Bool.not ih
          _ = parityBit b (j.val+1) := (parity_bit_next b j.val).symm
    cases hb : b
    · apply Or.inl
      change ∀ i : Fin (n+1), bit (u (z i)) = parityBit false i.val
      rw [hb] at hh
      exact hh
    · apply Or.inr
      change ∀ i : Fin (n+1), bit (u (z i)) = parityBit true i.val
      rw [hb] at hh
      exact hh
  · intro h i
    rcases h with h | h <;>
      apply (bool_neq_iff_not _ _).mpr
    · have h0 := h i.castSucc
      have h1 := h i.succ
      rw [h0, h1]
      exact parity_bit_next false i.val
    · have h0 := h i.castSucc
      have h1 := h i.succ
      rw [h0, h1]
      exact parity_bit_next true i.val

theorem phases_disjoint (z : Fin (n+1) → A) :
    Disjoint (patternEvent z false) (patternEvent z true) := by
  apply Set.disjoint_left.mpr
  intro u h0 h1
  have hf := h0 0
  have ht := h1 0
  simp [parityBit] at hf ht
  rw [hf] at ht
  contradiction

theorem cut_event_measurable (z : Fin (n+1) → A) :
    MeasurableSet (cutEvent z) := by
  rw [cut_event_two_phases]
  exact (pattern_event_measurable z false).union (pattern_event_measurable z true)

/-- Exact probability 2^(-n), even when n=0. -/
theorem cut_event_probability (z : Fin (n+1) → A)
    (hz : Function.Injective z) :
    globalOwnerPriorities A (cutEvent z) = half ^ n := by
  rw [cut_event_two_phases, measure_union (phases_disjoint z)
    (pattern_event_measurable z true), pattern_event_probability z hz false,
    pattern_event_probability z hz true]
  rw [pow_succ, ← mul_add, half_add_half, mul_one]

end Cut

section Selector
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- A fixed triple of independent full arrays for every path in C:
one on owner IDs, one on the point alphabet, one on the line alphabet.
The latter two are thresholded into fair bits. -/
noncomputable def selectorLaw (C : Finset (P × L)) :
    Measure ((Owner C → ℝ) × ((X → ℝ) × (Y → ℝ))) :=
  (globalOwnerPriorities (Owner C)).prod
    ((globalOwnerPriorities X).prod (globalOwnerPriorities Y))

def survivalEvent (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) {n : ℕ}
    (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    (o : Fin n → Owner C) :
    Set ((Owner C → ℝ) × ((X → ℝ) × (Y → ℝ))) :=
  (globalMinEvent (ownerGraph C f g) (pathOwners C o)) ×ˢ
    (cutEvent x ×ˢ cutEvent y)

def pairCrosses {A : Type*} (u : A → ℝ) (s : Finset A) : Prop :=
  ∃ a ∈ s, ∃ b ∈ s, bit (u a) ≠ bit (u b)

theorem pair_crosses_iff {A : Type*} [DecidableEq A]
    (u : A → ℝ) (a b : A) :
    pairCrosses u {a,b} ↔ bit (u a) ≠ bit (u b) := by
  constructor
  · rintro ⟨v,hv,w,hw,hne⟩
    simp only [Finset.mem_insert, Finset.mem_singleton] at hv hw
    rcases hv with rfl | rfl <;> rcases hw with rfl | rfl
    · exact False.elim (hne rfl)
    · exact hne
    · exact Ne.symm hne
    · exact False.elim (hne rfl)
  · intro h
    exact ⟨a, by simp, b, by simp, h⟩

/-- Both diagonals of this owner pass the same typed pair cuts. -/
def ownerSelected (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (ω : (Owner C → ℝ) × ((X → ℝ) × (Y → ℝ))) (a : Owner C) : Prop :=
  (∀ b, (ownerGraph C f g).Adj a b → ω.1 a < ω.1 b) ∧
  pairCrosses ω.2.1 (f a.val.1) ∧ pairCrosses ω.2.2 (g a.val.2)

/-- The product event is exactly survival of ALL actual path owners,
not a separate artificial event per path edge. -/
theorem survival_event_exact (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) {n : ℕ}
    (x : Fin (n+1) → X) (y : Fin (n+1) → Y) (o : Fin n → Owner C)
    (hfx : ∀ i, f (o i).val.1 = {x i.castSucc, x i.succ})
    (hgy : ∀ i, g (o i).val.2 = {y i.castSucc, y i.succ}) :
    survivalEvent C f g x y o =
      {ω | ∀ i, ownerSelected C f g ω (o i)} := by
  ext ω
  constructor
  · rintro ⟨hm,hx,hy⟩ i
    refine ⟨hm (o i) (Finset.mem_image.mpr ⟨i, Finset.mem_univ _, rfl⟩), ?_, ?_⟩
    · rw [hfx i, pair_crosses_iff]
      exact hx i
    · rw [hgy i, pair_crosses_iff]
      exact hy i
  · intro h
    refine ⟨?_, ?_, ?_⟩
    · intro a ha
      obtain ⟨i, _, rfl⟩ := Finset.mem_image.mp ha
      exact (h i).1
    · intro i
      have hi := (h i).2.1
      rwa [hfx i, pair_crosses_iff] at hi
    · intro i
      have hi := (h i).2.2
      rwa [hgy i, pair_crosses_iff] at hi

theorem selector_probability (C : Finset (P × L)) :
    IsProbabilityMeasure (selectorLaw (X := X) (Y := Y) C) := by
  haveI := global_law_is_probability (Owner C)
  haveI := global_law_is_probability X
  haveI := global_law_is_probability Y
  unfold selectorLaw
  infer_instance

theorem survival_probability_factor (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) {n : ℕ}
    (x : Fin (n+1) → X) (y : Fin (n+1) → Y) (o : Fin n → Owner C)
    (hx : Function.Injective x) (hy : Function.Injective y) :
    selectorLaw C (survivalEvent C f g x y o) =
      globalOwnerPriorities (Owner C)
        (globalMinEvent (ownerGraph C f g) (pathOwners C o)) *
        (half ^ n * half ^ n) := by
  haveI := global_law_is_probability (Owner C)
  haveI := global_law_is_probability X
  haveI := global_law_is_probability Y
  unfold selectorLaw survivalEvent
  rw [Measure.prod_prod, Measure.prod_prod,
    cut_event_probability x hx, cut_event_probability y hy]

/-- Actual priority + cut probability lower bound with true degrees. -/
theorem proper_path_survival (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) {n : ℕ}
    (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    (hx : Function.Injective x) (hy : Function.Injective y)
    (o : Fin n → Owner C)
    (hfx : ∀ i, f (o i).val.1 = {x i.castSucc, x i.succ})
    (hgy : ∀ i, g (o i).val.2 = {y i.castSucc, y i.succ})
    [DecidableRel (ownerGraph C f g).Adj] :
    ENNReal.ofReal (∏ i : pathOwners C o,
      (1 / (((ownerGraph C f g).degree i.val : ℝ) + 1))) *
        (half ^ n * half ^ n) ≤
      selectorLaw C (survivalEvent C f g x y o) := by
  rw [survival_probability_factor C f g x y o hx hy]
  have h := proper_path_global_owner_probability C f g x y hx hy o hfx hgy
  exact mul_le_mul_of_nonneg_right h (by positivity)

/-- Uniform degree bound, with exact n distinct source owner factors. -/
theorem proper_path_survival_degree_bound (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) {n K : ℕ}
    (x : Fin (n+1) → X) (y : Fin (n+1) → Y)
    (hx : Function.Injective x) (hy : Function.Injective y)
    (o : Fin n → Owner C)
    (hfx : ∀ i, f (o i).val.1 = {x i.castSucc, x i.succ})
    (hgy : ∀ i, g (o i).val.2 = {y i.castSucc, y i.succ})
    [DecidableRel (ownerGraph C f g).Adj]
    (hK : ∀ a : Owner C, (ownerGraph C f g).degree a ≤ K) :
    ENNReal.ofReal ((1 / ((K : ℝ)+1)) ^ n) *
        (half ^ n * half ^ n) ≤
      selectorLaw C (survivalEvent C f g x y o) := by
  classical
  obtain ⟨hp, _⟩ := proper_path_factor_injective C f g x y hx hy o hfx hgy
  have hc : (pathOwners C o).card = n := proper_path_owner_card C o hp
  have hprod :
      (1 / ((K : ℝ)+1)) ^ n ≤
      ∏ i : pathOwners C o, (1 / (((ownerGraph C f g).degree i.val : ℝ)+1)) := by
    calc
      _ = ∏ _i : pathOwners C o, (1 / ((K : ℝ)+1)) := by
        simp [hc]
      _ ≤ _ := by
        apply Finset.prod_le_prod₀
        · intro i _
          positivity
        · intro i _
          apply one_div_le_one_div_of_le (by positivity)
          have hd : ((ownerGraph C f g).degree i.val : ℝ) ≤ (K : ℝ) := by
            exact_mod_cast hK i.val
          linarith
  exact le_trans
    (mul_le_mul_of_nonneg_right (ENNReal.ofReal_le_ofReal hprod) (by positivity))
    (proper_path_survival C f g x y hx hy o hfx hgy)

end Selector

#print axioms half_cell_membership
#print axioms half_cell_measurable
#print axioms half_cell_mass
#print axioms half_add_half
#print axioms parity_bit_next
#print axioms bool_neq_iff_not
#print axioms pattern_event_measurable
#print axioms pattern_event_probability
#print axioms cut_event_two_phases
#print axioms phases_disjoint
#print axioms cut_event_measurable
#print axioms cut_event_probability
#print axioms pair_crosses_iff
#print axioms survival_event_exact
#print axioms selector_probability
#print axioms survival_probability_factor
#print axioms proper_path_survival
#print axioms proper_path_survival_degree_bound

end Mathlab.GIO003.G6F11
