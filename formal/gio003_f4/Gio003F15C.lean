import Gio003F15B

/-! G6-F15-C. Literal improper three-walk bound on the unselected
host. Use finite fibre energies, not an assumed PSD or bipartite host. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F15C
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13B
open Mathlab.GIO003.G6F15A Mathlab.GIO003.G6F15B

noncomputable def ind (p : Prop) : ℝ := if p then 1 else 0
theorem ind_nonneg (p : Prop) : 0 ≤ ind p := by
  by_cases h : p <;> simp [ind,h]

section Generic
variable {V T : Type*} [Fintype V] [DecidableEq V] [Fintype T]

noncomputable def edge (G : SimpleGraph V) (u v : V) : ℝ := ind (G.Adj u v)
theorem edge_symm (G : SimpleGraph V) (u v : V) : edge G u v = edge G v u := by
  unfold edge
  rw [show G.Adj u v ↔ G.Adj v u from ⟨fun h => h.symm,fun h => h.symm⟩]

theorem edge_degree (G : SimpleGraph V) (v : V) :
    (∑ u : V, edge G u v) = (degreeN G v : ℝ) := by
  classical
  rw [degreeN_eq_degree, ← G.card_neighborFinset_eq_degree]
  have he : G.neighborFinset v = Finset.univ.filter (fun u => G.Adj u v) := by
    ext u
    simp only [G.mem_neighborFinset,Finset.mem_filter,Finset.mem_univ,true_and]
    exact ⟨fun h => h.symm,fun h => h.symm⟩
  rw [he, Finset.card_eq_sum_ones, Nat.cast_sum, Finset.sum_filter]
  simp only [Nat.cast_one]
  apply Finset.sum_congr rfl
  intro u _
  by_cases h : G.Adj u v <;> simp [edge,ind,h]

noncomputable def fibre (G : SimpleGraph V) (tag : V → T) (k : T) (v : V) : ℝ :=
  ∑ u : V, edge G u v * ind (tag u = k)

noncomputable def mass2 (G : SimpleGraph V) (tag : V → T) : ℝ :=
  ∑ v : V, ∑ u : V, ∑ w : V, edge G u v * edge G w v * ind (tag u = tag w)

/-- Middle vertices first; still every ordered physical path exactly once. -/
noncomputable def mass3 (G : SimpleGraph V) (p : V → V → V → V → Prop) : ℝ :=
  ∑ v : V, ∑ w : V, ∑ u : V, ∑ z : V,
    edge G w v * edge G u v * edge G z w * ind (p u v w z)

