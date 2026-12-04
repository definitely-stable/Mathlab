import Gio003F15C

/-! G6-F16-A: literal FULL/CORE original owner fibres and mixed
book kernel caps, with the point and line sides independently typed.
No physical-corner identity or blocker injection is assumed. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F16A

open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F13A

section Generic
variable {V U T : Type*} [Fintype V] [DecidableEq V]
  [DecidableEq U] [Fintype T] [DecidableEq T]

/-- Every member of a row is an actual named owner. -/
noncomputable def rowOwners (row : V → U) (p : U) : Finset V :=
  Finset.univ.filter (fun a => row a = p)

noncomputable def rowLayer (row : V → U) (lab : V → Finset T)
    (p : U) (y : T) : Finset V :=
  (rowOwners row p).filter (fun a => y ∈ lab a)

theorem mem_row_owners (row : V → U) (p : U) (a : V) :
    a ∈ rowOwners row p ↔ row a = p := by
  classical
  simp [rowOwners]

theorem mem_row_layer (row : V → U) (lab : V → Finset T)
    (p : U) (y : T) (a : V) :
    a ∈ rowLayer row lab p y ↔ row a = p ∧ y ∈ lab a := by
  classical
  simp [rowLayer,mem_row_owners]

/-- Every pair label contributes exactly two to the row sum. -/
theorem row_layer_sum (row : V → U) (lab : V → Finset T) (p : U)
    (hl : ∀ a, (lab a).card = 2) :
    (∑ y : T, (rowLayer row lab p y).card) = 2 * (rowOwners row p).card := by
  classical
  calc
    _ = ∑ y : T, ∑ a ∈ rowOwners row p, if y ∈ lab a then (1 : ℕ) else 0 := by
      apply Finset.sum_congr rfl
      intro y _
      unfold rowLayer
      rw [Finset.card_eq_sum_ones,Finset.sum_filter]
    _ = ∑ a ∈ rowOwners row p, ∑ y : T, if y ∈ lab a then (1 : ℕ) else 0 :=
      Finset.sum_comm
    _ = ∑ _a ∈ rowOwners row p, (2 : ℕ) := by
      apply Finset.sum_congr rfl
      intro a _
      have he : (Finset.univ : Finset T).filter (fun y => y ∈ lab a) = lab a := by
        ext y
        simp
      rw [← Finset.sum_filter,he,← Finset.card_eq_sum_ones]
      exact hl a
    _ = _ := by simp [Nat.mul_comm]

/-- A nonempty clique of actual owners lies in one closed
neighbourhood. Also valid for the empty clique and K=0. -/
theorem clique_card_le_cap (G : SimpleGraph V) (S : Finset V) (K : ℕ)
    (hK : ∀ a, degreeN G a ≤ K)
    (hc : ∀ a ∈ S, ∀ b ∈ S, a ≠ b → G.Adj a b) :
    S.card ≤ K+1 := by
  classical
  by_cases hs : S.Nonempty
  · obtain ⟨a,ha⟩ := hs
    have hsub : S.erase a ⊆ G.neighborFinset a := by
      intro b hb
      obtain ⟨hne,hbS⟩ := Finset.mem_erase.mp hb
      exact (G.mem_neighborFinset a b).mpr (hc a ha b hbS hne.symm)
    have hle := Finset.card_le_card hsub
    rw [G.card_neighborFinset_eq_degree,← degreeN_eq_degree] at hle
    have he := Finset.card_erase_add_one ha
    have hh := hK a
    omega
  · have he : S = ∅ := Finset.not_nonempty_iff_eq_empty.mp hs
    simp [he]

end Generic

section Mixed
variable {T : Type*} [Fintype T] [DecidableEq T]

/-- Distinct actual FULL and CORE row counts; no substitution C=A. -/
noncomputable def mixedKernel (a c : T → ℕ) : ℕ := ∑ y : T, a y * c y

