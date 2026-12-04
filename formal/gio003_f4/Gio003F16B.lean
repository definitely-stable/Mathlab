import Gio003F16A

/-! G6-F16-B. Actual corner/neighbor bijection and exact mixed
FULL/CORE index sum. All row sets are finite images of named owners. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F16B
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F15A Mathlab.GIO003.G6F16A

section Generic
variable {V U X Y : Type*} [Fintype V] [DecidableEq V]
  [DecidableEq U] [Fintype X] [DecidableEq X] [Fintype Y] [DecidableEq Y]

noncomputable def activeRows (row : V → U) : Finset U :=
  Finset.univ.image row

noncomputable def cornerLayer (row : V → U) (lab : V → Finset Y)
    (label : U → Finset X) (k : X) (y : Y) : Finset V :=
  Finset.univ.filter (fun a => k ∈ label (row a) ∧ y ∈ lab a)

/-- Partition the actual corner owners by their original row. -/
theorem corner_layer_row_sum (row : V → U) (lab : V → Finset Y)
    (label : U → Finset X) (k : X) (y : Y) :
    (∑ p ∈ (activeRows row).filter (fun p => k ∈ label p),
      (rowLayer row lab p y).card) = (cornerLayer row lab label k y).card := by
  classical
  let R := (activeRows row).filter (fun p => k ∈ label p)
  let W := (Finset.univ : Finset V).filter (fun a => y ∈ lab a)
  have he (p : U) : rowLayer row lab p y = W.filter (fun a => row a = p) := by
    ext a
    rw [mem_row_layer,Finset.mem_filter]
    simp [W,and_comm]
  change (∑ p ∈ R, (rowLayer row lab p y).card) = _
  simp_rw [he]
  rw [Finset.sum_card_fiberwise_eq_card_filter W R row]
  congr 1
  ext a
  simp [R,W,activeRows,cornerLayer,and_comm]

end Generic

section Index
variable {U X Y : Type*} [DecidableEq U] [Fintype X] [DecidableEq X]
  [Fintype Y] [DecidableEq Y]

/-- Literal nested sum over (k,j,x,p): j is a CORE row, x is the
opposite symbol of k in its pair, p is a FULL row containing k.
Restrict to active rows only; omitted rows have zero kernel. -/
noncomputable def orientedKernelSum (RA RC : Finset U)
    (label : U → Finset X) (a c : U → Y → ℕ) : ℕ :=
  ∑ k : X, ∑ j ∈ RC.filter (fun j => k ∈ label j),
    ∑ _x ∈ (label j).erase k, ∑ p ∈ RA.filter (fun p => k ∈ label p),
      mixedKernel (a p) (c j)

theorem oriented_kernel_sum_factor (RA RC : Finset U)
    (label : U → Finset X) (a c : U → Y → ℕ)
    (hC : ∀ j ∈ RC, (label j).card = 2) :
    orientedKernelSum RA RC label a c =
      ∑ k : X, ∑ y : Y,
        (∑ p ∈ RA.filter (fun p => k ∈ label p), a p y) *
        (∑ j ∈ RC.filter (fun j => k ∈ label j), c j y) := by
  classical
  unfold orientedKernelSum
  apply Finset.sum_congr rfl
  intro k _
  let J := RC.filter (fun j => k ∈ label j)
  let P := RA.filter (fun p => k ∈ label p)
  change (∑ j ∈ J, ∑ _x ∈ (label j).erase k, ∑ p ∈ P,
      mixedKernel (a p) (c j)) = _
  calc
    _ = ∑ j ∈ J, ∑ p ∈ P, mixedKernel (a p) (c j) := by
      apply Finset.sum_congr rfl
      intro j hj
      obtain ⟨hjC,hk⟩ := Finset.mem_filter.mp hj
      have hh : ((label j).erase k).card = 1 := by
        rw [Finset.card_erase_of_mem hk,hC j hjC]
      simp [Finset.sum_const,hh]
    _ = ∑ j ∈ J, ∑ p ∈ P, ∑ y : Y, a p y * c j y := rfl
    _ = ∑ j ∈ J, ∑ y : Y, ∑ p ∈ P, a p y * c j y := by
      apply Finset.sum_congr rfl
      intro j _
      exact Finset.sum_comm
    _ = ∑ y : Y, ∑ j ∈ J, ∑ p ∈ P, a p y * c j y := Finset.sum_comm
    _ = _ := by
      apply Finset.sum_congr rfl
      intro y _
      simp_rw [← Finset.sum_mul]
      rw [← Finset.mul_sum]

