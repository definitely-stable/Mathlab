import Gio003F13B

/-! G6-F13-C1: finite rooted closed-walk charging in a genuine
simple graph with a Boolean proper coloring. The trace bridge and
unrooted cycle multiplicity are deliberately separate obligations. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F13C1

open scoped BigOperators
open Mathlab.GIO003.G6F12B Mathlab.GIO003.G6F13A

section Graph
variable {V : Type*} [Fintype V] [DecidableEq V]

/-- Cyclically indexed rooted oriented closed walks. A repeated vertex
is allowed here; there is no quotient by rotation or reversal. -/
def closedSeq (G : SimpleGraph V) {n : ℕ} [NeZero n] (z : Fin n → V) : Prop :=
  ∀ i : Fin n, G.Adj (z i) (z (i+1))

def backAt (z : Fin 6 → V) (i : Fin 6) : Prop :=
  z i = z (i+2)

def rotate6 (i : Fin 6) (z : Fin 6 → V) : Fin 6 → V :=
  fun j => z (i+j)

theorem rotation_closed (G : SimpleGraph V) (i : Fin 6) (z : Fin 6 → V)
    (hz : closedSeq G z) : closedSeq G (rotate6 i z) := by
  intro j
  change G.Adj (z (i+j)) (z (i+(j+1)))
  rw [← add_assoc]
  exact hz (i+j)

theorem rotation_injective (i : Fin 6) : Function.Injective (rotate6 (V := V) i) := by
  intro z w h
  funext j
  have hh := congrFun h (j-i)
  have he : i+(j-i) = j := by abel
  change z (i+(j-i)) = w (i+(j-i)) at hh
  simpa only [he] using hh

theorem rotation_back_zero (z : Fin 6 → V) (i : Fin 6) (h : backAt z i) :
    (rotate6 i z) 0 = (rotate6 i z) 2 := by
  change z i = z (i+2) at h
  change z (i+0) = z (i+2)
  rw [add_zero]
  exact h

/-- An odd walk of length three in a proper two-coloring cannot
return to its initial vertex. -/
theorem three_edges_ne (G : SimpleGraph V) (color : V → Bool)
    (hc : ∀ {u v}, G.Adj u v → color u ≠ color v)
    {a b c d : V} (hab : G.Adj a b) (hbc : G.Adj b c) (hcd : G.Adj c d) :
    a ≠ d := by
  intro he
  have h1 := hc hab
  have h2 := hc hbc
  have h3 := hc hcd
  rw [← he] at h3
  cases hA : color a <;> cases hB : color b <;> cases hC : color c <;>
    simp_all

/-- In a loopless two-colored graph the only possible repetitions
in a closed 6-sequence occur at cyclic distance two. -/
theorem noninjective_six_has_back (G : SimpleGraph V) (color : V → Bool)
    (hc : ∀ {u v}, G.Adj u v → color u ≠ color v)
    (z : Fin 6 → V) (hz : closedSeq G z) (hn : ¬ Function.Injective z) :
    ∃ i : Fin 6, backAt z i := by
  classical
  by_contra hnone
  have hb (i : Fin 6) : z i ≠ z (i+2) :=
    fun h => hnone ⟨i,h⟩
  apply hn
  intro i j hij
  let d : Fin 6 := j-i
  have hd : i+d = j := by dsimp [d]; abel
  have he : z i = z (i+d) := by rw [hd]; exact hij
  have h1 : z i ≠ z (i+1) := G.ne_of_adj (hz i)
  have h2 := hb i
  have h3 : z i ≠ z (i+3) := by
    have e1 : (i+1)+1 = i+2 := by abel
    have e2 : (i+2)+1 = i+3 := by abel
    have ha := hz (i+1)
    have hbb := hz (i+2)
    rw [e1] at ha
    rw [e2] at hbb
    exact three_edges_ne G color hc (hz i) ha hbb
  have h4 : z i ≠ z (i+4) := by
    intro hh
    apply hb (i+4)
    have hh4 : (i+4)+2 = i := by
      fin_cases i <;> decide
    rw [hh4]
    exact hh.symm
  have h5 : z i ≠ z (i+5) := by
    intro hh
    have ha := hz (i+5)
    have hh5 : (i+5)+1 = i := by
      fin_cases i <;> decide
    rw [hh5] at ha
    exact (G.ne_of_adj ha) hh.symm
  have hd0 : d = 0 := by
    have hcases : ∀ k : Fin 6, k = 0 ∨ k = 1 ∨ k = 2 ∨
        k = 3 ∨ k = 4 ∨ k = 5 := by
      intro k
      fin_cases k <;> decide
    rcases hcases d with h | h | h | h | h | h
    · exact h
    · rw [h] at he
      exact (h1 he).elim
    · rw [h] at he
      exact (h2 he).elim
    · rw [h] at he
      exact (h3 he).elim
    · rw [h] at he
      exact (h4 he).elim
    · rw [h] at he
      exact (h5 he).elim
  rw [hd0,add_zero] at hd
  exact hd