theorem mixed_kernel_cap (a c : T → ℕ) (d K : ℕ)
    (ha : (∑ y : T, a y) ≤ 2*d) (hc : ∀ y, c y ≤ K+1) :
    mixedKernel a c ≤ 2*d*(K+1) := by
  unfold mixedKernel
  calc
    _ ≤ ∑ y : T, a y * (K+1) := by
      apply Finset.sum_le_sum
      intro y _
      exact Nat.mul_le_mul_left _ (hc y)
    _ = (∑ y : T, a y) * (K+1) := by rw [Finset.sum_mul]
    _ ≤ _ := Nat.mul_le_mul_right _ ha

end Mixed

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

noncomputable def pointRow (S : Finset (P × L)) (p : P) : Finset (Owner S) :=
  rowOwners (fun a : Owner S => a.val.1) p

noncomputable def lineRow (S : Finset (P × L)) (l : L) : Finset (Owner S) :=
  rowOwners (fun a : Owner S => a.val.2) l

noncomputable def pointLayer (S : Finset (P × L)) (g : L → Finset Y)
    (p : P) (y : Y) : Finset (Owner S) :=
  rowLayer (fun a : Owner S => a.val.1) (fun a => g a.val.2) p y

noncomputable def lineLayer (S : Finset (P × L)) (f : P → Finset X)
    (l : L) (x : X) : Finset (Owner S) :=
  rowLayer (fun a : Owner S => a.val.2) (fun a => f a.val.1) l x

theorem mem_point_layer (S : Finset (P × L)) (g : L → Finset Y)
    (p : P) (y : Y) (a : Owner S) :
    a ∈ pointLayer S g p y ↔ a.val.1 = p ∧ y ∈ g a.val.2 :=
  mem_row_layer _ _ _ _ _

theorem mem_line_layer (S : Finset (P × L)) (f : P → Finset X)
    (l : L) (x : X) (a : Owner S) :
    a ∈ lineLayer S f l x ↔ a.val.2 = l ∧ x ∈ f a.val.1 :=
  mem_row_layer _ _ _ _ _

/-- Literal bridge: subtype owners count exactly original raw flags. -/
theorem point_layer_raw (S : Finset (P × L)) (g : L → Finset Y)
    (p : P) (y : Y) :
    (pointLayer S g p y).card =
      (S.filter (fun a => a.1 = p ∧ y ∈ g a.2)).card := by
  classical
  apply Finset.card_bij (fun a _ => a.val)
  · intro a ha
    exact Finset.mem_filter.mpr ⟨a.property,(mem_point_layer S g p y a).mp ha⟩
  · intro a _ b _ he
    exact Subtype.ext he
  · intro a ha
    obtain ⟨hs,hp⟩ := Finset.mem_filter.mp ha
    exact ⟨⟨a,hs⟩,(mem_point_layer S g p y ⟨a,hs⟩).mpr hp,rfl⟩

theorem line_layer_raw (S : Finset (P × L)) (f : P → Finset X)
    (l : L) (x : X) :
    (lineLayer S f l x).card =
      (S.filter (fun a => a.2 = l ∧ x ∈ f a.1)).card := by
  classical
  apply Finset.card_bij (fun a _ => a.val)
  · intro a ha
    exact Finset.mem_filter.mpr ⟨a.property,(mem_line_layer S f l x a).mp ha⟩
  · intro a _ b _ he
    exact Subtype.ext he
  · intro a ha
    obtain ⟨hs,hl⟩ := Finset.mem_filter.mp ha
    exact ⟨⟨a,hs⟩,(mem_line_layer S f l x ⟨a,hs⟩).mpr hl,rfl⟩

theorem point_row_raw (S : Finset (P × L)) (p : P) :
    (pointRow S p).card = (S.filter (fun a => a.1 = p)).card := by
  classical
  apply Finset.card_bij (fun a _ => a.val)
  · intro a ha
    exact Finset.mem_filter.mpr ⟨a.property,(mem_row_owners (fun b : Owner S => b.val.1) p a).mp ha⟩
  · intro a _ b _ he
    exact Subtype.ext he
  · intro a ha
    obtain ⟨hs,hp⟩ := Finset.mem_filter.mp ha
    exact ⟨⟨a,hs⟩,(mem_row_owners (fun b : Owner S => b.val.1) p ⟨a,hs⟩).mpr hp,rfl⟩