theorem tag_partition (tag : V → T) (u z : V) :
    (∑ k : T, ind (tag u = k) * ind (tag z = k)) = ind (tag u = tag z) := by
  classical
  rw [Finset.sum_eq_single (tag u)]
  · by_cases h : tag u = tag z
    · simp [ind,h]
    · have h' : tag z ≠ tag u := Ne.symm h
      simp [ind,h,h']
  · intro k _ hk
    simp [ind,Ne.symm hk]
  · simp

theorem fibre_pair (G : SimpleGraph V) (tag : V → T) (v w : V) :
    (∑ u : V, ∑ z : V, edge G u v * edge G z w * ind (tag u = tag z)) =
      ∑ k : T, fibre G tag k v * fibre G tag k w := by
  calc
    _ = ∑ u : V, ∑ z : V, ∑ k : T,
        (edge G u v * ind (tag u = k)) * (edge G z w * ind (tag z = k)) := by
      apply Finset.sum_congr rfl
      intro u _
      apply Finset.sum_congr rfl
      intro z _
      rw [← tag_partition tag u z,Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro k _
      ring
    _ = ∑ u : V, ∑ k : T, ∑ z : V,
        (edge G u v * ind (tag u = k)) * (edge G z w * ind (tag z = k)) := by
      apply Finset.sum_congr rfl
      intro u _
      exact Finset.sum_comm
    _ = ∑ k : T, ∑ u : V, ∑ z : V,
        (edge G u v * ind (tag u = k)) * (edge G z w * ind (tag z = k)) :=
      Finset.sum_comm
    _ = _ := by
      apply Finset.sum_congr rfl
      intro k _
      unfold fibre
      rw [Finset.sum_mul]
      apply Finset.sum_congr rfl
      intro u _
      rw [Finset.mul_sum]

theorem mass2_fibre (G : SimpleGraph V) (tag : V → T) :
    mass2 G tag = ∑ k : T, ∑ v : V, fibre G tag k v ^ 2 := by
  unfold mass2
  calc
    _ = ∑ v : V, ∑ k : T, fibre G tag k v ^ 2 := by
      apply Finset.sum_congr rfl
      intro v _
      rw [fibre_pair G tag v v]
      simp only [pow_two]
    _ = _ := Finset.sum_comm

/-- Elementary upper Rayleigh bound, valid for arbitrary real a.
The edge weights are literal 0/1 adjacency, not independent samples. -/
theorem fibre_energy_bound (G : SimpleGraph V) (D : ℕ)
    (hD : ∀ v, degreeN G v ≤ D) (a : V → ℝ) :
    (∑ v : V, ∑ w : V, edge G w v * (a v * a w)) ≤
      (D : ℝ) * ∑ v : V, a v ^ 2 := by
  have hs : (∑ v : V, ∑ w : V, edge G w v * a w ^ 2) =
      ∑ v : V, ∑ w : V, edge G w v * a v ^ 2 := by
    rw [Finset.sum_comm]
    apply Finset.sum_congr rfl
    intro v _
    apply Finset.sum_congr rfl
    intro w _
    rw [edge_symm G v w]
  have hd : (∑ v : V, ∑ w : V, edge G w v * a v ^ 2) ≤
      (D : ℝ) * ∑ v : V, a v ^ 2 := by
    rw [Finset.mul_sum]
    apply Finset.sum_le_sum
    intro v _
    rw [← Finset.sum_mul,edge_degree]
    exact mul_le_mul_of_nonneg_right (by exact_mod_cast hD v) (sq_nonneg _)
  have hp : (∑ v : V, ∑ w : V, 2 * (edge G w v * (a v * a w))) ≤
      ∑ v : V, ∑ w : V, (edge G w v * a v ^ 2 + edge G w v * a w ^ 2) := by
    apply Finset.sum_le_sum
    intro v _
    apply Finset.sum_le_sum
    intro w _
    have hh : 2 * (a v * a w) ≤ a v ^ 2 + a w ^ 2 := by
      nlinarith [sq_nonneg (a v - a w)]
    have hh' := mul_le_mul_of_nonneg_left hh (ind_nonneg (G.Adj w v))
    unfold edge
    nlinarith only [hh']
  simp_rw [← Finset.mul_sum,Finset.sum_add_distrib] at hp
  rw [hs] at hp
  linarith

theorem gap03_bound (G : SimpleGraph V) (tag : V → T) (D : ℕ)
    (hD : ∀ v, degreeN G v ≤ D) :
    mass3 G (fun u _ _ z => tag u = tag z) ≤ (D : ℝ) * mass2 G tag := by
  unfold mass3
  calc
    _ = ∑ v : V, ∑ w : V, edge G w v *
        (∑ k : T, fibre G tag k v * fibre G tag k w) := by
      apply Finset.sum_congr rfl
      intro v _
      apply Finset.sum_congr rfl
      intro w _
      change _ = edge G w v * (∑ k : T, fibre G tag k v * fibre G tag k w)
      rw [← fibre_pair G tag v w]
      simp_rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro u _
      apply Finset.sum_congr rfl
      intro z _
      ring
    _ = ∑ k : T, ∑ v : V, ∑ w : V,
        edge G w v * (fibre G tag k v * fibre G tag k w) := by
      simp_rw [Finset.mul_sum]
      calc
        _ = ∑ v : V, ∑ k : T, ∑ w : V,
            edge G w v * (fibre G tag k v * fibre G tag k w) := by
          apply Finset.sum_congr rfl
          intro v _
          exact Finset.sum_comm
        _ = _ := Finset.sum_comm
    _ ≤ _ := by
      rw [mass2_fibre, Finset.mul_sum]
      apply Finset.sum_le_sum
      intro k _
      exact fibre_energy_bound G D hD (fibre G tag k)

theorem gap02_bound (G : SimpleGraph V) (tag : V → T) (D : ℕ)
    (hD : ∀ v, degreeN G v ≤ D) :
    mass3 G (fun u _ w _ => tag u = tag w) ≤ (D : ℝ) * mass2 G tag := by
  unfold mass3 mass2
  calc
    _ ≤ ∑ v : V, ∑ w : V, ∑ u : V,
        (D : ℝ) * (edge G u v * edge G w v * ind (tag u = tag w)) := by
      apply Finset.sum_le_sum
      intro v _
      apply Finset.sum_le_sum
      intro w _
      apply Finset.sum_le_sum
      intro u _
      calc
        _ = (∑ z : V, edge G z w) *
            (edge G u v * edge G w v * ind (tag u = tag w)) := by
          rw [Finset.sum_mul]
          apply Finset.sum_congr rfl
          intro z _
          ring
        _ ≤ _ := by
          rw [edge_degree]
          apply mul_le_mul_of_nonneg_right (by exact_mod_cast hD w)
          exact mul_nonneg (mul_nonneg (ind_nonneg _) (ind_nonneg _)) (ind_nonneg _)
    _ = _ := by
      simp_rw [Finset.mul_sum]
      apply Finset.sum_congr rfl
      intro v _
      exact Finset.sum_comm

theorem mass3_reverse (G : SimpleGraph V) (p : V → V → V → V → Prop) :
    mass3 G p = mass3 G (fun u v w z => p z w v u) := by
  unfold mass3
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro v _
  apply Finset.sum_congr rfl
  intro w _
  rw [Finset.sum_comm]
  apply Finset.sum_congr rfl
  intro u _
  apply Finset.sum_congr rfl
  intro z _
  rw [edge_symm G v w]
  ring

theorem gap13_bound (G : SimpleGraph V) (tag : V → T) (D : ℕ)
    (hD : ∀ v, degreeN G v ≤ D) :
    mass3 G (fun _ v _ z => tag v = tag z) ≤ (D : ℝ) * mass2 G tag := by
  rw [mass3_reverse]
  have he : (fun (u _w v _z : V) => tag v = tag u) =
      (fun (u _w v _z : V) => tag u = tag v) := by
    funext u w v z
    exact propext eq_comm
  rw [he]
  exact gap02_bound G tag D hD

end Generic

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- Link generic fibre mass to the exact literal F15-A return sets. -/
theorem mass2_literal {T : Type*} [Fintype T] (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (tag : X × Y → T) (side : Bool)
    (ht : ∀ u w, tag u = tag w ↔ typedReturn side u w) :
    mass2 (hostGraph C f g) tag = ((literalReturns C f g side).card : ℝ) := by
  classical
  rw [← return_count_sum C f g side]
  unfold mass2
  calc
    _ = ∑ u : X × Y, ∑ v : X × Y, ∑ w : X × Y,
        edge (hostGraph C f g) u v * edge (hostGraph C f g) w v *
          ind (tag u = tag w) := Finset.sum_comm
    _ = ∑ u : X × Y, ∑ w : X × Y, ∑ v : X × Y,
        edge (hostGraph C f g) u v * edge (hostGraph C f g) w v *
          ind (tag u = tag w) := by
      apply Finset.sum_congr rfl
      intro u _
      exact Finset.sum_comm
    _ = _ := by
      apply Finset.sum_congr rfl
      intro u _
      apply Finset.sum_congr rfl
      intro w _
      rw [ht]
      by_cases h : typedReturn side u w
      · simp only [ind,h,if_true,mul_one]
        unfold returnCount twoCount eligibleCount
        rw [if_pos h]
        apply Finset.sum_congr rfl
        intro v _
        by_cases h1 : (hostGraph C f g).Adj u v <;>
          by_cases h2 : (hostGraph C f g).Adj w v <;>
          simp [edge,ind,twoWalkOK,h1,h2]
      · simp [ind,returnCount,h]

/-- The three physical edges written with the middle orientation reversed. -/
def walk3OK (C : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (u v w z : X × Y) : Prop :=
  (hostGraph C f g).Adj u v ∧ (hostGraph C f g).Adj w v ∧
  (hostGraph C f g).Adj z w

theorem proper_of_no_returns (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u v w z : X × Y)
    (he : walk3OK C f g u v w z)
    (h02x : u.1 ≠ w.1) (h13x : v.1 ≠ z.1) (h03x : u.1 ≠ z.1)
    (h02y : u.2 ≠ w.2) (h13y : v.2 ≠ z.2) (h03y : u.2 ≠ z.2) :
    properHost C f g (seq3 u z (v,w)) := by
  obtain ⟨h0,h1,h2⟩ := he
  have hx0 := h0.1
  have hx1 := h1.1
  have hx2 := h2.1
  have hy0 := h0.2.1
  have hy1 := h1.2.1
  have hy2 := h2.2.1
  refine ⟨?_,?_,?_⟩
  · intro i j h
    fin_cases i <;> fin_cases j <;> simp_all [seq3,eq_comm]
  · intro i j h
    fin_cases i <;> fin_cases j <;> simp_all [seq3,eq_comm]
  · intro i
    fin_cases i
    · simpa [seq3] using h0
    · simpa [seq3] using h1.symm
    · simpa [seq3] using h2.symm

abbrev Walk3 (X Y : Type*) := (X × Y) × ((X × Y) × ((X × Y) × (X × Y)))

/-- Literal ordered improper walks. Encoding is (v,w,u,z), with
physical sequence u,v,w,z. No weights or surrogate paths. -/
noncomputable def improperThree (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : Finset (Walk3 X Y) :=
  Finset.univ.filter (fun t => walk3OK C f g t.2.2.1 t.1 t.2.1 t.2.2.2 ∧
    ¬ properHost C f g (seq3 t.2.2.1 t.2.2.2 (t.1,t.2.1)))

theorem improper_three_mass (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    ((improperThree C f g).card : ℝ) =
      mass3 (hostGraph C f g) (fun u v w z => ¬ properHost C f g (seq3 u z (v,w))) := by
  classical
  unfold improperThree mass3
  rw [Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
  simp only [Nat.cast_one]
  let term (v w u z : X × Y) : ℝ :=
    if walk3OK C f g u v w z ∧ ¬ properHost C f g (seq3 u z (v,w)) then 1 else 0
  change (∑ t : Walk3 X Y, term t.1 t.2.1 t.2.2.1 t.2.2.2) = _
  rw [Fintype.sum_prod_type' (fun v (wuz : (X × Y) × ((X × Y) × (X × Y))) =>
    term v wuz.1 wuz.2.1 wuz.2.2)]
  apply Finset.sum_congr rfl
  intro v _
  rw [Fintype.sum_prod_type' (fun w (uz : (X × Y) × (X × Y)) => term v w uz.1 uz.2)]
  apply Finset.sum_congr rfl
  intro w _
  rw [Fintype.sum_prod_type' (fun u z : X × Y => term v w u z)]
  apply Finset.sum_congr rfl
  intro u _
  apply Finset.sum_congr rfl
  intro z _
  by_cases h0 : (hostGraph C f g).Adj u v <;>
    by_cases h1 : (hostGraph C f g).Adj w v <;>
    by_cases h2 : (hostGraph C f g).Adj z w <;>
    by_cases hp : properHost C f g (seq3 u z (v,w)) <;>
    simp [term,walk3OK,edge,ind,h0,h1,h2,hp]

/-- All six possible repeats: adjacent coordinates already differ.
Count overlapping witnesses by a union bound, not an equality. -/
theorem bad_three_pointwise (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (u v w z : X × Y) :
    let e := edge (hostGraph C f g) w v * edge (hostGraph C f g) u v *
      edge (hostGraph C f g) z w
    e * ind (¬ properHost C f g (seq3 u z (v,w))) ≤
      e * ind (u.1 = w.1) + e * ind (v.1 = z.1) + e * ind (u.1 = z.1) +
      e * ind (u.2 = w.2) + e * ind (v.2 = z.2) + e * ind (u.2 = z.2) := by
  classical
  dsimp only
  by_cases h0 : (hostGraph C f g).Adj u v
  · by_cases h1 : (hostGraph C f g).Adj w v
    · by_cases h2 : (hostGraph C f g).Adj z w
      · simp only [edge,ind,h0,h1,h2,if_true,one_mul]
        by_cases hp : properHost C f g (seq3 u z (v,w))
        · simp only [hp,not_true_eq_false,if_false]
          positivity
        · have hb : u.1 = w.1 ∨ v.1 = z.1 ∨ u.1 = z.1 ∨
              u.2 = w.2 ∨ v.2 = z.2 ∨ u.2 = z.2 := by
            by_contra hn
            push_neg at hn
            exact hp (proper_of_no_returns C f g u v w z ⟨h0,h1,h2⟩
              hn.1 hn.2.1 hn.2.2.1 hn.2.2.2.1 hn.2.2.2.2.1 hn.2.2.2.2.2)
          rcases hb with h | h | h | h | h | h <;>
            simp [hp,h] <;> (try split_ifs) <;> norm_num
      · simp [edge,ind,h2]
    · simp [edge,ind,h1]
  · simp [edge,ind,h0]

theorem improper_three_bound (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D : ℕ) (hD : ∀ v, degreeN (hostGraph C f g) v ≤ D) :
    ((improperThree C f g).card : ℝ) ≤
      3 * (D : ℝ) * (((literalReturns C f g true).card : ℝ) +
        ((literalReturns C f g false).card : ℝ)) := by
  let G := hostGraph C f g
  let x : X × Y → X := Prod.fst
  let y : X × Y → Y := Prod.snd
  have hsum : mass3 G (fun u v w z => ¬ properHost C f g (seq3 u z (v,w))) ≤
      mass3 G (fun u _ w _ => x u = x w) +
      mass3 G (fun _ v _ z => x v = x z) +
      mass3 G (fun u _ _ z => x u = x z) +
      mass3 G (fun u _ w _ => y u = y w) +
      mass3 G (fun _ v _ z => y v = y z) +
      mass3 G (fun u _ _ z => y u = y z) := by
    unfold mass3
    simp_rw [← Finset.sum_add_distrib]
    apply Finset.sum_le_sum
    intro v _
    apply Finset.sum_le_sum
    intro w _
    apply Finset.sum_le_sum
    intro u _
    apply Finset.sum_le_sum
    intro z _
    exact bad_three_pointwise C f g u v w z
  have hx := mass2_literal C f g x true (fun _ _ => Iff.rfl)
  have hy := mass2_literal C f g y false (fun _ _ => Iff.rfl)
  have hx0 := gap02_bound G x D hD
  have hx1 := gap13_bound G x D hD
  have hx2 := gap03_bound G x D hD
  have hy0 := gap02_bound G y D hD
  have hy1 := gap13_bound G y D hD
  have hy2 := gap03_bound G y D hD
  change mass2 G x = _ at hx
  change mass2 G y = _ at hy
  rw [hx] at hx0 hx1 hx2
  rw [hy] at hy0 hy1 hy2
  rw [improper_three_mass]
  change mass3 G _ ≤ _
  linarith only [hsum,hx0,hx1,hx2,hy0,hy1,hy2]

theorem improper_three_original_bound (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D : ℕ) (hD : ∀ v, degreeN (hostGraph C f g) v ≤ D)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    ((improperThree C f g).card : ℝ) ≤
      3 * (D : ℝ) * (8 * (C.card : ℝ) + 4 * ((ownerGraph C f g).edgeFinset.card : ℝ)) := by
  classical
  have hn := literal_coordinate_return_identity C f g hfi hgi hf hg
  have hr : ((literalReturns C f g true).card : ℝ) +
      ((literalReturns C f g false).card : ℝ) =
      8 * (C.card : ℝ) + 4 * ((ownerGraph C f g).edgeFinset.card : ℝ) := by
    exact_mod_cast hn
  simpa only [hr] using improper_three_bound C f g D hD

theorem frozen_improper_three_original_bound (I A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (D K : ℕ)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner (frozenCore I A f g D K), (f a.val.1).card = 2)
    (hg : ∀ a : Owner (frozenCore I A f g D K), (g a.val.2).card = 2) :
    let C := frozenCore I A f g D K
    ((improperThree C f g).card : ℝ) ≤
      3 * (D : ℝ) * (8 * (C.card : ℝ) + 4 * ((ownerGraph C f g).edgeFinset.card : ℝ)) := by
  dsimp only
  apply improper_three_original_bound _ f g D _ hfi hgi hf hg
  intro v
  exact le_trans
    (degree_mono _ _ (host_mono (frozen_core_subset_low I A f g D K) f g) v)
    (low_host_degree_bound I f g D K v)

end Source

#print axioms ind_nonneg
#print axioms edge_symm
#print axioms edge_degree
#print axioms tag_partition
#print axioms fibre_pair
#print axioms mass2_fibre
#print axioms fibre_energy_bound
#print axioms gap03_bound
#print axioms gap02_bound
#print axioms mass3_reverse
#print axioms gap13_bound
#print axioms mass2_literal
#print axioms proper_of_no_returns
#print axioms improper_three_mass
#print axioms bad_three_pointwise
#print axioms improper_three_bound
#print axioms improper_three_original_bound
#print axioms frozen_improper_three_original_bound
end Mathlab.GIO003.G6F15C