/-- Remove the backtrack at position zero, recording its middle
vertex. Keeping the root and orientation makes this reversible. -/
def eraseBack (z : Fin 6 → V) : (Fin 4 → V) × V :=
  (![z 0,z 3,z 4,z 5], z 1)

theorem erase_back_closed (G : SimpleGraph V) (z : Fin 6 → V)
    (hz : closedSeq G z) (hb : z 0 = z 2) :
    closedSeq G (eraseBack z).1 := by
  intro j
  fin_cases j
  · change G.Adj (z 0) (z 3)
    rw [hb]
    exact hz 2
  · exact hz 3
  · exact hz 4
  · exact hz 5

theorem erase_back_neighbor (G : SimpleGraph V) (z : Fin 6 → V)
    (hz : closedSeq G z) :
    G.Adj ((eraseBack z).1 0) (eraseBack z).2 := by
  -- Parentheses isolate the evaluation of the four-sequence.
  change G.Adj (z 0) (z 1)
  exact hz 0

theorem erase_back_inj (z w : Fin 6 → V)
    (hz : z 0 = z 2) (hw : w 0 = w 2)
    (h : eraseBack z = eraseBack w) : z = w := by
  have h0 : z 0 = w 0 := congrArg (fun p : (Fin 4 → V) × V => p.1 0) h
  have h1 : z 1 = w 1 := congrArg (fun p : (Fin 4 → V) × V => p.2) h
  have h3 : z 3 = w 3 := congrArg (fun p : (Fin 4 → V) × V => p.1 1) h
  have h4 : z 4 = w 4 := congrArg (fun p : (Fin 4 → V) × V => p.1 2) h
  have h5 : z 5 = w 5 := congrArg (fun p : (Fin 4 → V) × V => p.1 3) h
  funext j
  fin_cases j
  · exact h0
  · exact h1
  · exact hz.symm.trans (h0.trans hw)
  · exact h3
  · exact h4
  · exact h5

noncomputable def closedFinset (G : SimpleGraph V) (n : ℕ) [NeZero n] :
    Finset (Fin n → V) := by
  classical
  exact Finset.univ.filter (closedSeq G)

noncomputable def rootedSix (G : SimpleGraph V) : Finset (Fin 6 → V) := by
  classical
  exact (closedFinset G 6).filter Function.Injective

noncomputable def badAtFinset (G : SimpleGraph V) (i : Fin 6) :
    Finset (Fin 6 → V) := by
  classical
  exact (closedFinset G 6).filter (fun z => backAt z i)

theorem mem_closed (G : SimpleGraph V) {n : ℕ} [NeZero n] (z : Fin n → V) :
    z ∈ closedFinset G n ↔ closedSeq G z := by
  classical
  simp [closedFinset]

theorem mem_rooted_six (G : SimpleGraph V) (z : Fin 6 → V) :
    z ∈ rootedSix G ↔ closedSeq G z ∧ Function.Injective z := by
  classical
  simp [rootedSix,mem_closed]

theorem mem_bad_at (G : SimpleGraph V) (i : Fin 6) (z : Fin 6 → V) :
    z ∈ badAtFinset G i ↔ closedSeq G z ∧ backAt z i := by
  classical
  simp [badAtFinset,mem_closed]

/-- The target contains only actual closed 4-walks together with
a genuine neighbor of their root. No artificial degree oracle. -/
noncomputable def chargeTargets (G : SimpleGraph V) :
    Finset ((Fin 4 → V) × V) := by
  classical
  exact (closedFinset G 4).biUnion (fun w =>
    (G.neighborFinset (w 0)).image (fun t => (w,t)))

theorem mem_charge_targets (G : SimpleGraph V) (p : (Fin 4 → V) × V) :
    p ∈ chargeTargets G ↔ closedSeq G p.1 ∧ G.Adj (p.1 0) p.2 := by
  classical
  unfold chargeTargets
  constructor
  · intro hp
    obtain ⟨w,hw,ht⟩ := Finset.mem_biUnion.mp hp
    obtain ⟨t,ht,he⟩ := Finset.mem_image.mp ht
    rw [← he]
    exact ⟨(mem_closed G w).mp hw,(G.mem_neighborFinset _ _).mp ht⟩
  · rintro ⟨hw,ht⟩
    exact Finset.mem_biUnion.mpr ⟨p.1,(mem_closed G p.1).mpr hw,
      Finset.mem_image.mpr ⟨p.2,(G.mem_neighborFinset _ _).mpr ht,Prod.eta p⟩⟩

theorem charge_targets_card (G : SimpleGraph V) (D : ℕ)
    (hD : ∀ v, degreeN G v ≤ D) :
    (chargeTargets G).card ≤ D * (closedFinset G 4).card := by
  classical
  unfold chargeTargets
  apply le_trans Finset.card_biUnion_le
  calc
    _ ≤ ∑ _w ∈ closedFinset G 4, D := by
      apply Finset.sum_le_sum
      intro w _
      apply le_trans Finset.card_image_le
      rw [G.card_neighborFinset_eq_degree, ← degreeN_eq_degree]
      exact hD (w 0)
    _ = _ := by simp [Nat.mul_comm]