theorem line_row_raw (S : Finset (P × L)) (l : L) :
    (lineRow S l).card = (S.filter (fun a => a.2 = l)).card := by
  classical
  apply Finset.card_bij (fun a _ => a.val)
  · intro a ha
    exact Finset.mem_filter.mpr ⟨a.property,(mem_row_owners (fun b : Owner S => b.val.2) l a).mp ha⟩
  · intro a _ b _ he
    exact Subtype.ext he
  · intro a ha
    obtain ⟨hs,hl⟩ := Finset.mem_filter.mp ha
    exact ⟨⟨a,hs⟩,(mem_row_owners (fun b : Owner S => b.val.2) l ⟨a,hs⟩).mpr hl,rfl⟩

theorem point_full_row_sum (I A : Finset (P × L)) (g : L → Finset Y)
    (hAI : A ⊆ I) (p : P) (dP : ℕ)
    (hI : (I.filter (fun a => a.1 = p)).card ≤ dP)
    (hg : ∀ a : Owner A, (g a.val.2).card = 2) :
    (∑ y : Y, (pointLayer A g p y).card) ≤ 2*dP := by
  classical
  have he : (∑ y : Y, (pointLayer A g p y).card) =
      2 * (pointRow A p).card :=
    row_layer_sum (fun a : Owner A => a.val.1) (fun a => g a.val.2) p hg
  rw [he,point_row_raw]
  apply Nat.mul_le_mul_left
  exact (Finset.card_le_card (by
    intro a ha
    obtain ⟨haA,hp⟩ := Finset.mem_filter.mp ha
    exact Finset.mem_filter.mpr ⟨hAI haA,hp⟩)).trans hI

theorem line_full_row_sum (I A : Finset (P × L)) (f : P → Finset X)
    (hAI : A ⊆ I) (l : L) (dL : ℕ)
    (hI : (I.filter (fun a => a.2 = l)).card ≤ dL)
    (hf : ∀ a : Owner A, (f a.val.1).card = 2) :
    (∑ x : X, (lineLayer A f l x).card) ≤ 2*dL := by
  classical
  have he : (∑ x : X, (lineLayer A f l x).card) =
      2 * (lineRow A l).card :=
    row_layer_sum (fun a : Owner A => a.val.2) (fun a => f a.val.1) l hf
  rw [he,line_row_raw]
  apply Nat.mul_le_mul_left
  exact (Finset.card_le_card (by
    intro a ha
    obtain ⟨haA,hl⟩ := Finset.mem_filter.mp ha
    exact Finset.mem_filter.mpr ⟨hAI haA,hl⟩)).trans hI