end Index

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

noncomputable def cornerOwners (S : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (z : X × Y) : Finset (Owner S) :=
  Finset.univ.filter (fun a => z.1 ∈ f a.val.1 ∧ z.2 ∈ g a.val.2)

theorem mem_corner_owners (S : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (z : X × Y) (a : Owner S) :
    a ∈ cornerOwners S f g z ↔ z.1 ∈ f a.val.1 ∧ z.2 ∈ g a.val.2 := by
  classical
  simp [cornerOwners]

/-- Opposite corner is uniquely determined by the actual owner. -/
theorem corner_neighbor_exists (S : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (z : X × Y)
    (hf : ∀ a : Owner S, (f a.val.1).card = 2)
    (hg : ∀ a : Owner S, (g a.val.2).card = 2)
    (a : Owner S) (ha : a ∈ cornerOwners S f g z) :
    ∃ w, (hostGraph S f g).Adj w z ∧ labelsMatch S f g a w z := by
  obtain ⟨hx,hy⟩ := (mem_corner_owners S f g z a).mp ha
  exact corner_has_edge S f g a z (hf a) (hg a) hx hy

theorem corner_degree_exact (S : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (z : X × Y)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner S, (f a.val.1).card = 2)
    (hg : ∀ a : Owner S, (g a.val.2).card = 2) :
    (cornerOwners S f g z).card = degreeN (hostGraph S f g) z := by
  classical
  rw [degreeN_eq_degree,← (hostGraph S f g).card_neighborFinset_eq_degree]
  let w (a : Owner S) (ha : a ∈ cornerOwners S f g z) :=
    Classical.choose (corner_neighbor_exists S f g z hf hg a ha)
  have hw (a : Owner S) (ha : a ∈ cornerOwners S f g z) :
      (hostGraph S f g).Adj (w a ha) z ∧ labelsMatch S f g a (w a ha) z :=
    Classical.choose_spec (corner_neighbor_exists S f g z hf hg a ha)
  apply Finset.card_bij w
  · intro a ha
    exact ((hostGraph S f g).mem_neighborFinset z _).mpr (hw a ha).1.symm
  · intro a ha b hb he
    exact physical_edge_owner_unique S f g hfi hgi a b (w a ha) z
      (hw a ha).2 (by rw [he]; exact (hw b hb).2)
  · intro u hu
    have hz : (hostGraph S f g).Adj u z :=
      (((hostGraph S f g).mem_neighborFinset z u).mp hu).symm
    obtain ⟨_,_,a,hm⟩ := hz
    have ha : a ∈ cornerOwners S f g z := (mem_corner_owners S f g z a).mpr
      ⟨by rw [hm.1]; simp, by rw [hm.2]; simp⟩
    exact ⟨a,ha,opposite_corner_unique S f g a (w a ha) z u (hw a ha).1 (hw a ha).2 hm⟩

theorem corner_total (S : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y)
    (hf : ∀ a : Owner S, (f a.val.1).card = 2)
    (hg : ∀ a : Owner S, (g a.val.2).card = 2) :
    (∑ z : X × Y, (cornerOwners S f g z).card) = 4*S.card := by
  classical
  calc
    _ = ∑ z : X × Y, ∑ a : Owner S,
        if z.1 ∈ f a.val.1 ∧ z.2 ∈ g a.val.2 then (1 : ℕ) else 0 := by
      apply Finset.sum_congr rfl
      intro z _
      unfold cornerOwners
      rw [Finset.card_eq_sum_ones,Finset.sum_filter]
    _ = ∑ a : Owner S, ∑ z : X × Y,
        if z.1 ∈ f a.val.1 ∧ z.2 ∈ g a.val.2 then (1 : ℕ) else 0 :=
      Finset.sum_comm
    _ = ∑ _a : Owner S, (4 : ℕ) := by
      apply Finset.sum_congr rfl
      intro a _
      have he : (Finset.univ : Finset (X × Y)).filter
          (fun z => z.1 ∈ f a.val.1 ∧ z.2 ∈ g a.val.2) =
          (f a.val.1).product (g a.val.2) := by
        ext z
        simp [Finset.mem_product]
      rw [← Finset.sum_filter,he,← Finset.card_eq_sum_ones]
      change ((f a.val.1) ×ˢ (g a.val.2)).card = 4
      rw [Finset.card_product,hf a,hg a]
    _ = _ := by simp [Fintype.card_coe,Nat.mul_comm]

theorem host_degree_total (S : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner S, (f a.val.1).card = 2)
    (hg : ∀ a : Owner S, (g a.val.2).card = 2) :
    (∑ z : X × Y, degreeN (hostGraph S f g) z) = 4*S.card := by
  simpa only [corner_degree_exact S f g _ hfi hgi hf hg] using corner_total S f g hf hg

noncomputable def theta (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : ℕ :=
  ∑ z : X × Y, (cornerOwners A f g z).card * (cornerOwners C f g z).card

theorem theta_degree_identity (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hfA : ∀ a : Owner A, (f a.val.1).card = 2)
    (hgA : ∀ a : Owner A, (g a.val.2).card = 2)
    (hfC : ∀ a : Owner C, (f a.val.1).card = 2)
    (hgC : ∀ a : Owner C, (g a.val.2).card = 2) :
    theta A C f g = ∑ z : X × Y,
      degreeN (hostGraph A f g) z * degreeN (hostGraph C f g) z := by
  unfold theta
  apply Finset.sum_congr rfl
  intro z _
  rw [corner_degree_exact A f g z hfi hgi hfA hgA,
    corner_degree_exact C f g z hfi hgi hfC hgC]

theorem theta_degree_bound (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D : ℕ) (hD : ∀ z, degreeN (hostGraph C f g) z ≤ D)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hfA : ∀ a : Owner A, (f a.val.1).card = 2)
    (hgA : ∀ a : Owner A, (g a.val.2).card = 2)
    (hfC : ∀ a : Owner C, (f a.val.1).card = 2)
    (hgC : ∀ a : Owner C, (g a.val.2).card = 2) :
    theta A C f g ≤ 4*A.card*D := by
  rw [theta_degree_identity A C f g hfi hgi hfA hgA hfC hgC]
  calc
    _ ≤ ∑ z : X × Y, degreeN (hostGraph A f g) z * D := by
      apply Finset.sum_le_sum
      intro z _
      exact Nat.mul_le_mul_left _ (hD z)
    _ = _ := by rw [← Finset.sum_mul,host_degree_total A f g hfi hgi hfA hgA]

noncomputable def pointIndexSum (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : ℕ :=
  orientedKernelSum (activeRows (fun a : Owner A => a.val.1))
    (activeRows (fun a : Owner C => a.val.1)) f
    (fun p y => (pointLayer A g p y).card)
    (fun j y => (pointLayer C g j y).card)

noncomputable def lineIndexSum (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : ℕ :=
  orientedKernelSum (activeRows (fun a : Owner A => a.val.2))
    (activeRows (fun a : Owner C => a.val.2)) g
    (fun l x => (lineLayer A f l x).card)
    (fun j x => (lineLayer C f j x).card)

theorem point_corner_rows (S : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (x : X) (y : Y) :
    (∑ p ∈ (activeRows (fun a : Owner S => a.val.1)).filter (fun p => x ∈ f p),
      (pointLayer S g p y).card) = (cornerOwners S f g (x,y)).card :=
  corner_layer_row_sum (fun a : Owner S => a.val.1) (fun a => g a.val.2) f x y

theorem line_corner_rows (S : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (x : X) (y : Y) :
    (∑ l ∈ (activeRows (fun a : Owner S => a.val.2)).filter (fun l => y ∈ g l),
      (lineLayer S f l x).card) = (cornerOwners S f g (x,y)).card := by
  have he := corner_layer_row_sum (fun a : Owner S => a.val.2) (fun a => f a.val.1) g y x
  unfold lineLayer
  rw [he]
  congr 1
  ext a
  simp [cornerLayer,cornerOwners,and_comm]

theorem point_index_theta (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hfC : ∀ a : Owner C, (f a.val.1).card = 2) :
    pointIndexSum A C f g = theta A C f g := by
  classical
  have hC : ∀ j ∈ activeRows (fun a : Owner C => a.val.1), (f j).card = 2 := by
    intro j hj
    obtain ⟨a,_,he⟩ := Finset.mem_image.mp hj
    rw [← he]
    exact hfC a
  unfold pointIndexSum
  rw [oriented_kernel_sum_factor _ _ _ _ _ hC]
  simp_rw [point_corner_rows]
  unfold theta
  exact (Fintype.sum_prod_type' (fun x y => (cornerOwners A f g (x,y)).card *
    (cornerOwners C f g (x,y)).card)).symm

theorem line_index_theta (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hgC : ∀ a : Owner C, (g a.val.2).card = 2) :
    lineIndexSum A C f g = theta A C f g := by
  classical
  have hC : ∀ j ∈ activeRows (fun a : Owner C => a.val.2), (g j).card = 2 := by
    intro j hj
    obtain ⟨a,_,he⟩ := Finset.mem_image.mp hj
    rw [← he]
    exact hgC a
  unfold lineIndexSum
  rw [oriented_kernel_sum_factor _ _ _ _ _ hC]
  simp_rw [line_corner_rows]
  rw [Finset.sum_comm]
  unfold theta
  exact (Fintype.sum_prod_type' (fun x y => (cornerOwners A f g (x,y)).card *
    (cornerOwners C f g (x,y)).card)).symm

theorem frozen_both_index_bounds (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hfA : ∀ a : Owner A, (f a.val.1).card = 2)
    (hgA : ∀ a : Owner A, (g a.val.2).card = 2) :
    let C := frozenCore I A f g D K
    pointIndexSum A C f g = theta A C f g ∧
    lineIndexSum A C f g = theta A C f g ∧
    theta A C f g ≤ 4*A.card*D := by
  dsimp only
  have hCA := frozen_core_subset_full I A f g D K
  have hfC (a : Owner (frozenCore I A f g D K)) : (f a.val.1).card = 2 :=
    hfA (ownerLift hCA a)
  have hgC (a : Owner (frozenCore I A f g D K)) : (g a.val.2).card = 2 :=
    hgA (ownerLift hCA a)
  refine ⟨point_index_theta A _ f g hfC,line_index_theta A _ f g hgC,?_⟩
  apply theta_degree_bound A _ f g D _ hfi hgi hfA hgA hfC hgC
  intro z
  exact le_trans
    (degree_mono _ _ (host_mono (frozen_core_subset_low I A f g D K) f g) z)
    (low_host_degree_bound I f g D K z)

end Source

#print axioms corner_layer_row_sum
#print axioms oriented_kernel_sum_factor
#print axioms mem_corner_owners
#print axioms corner_neighbor_exists
#print axioms corner_degree_exact
#print axioms corner_total
#print axioms host_degree_total
#print axioms theta_degree_identity
#print axioms theta_degree_bound
#print axioms point_corner_rows
#print axioms line_corner_rows
#print axioms point_index_theta
#print axioms line_index_theta
#print axioms frozen_both_index_bounds
end Mathlab.GIO003.G6F16B