/-- Each fixed position of a repeated pair has at most D times
the number of rooted closed 4-walks many witnesses. -/
theorem bad_at_card (G : SimpleGraph V) (D : ℕ)
    (hD : ∀ v, degreeN G v ≤ D) (i : Fin 6) :
    (badAtFinset G i).card ≤ D * (closedFinset G 4).card := by
  classical
  apply le_trans _ (charge_targets_card G D hD)
  apply Finset.card_le_card_of_injOn (fun z => eraseBack (rotate6 i z))
  · intro z hz
    obtain ⟨hw,hb⟩ := (mem_bad_at G i z).mp hz
    have hr := rotation_closed G i z hw
    exact (mem_charge_targets G _).mpr
      ⟨erase_back_closed G _ hr (rotation_back_zero z i hb),erase_back_neighbor G _ hr⟩
  · intro z hz w hw h
    exact rotation_injective i (erase_back_inj _ _
      (rotation_back_zero z i ((mem_bad_at G i z).mp hz).2)
      (rotation_back_zero w i ((mem_bad_at G i w).mp hw).2) h)

noncomputable def badUnion (G : SimpleGraph V) : Finset (Fin 6 → V) := by
  classical
  exact Finset.univ.biUnion (badAtFinset G)

theorem closed_six_cover (G : SimpleGraph V) (color : V → Bool)
    (hc : ∀ {u v}, G.Adj u v → color u ≠ color v) :
    closedFinset G 6 ⊆ rootedSix G ∪ badUnion G := by
  classical
  intro z hz
  have hw := (mem_closed G z).mp hz
  apply Finset.mem_union.mpr
  by_cases hi : Function.Injective z
  · exact Or.inl ((mem_rooted_six G z).mpr ⟨hw,hi⟩)
  · obtain ⟨i,hi⟩ := noninjective_six_has_back G color hc z hw hi
    apply Or.inr
    unfold badUnion
    exact Finset.mem_biUnion.mpr ⟨i,Finset.mem_univ _,(mem_bad_at G i z).mpr ⟨hw,hi⟩⟩

theorem bad_union_card (G : SimpleGraph V) (D : ℕ)
    (hD : ∀ v, degreeN G v ≤ D) :
    (badUnion G).card ≤ 6 * (D * (closedFinset G 4).card) := by
  classical
  unfold badUnion
  apply le_trans Finset.card_biUnion_le
  calc
    _ ≤ ∑ _i : Fin 6, D * (closedFinset G 4).card :=
      Finset.sum_le_sum (fun i _ => bad_at_card G D hD i)
    _ = _ := by simp [Nat.mul_comm]

/-- Actual rooted sequence inequality, before any trace bridge or
normalization to unoriented cycles. -/
theorem rooted_closed_six_bound (G : SimpleGraph V) (color : V → Bool)
    (hc : ∀ {u v}, G.Adj u v → color u ≠ color v)
    (D : ℕ) (hD : ∀ v, degreeN G v ≤ D) :
    (closedFinset G 6).card ≤ (rootedSix G).card +
      6 * D * (closedFinset G 4).card := by
  classical
  calc
    _ ≤ (rootedSix G ∪ badUnion G).card :=
      Finset.card_le_card (closed_six_cover G color hc)
    _ ≤ (rootedSix G).card + (badUnion G).card := Finset.card_union_le _ _
    _ ≤ _ := by
      rw [Nat.mul_assoc]
      exact Nat.add_le_add_left (bad_union_card G D hD) _

end Graph

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- The actual selected graph has the proved point-bit coloring,
and its bound D is derived from frozen trimming rather than assumed. -/
theorem frozen_selected_closed_six_bound (I A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (D K : ℕ)
    (ω : Sample (X := X) (Y := Y) (frozenCore I A f g D K)) :
    let G := physicalGraph (frozenCore I A f g D K) f g ω
    (closedFinset G 6).card ≤ (rootedSix G).card + 6 * D * (closedFinset G 4).card := by
  dsimp only
  apply rooted_closed_six_bound _ (fun v => Mathlab.GIO003.G6F11.bit (ω.2.1 v.1))
  · intro u v h
    exact (physical_graph_two_cuts _ f g ω u v h).1
  · exact (frozen_core_degree_bounds I A f g D K ω).2.1

end Source

#print axioms rotation_closed
#print axioms rotation_injective
#print axioms rotation_back_zero
#print axioms three_edges_ne
#print axioms noninjective_six_has_back
#print axioms erase_back_closed
#print axioms erase_back_neighbor
#print axioms erase_back_inj
#print axioms mem_closed
#print axioms mem_rooted_six
#print axioms mem_bad_at
#print axioms mem_charge_targets
#print axioms charge_targets_card
#print axioms bad_at_card
#print axioms closed_six_cover
#print axioms bad_union_card
#print axioms rooted_closed_six_bound
#print axioms frozen_selected_closed_six_bound

end Mathlab.GIO003.G6F13C1