/-- Point layer is a clique in the actual original CORE owner graph. -/
theorem point_core_layer_cap (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (K : ℕ) (hK : ∀ a, degreeN (ownerGraph C f g) a ≤ K)
    (j : P) (y : Y) :
    (pointLayer C g j y).card ≤ K+1 := by
  apply clique_card_le_cap (ownerGraph C f g) _ K hK
  intro a ha b hb hne
  obtain ⟨haP,haY⟩ := (mem_point_layer C g j y a).mp ha
  obtain ⟨hbP,hbY⟩ := (mem_point_layer C g j y b).mp hb
  exact ⟨hne,Or.inl ⟨haP.trans hbP.symm,y,haY,hbY⟩⟩

/-- Line layer uses the OTHER conflict clause, not a copied point cap. -/
theorem line_core_layer_cap (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (K : ℕ) (hK : ∀ a, degreeN (ownerGraph C f g) a ≤ K)
    (j : L) (x : X) :
    (lineLayer C f j x).card ≤ K+1 := by
  apply clique_card_le_cap (ownerGraph C f g) _ K hK
  intro a ha b hb hne
  obtain ⟨haL,haX⟩ := (mem_line_layer C f j x a).mp ha
  obtain ⟨hbL,hbX⟩ := (mem_line_layer C f j x b).mp hb
  exact ⟨hne,Or.inr ⟨haL.trans hbL.symm,x,haX,hbX⟩⟩

noncomputable def pointKernel (A C : Finset (P × L)) (g : L → Finset Y)
    (p j : P) : ℕ :=
  mixedKernel (fun y => (pointLayer A g p y).card)
    (fun y => (pointLayer C g j y).card)

noncomputable def lineKernel (A C : Finset (P × L)) (f : P → Finset X)
    (l j : L) : ℕ :=
  mixedKernel (fun x => (lineLayer A f l x).card)
    (fun x => (lineLayer C f j x).card)

theorem point_kernel_cap (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (p j : P) (dP K : ℕ)
    (hI : (I.filter (fun a => a.1 = p)).card ≤ dP)
    (hg : ∀ a : Owner A, (g a.val.2).card = 2)
    (hK : ∀ a, degreeN (ownerGraph C f g) a ≤ K) :
    pointKernel A C g p j ≤ 2*dP*(K+1) :=
  mixed_kernel_cap _ _ dP K (point_full_row_sum I A g hAI p dP hI hg)
    (point_core_layer_cap C f g K hK j)

theorem line_kernel_cap (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (l j : L) (dL K : ℕ)
    (hI : (I.filter (fun a => a.2 = l)).card ≤ dL)
    (hf : ∀ a : Owner A, (f a.val.1).card = 2)
    (hK : ∀ a, degreeN (ownerGraph C f g) a ≤ K) :
    lineKernel A C f l j ≤ 2*dL*(K+1) :=
  mixed_kernel_cap _ _ dL K (line_full_row_sum I A f hAI l dL hI hf)
    (line_core_layer_cap C f g K hK j)

/-- Freeze C from original I, not from deletion-dependent degrees.
dP=t+1 and dL=s+1 are separate source degree caps. -/
theorem frozen_both_kernel_caps (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (D K dP dL : ℕ)
    (hP : ∀ p : P, (I.filter (fun a => a.1 = p)).card ≤ dP)
    (hL : ∀ l : L, (I.filter (fun a => a.2 = l)).card ≤ dL)
    (hf : ∀ a : Owner A, (f a.val.1).card = 2)
    (hg : ∀ a : Owner A, (g a.val.2).card = 2) :
    let C := frozenCore I A f g D K
    (∀ p j, pointKernel A C g p j ≤ 2*dP*(K+1)) ∧
    (∀ l j, lineKernel A C f l j ≤ 2*dL*(K+1)) := by
  dsimp only
  have hC := frozen_core_subset_low I A f g D K
  have hK (a : Owner (frozenCore I A f g D K)) :
      degreeN (ownerGraph (frozenCore I A f g D K) f g) a ≤ K :=
    le_trans (owner_degree_mono hC f g a)
      (low_owner_degree_bound I f g D K (ownerLift hC a))
  exact ⟨fun p j => point_kernel_cap I A _ f g hAI p j dP K (hP p) hg hK,
    fun l j => line_kernel_cap I A _ f g hAI l j dL K (hL l) hf hK⟩

end Source

#print axioms mem_row_owners
#print axioms mem_row_layer
#print axioms row_layer_sum
#print axioms clique_card_le_cap
#print axioms mixed_kernel_cap
#print axioms mem_point_layer
#print axioms mem_line_layer
#print axioms point_layer_raw
#print axioms line_layer_raw
#print axioms point_row_raw
#print axioms line_row_raw
#print axioms point_full_row_sum
#print axioms line_full_row_sum
#print axioms point_core_layer_cap
#print axioms line_core_layer_cap
#print axioms point_kernel_cap
#print axioms line_kernel_cap
#print axioms frozen_both_kernel_caps
end Mathlab.GIO003.G6F16A
