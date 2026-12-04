import Gio003F16B

/-! G6-F16-C: weighted finite index Cauchy with original collinearity
counts. Full rows and core rows remain distinct. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F16C
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F13A
open Mathlab.GIO003.G6F16A Mathlab.GIO003.G6F16B

section Generic
variable {U X : Type*} [DecidableEq U] [Fintype X] [DecidableEq X]

abbrev BookIndex (U X : Type*) := X × (U × (X × U))

noncomputable def bookMid (RA RC : Finset U) (label : U → Finset X)
    (k : X) : Finset (U × (X × U)) :=
  (RC ×ˢ ((Finset.univ : Finset X) ×ˢ RA)).filter
    (fun m => k ∈ label m.1 ∧ m.2.1 ∈ (label m.1).erase k ∧ k ∈ label m.2.2)

noncomputable def bookIndices (RA RC : Finset U) (label : U → Finset X) :
    Finset (BookIndex U X) :=
  ((Finset.univ : Finset X) ×ˢ (RC ×ˢ ((Finset.univ : Finset X) ×ˢ RA))).filter
    (fun i => i.1 ∈ label i.2.1 ∧ i.2.2.1 ∈ (label i.2.1).erase i.1 ∧
      i.1 ∈ label i.2.2.2)

theorem mem_book_indices (RA RC : Finset U) (label : U → Finset X)
    (i : BookIndex U X) :
    i ∈ bookIndices RA RC label ↔
      i.2.1 ∈ RC ∧ i.2.2.2 ∈ RA ∧ i.1 ∈ label i.2.1 ∧
      i.2.2.1 ∈ (label i.2.1).erase i.1 ∧ i.1 ∈ label i.2.2.2 := by
  classical
  simp [bookIndices,Finset.mem_product,and_assoc]

theorem sum_book_indices (RA RC : Finset U) (label : U → Finset X)
    (w : BookIndex U X → ℕ) :
    (∑ i ∈ bookIndices RA RC label, w i) =
      ∑ k : X, ∑ j ∈ RC.filter (fun j => k ∈ label j),
        ∑ x ∈ (label j).erase k, ∑ p ∈ RA.filter (fun p => k ∈ label p),
          w (k,j,x,p) := by
  classical
  calc
    _ = ∑ k : X, ∑ m ∈ bookMid RA RC label k, w (k,m) := by
      apply Finset.sum_finset_product
      intro i
      simp [bookIndices,bookMid,Finset.mem_product,and_assoc]
    _ = _ := by
      apply Finset.sum_congr rfl
      intro k _
      rw [Finset.sum_finset_product (bookMid RA RC label k)
        (RC.filter (fun j => k ∈ label j))
        (fun j => (label j).erase k ×ˢ RA.filter (fun p => k ∈ label p))
        (by intro m; simp [bookMid,Finset.mem_product,and_assoc,and_left_comm,and_comm])]
      apply Finset.sum_congr rfl
      intro j _
      rw [Finset.sum_product]

/-- Pair injectivity reconstructs the omitted CORE row. -/
theorem index_pair_label (RA RC : Finset U) (label : U → Finset X)
    (hC : ∀ j ∈ RC, (label j).card = 2)
    (i : BookIndex U X) (hi : i ∈ bookIndices RA RC label) :
    label i.2.1 = {i.2.2.1,i.1} := by
  classical
  obtain ⟨hj,_,hk,hx,_⟩ := (mem_book_indices RA RC label i).mp hi
  obtain ⟨hne,hx'⟩ := Finset.mem_erase.mp hx
  symm
  apply Finset.eq_of_subset_of_card_le
  · intro a ha
    simp only [Finset.mem_insert,Finset.mem_singleton] at ha
    rcases ha with rfl | rfl
    · exact hx'
    · exact hk
  · rw [hC _ hj]
    simp [hne]

def forgetCore (i : BookIndex U X) : U × (X × X) :=
  (i.2.2.2,i.2.2.1,i.1)

theorem forget_core_inj (RA RC : Finset U) (label : U → Finset X)
    (hi : Function.Injective label) (hC : ∀ j ∈ RC, (label j).card = 2) :
    Set.InjOn (forgetCore : BookIndex U X → U × (X × X))
      (bookIndices RA RC label : Set (BookIndex U X)) := by
  intro i h_i j h_j he
  have hp := congrArg Prod.fst he
  have hx := congrArg (fun t : U × (X × X) => t.2.1) he
  have hk := congrArg (fun t : U × (X × X) => t.2.2) he
  change i.2.2.2 = j.2.2.2 at hp
  change i.2.2.1 = j.2.2.1 at hx
  change i.1 = j.1 at hk
  have hj : i.2.1 = j.2.1 := by
    apply hi
    rw [index_pair_label RA RC label hC i h_i,
      index_pair_label RA RC label hC j h_j,hx,hk]
  exact Prod.ext hk (Prod.ext hj (Prod.ext hx hp))

noncomputable def gram (RI : Finset U) (c : U → X → ℕ) : ℕ :=
  ∑ p ∈ RI, ∑ x : X, (c p x)^2

noncomputable def gramTarget (RI : Finset U) (label : U → Finset X) :
    Finset (U × (X × X)) :=
  (RI ×ˢ ((Finset.univ : Finset X) ×ˢ (Finset.univ : Finset X))).filter
    (fun t => t.2.2 ∈ label t.1)

theorem gram_target_sum (RI : Finset U) (label : U → Finset X)
    (c : U → X → ℕ) (hI : ∀ p ∈ RI, (label p).card = 2) :
    (∑ t ∈ gramTarget RI label, (c t.1 t.2.1)^2) = 2*gram RI c := by
  classical
  rw [Finset.sum_finset_product (gramTarget RI label) RI
    (fun p => (Finset.univ : Finset X) ×ˢ label p)
    (by intro t; simp [gramTarget,Finset.mem_product])]
  unfold gram
  rw [Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro p hp
  rw [Finset.sum_product,Finset.mul_sum]
  apply Finset.sum_congr rfl
  intro x _
  simp [Finset.sum_const,hI p hp,Nat.mul_comm]

/-- Weighted injection, not just an unweighted cardinality bound. -/
theorem first_factor_bound (RI RA RC : Finset U) (label : U → Finset X)
    (c : U → X → ℕ) (hAI : RA ⊆ RI)
    (hi : Function.Injective label) (hI : ∀ p ∈ RI, (label p).card = 2)
    (hC : ∀ j ∈ RC, (label j).card = 2) :
    (∑ i ∈ bookIndices RA RC label, (c i.2.2.2 i.2.2.1)^2) ≤ 2*gram RI c := by
  classical
  rw [← gram_target_sum RI label c hI]
  apply Finset.sum_le_sum_of_injOn forgetCore (forget_core_inj RA RC label hi hC)
  · intro t ht
    obtain ⟨i,hi',rfl⟩ := Finset.mem_image.mp ht
    obtain ⟨_,hp,_,_,hk⟩ := (mem_book_indices RA RC label i).mp hi'
    simp [gramTarget,forgetCore,Finset.mem_product,hAI hp,hk]
  · intro i _
    exact le_rfl
  · intro t _ _
    exact Nat.zero_le _

noncomputable def bookWeight (RA RC : Finset U) (label : U → Finset X)
    (c : U → X → ℕ) (kernel : U → U → ℕ) : ℕ :=
  ∑ i ∈ bookIndices RA RC label, c i.2.2.2 i.2.2.1 * kernel i.2.2.2 i.2.1

theorem second_factor_bound (RA RC : Finset U) (label : U → Finset X)
    (kernel : U → U → ℕ) (M : ℕ)
    (hM : ∀ p ∈ RA, ∀ j ∈ RC, kernel p j ≤ M) :
    (∑ i ∈ bookIndices RA RC label, (kernel i.2.2.2 i.2.1)^2) ≤
      M * ∑ i ∈ bookIndices RA RC label, kernel i.2.2.2 i.2.1 := by
  rw [Finset.mul_sum]
  apply Finset.sum_le_sum
  intro i hi
  obtain ⟨hj,hp,_,_,_⟩ := (mem_book_indices RA RC label i).mp hi
  rw [pow_two]
  exact Nat.mul_le_mul_right _ (hM _ hp _ hj)

theorem weighted_book_bound (RI RA RC : Finset U) (label : U → Finset X)
    (c : U → X → ℕ) (kernel : U → U → ℕ) (M Q : ℕ)
    (hAI : RA ⊆ RI) (hi : Function.Injective label)
    (hI : ∀ p ∈ RI, (label p).card = 2)
    (hC : ∀ j ∈ RC, (label j).card = 2)
    (hM : ∀ p ∈ RA, ∀ j ∈ RC, kernel p j ≤ M)
    (hQ : (∑ i ∈ bookIndices RA RC label, kernel i.2.2.2 i.2.1) ≤ Q) :
    bookWeight RA RC label c kernel ^ 2 ≤ 2*gram RI c * (M*Q) := by
  unfold bookWeight
  exact (Finset.sum_mul_sq_le_sq_mul_sq (bookIndices RA RC label)
    (fun i => c i.2.2.2 i.2.2.1) (fun i => kernel i.2.2.2 i.2.1)).trans
    (Nat.mul_le_mul (first_factor_bound RI RA RC label c hAI hi hI hC)
      ((second_factor_bound RA RC label kernel M hM).trans (Nat.mul_le_mul_left M hQ)))

end Generic

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

noncomputable def points (S : Finset (P × L)) : Finset P :=
  activeRows (fun a : Owner S => a.val.1)
noncomputable def lines (S : Finset (P × L)) : Finset L :=
  activeRows (fun a : Owner S => a.val.2)

theorem mem_points (S : Finset (P × L)) (p : P) :
    p ∈ points S ↔ ∃ l, (p,l) ∈ S := by
  classical
  unfold points activeRows
  constructor
  · intro h
    obtain ⟨a,_,he⟩ := Finset.mem_image.mp h
    exact ⟨a.val.2,by rw [← he]; exact a.property⟩
  · rintro ⟨l,h⟩
    exact Finset.mem_image.mpr ⟨⟨(p,l),h⟩,Finset.mem_univ _,rfl⟩

theorem mem_lines (S : Finset (P × L)) (l : L) :
    l ∈ lines S ↔ ∃ p, (p,l) ∈ S := by
  classical
  unfold lines activeRows
  constructor
  · intro h
    obtain ⟨a,_,he⟩ := Finset.mem_image.mp h
    exact ⟨a.val.1,by rw [← he]; exact a.property⟩
  · rintro ⟨p,h⟩
    exact Finset.mem_image.mpr ⟨⟨(p,l),h⟩,Finset.mem_univ _,rfl⟩

/-- ORIGINAL collinearity, not a deletion-dependent graph. -/
def pointCollinear (I : Finset (P × L)) (p q : P) : Prop :=
  p ≠ q ∧ ∃ l, (p,l) ∈ I ∧ (q,l) ∈ I

def lineCollinear (I : Finset (P × L)) (l m : L) : Prop :=
  l ≠ m ∧ ∃ p, (p,l) ∈ I ∧ (p,m) ∈ I

noncomputable def pointCount (I : Finset (P × L)) (f : P → Finset X)
    (p : P) (x : X) : ℕ :=
  ((points I).filter (fun q => pointCollinear I p q ∧ x ∈ f q)).card

noncomputable def lineCount (I : Finset (P × L)) (g : L → Finset Y)
    (l : L) (y : Y) : ℕ :=
  ((lines I).filter (fun m => lineCollinear I l m ∧ y ∈ g m)).card

noncomputable def pointGram (I : Finset (P × L)) (f : P → Finset X) : ℕ :=
  gram (points I) (pointCount I f)
noncomputable def lineGram (I : Finset (P × L)) (g : L → Finset Y) : ℕ :=
  gram (lines I) (lineCount I g)

noncomputable def pointBook (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : ℕ :=
  bookWeight (points A) (points C) f (pointCount I f) (pointKernel A C g)

noncomputable def lineBook (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : ℕ :=
  bookWeight (lines A) (lines C) g (lineCount I g) (lineKernel A C f)

theorem point_kernel_index_sum (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    (∑ i ∈ bookIndices (points A) (points C) f, pointKernel A C g i.2.2.2 i.2.1) =
      pointIndexSum A C f g := by
  rw [sum_book_indices]
  rfl

theorem line_kernel_index_sum (A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    (∑ i ∈ bookIndices (lines A) (lines C) g, lineKernel A C f i.2.2.2 i.2.1) =
      lineIndexSum A C f g := by
  rw [sum_book_indices]
  rfl

theorem point_book_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (hCA : C ⊆ A)
    (dP D K : ℕ) (hP : ∀ p : P, (I.filter (fun a => a.1 = p)).card ≤ dP)
    (hD : ∀ z, degreeN (hostGraph C f g) z ≤ D)
    (hK : ∀ a, degreeN (ownerGraph C f g) a ≤ K)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner I, (f a.val.1).card = 2)
    (hg : ∀ a : Owner I, (g a.val.2).card = 2) :
    pointBook I A C f g ^ 2 ≤ 16*dP*(K+1)*A.card*D*pointGram I f := by
  classical
  have hA : points A ⊆ points I := by
    intro p hp
    obtain ⟨l,hl⟩ := (mem_points A p).mp hp
    exact (mem_points I p).mpr ⟨l,hAI hl⟩
  have hC : points C ⊆ points I := by
    intro p hp
    obtain ⟨l,hl⟩ := (mem_points C p).mp hp
    exact (mem_points I p).mpr ⟨l,hAI (hCA hl)⟩
  have hI : ∀ p ∈ points I, (f p).card = 2 := by
    intro p hp
    obtain ⟨l,hl⟩ := (mem_points I p).mp hp
    exact hf ⟨(p,l),hl⟩
  have hfA (a : Owner A) : (f a.val.1).card = 2 := hf (ownerLift hAI a)
  have hgA (a : Owner A) : (g a.val.2).card = 2 := hg (ownerLift hAI a)
  have hfC (a : Owner C) : (f a.val.1).card = 2 := hfA (ownerLift hCA a)
  have hgC (a : Owner C) : (g a.val.2).card = 2 := hgA (ownerLift hCA a)
  have hQ : (∑ i ∈ bookIndices (points A) (points C) f,
      pointKernel A C g i.2.2.2 i.2.1) ≤ 4*A.card*D := by
    rw [point_kernel_index_sum,point_index_theta A C f g hfC]
    exact theta_degree_bound A C f g D hD hfi hgi hfA hgA hfC hgC
  have hb := weighted_book_bound (points I) (points A) (points C) f
    (pointCount I f) (pointKernel A C g) (2*dP*(K+1)) (4*A.card*D)
    hA hfi hI (fun j hj => hI j (hC hj))
    (fun p _ j _ => point_kernel_cap I A C f g hAI p j dP K (hP p) hgA hK) hQ
  change pointBook I A C f g ^ 2 ≤ 2*pointGram I f*(2*dP*(K+1)*(4*A.card*D)) at hb
  calc
    _ ≤ 2*pointGram I f*(2*dP*(K+1)*(4*A.card*D)) := hb
    _ = _ := by ring

theorem line_book_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (hCA : C ⊆ A)
    (dL D K : ℕ) (hL : ∀ l : L, (I.filter (fun a => a.2 = l)).card ≤ dL)
    (hD : ∀ z, degreeN (hostGraph C f g) z ≤ D)
    (hK : ∀ a, degreeN (ownerGraph C f g) a ≤ K)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner I, (f a.val.1).card = 2)
    (hg : ∀ a : Owner I, (g a.val.2).card = 2) :
    lineBook I A C f g ^ 2 ≤ 16*dL*(K+1)*A.card*D*lineGram I g := by
  classical
  have hA : lines A ⊆ lines I := by
    intro l hl
    obtain ⟨p,hp⟩ := (mem_lines A l).mp hl
    exact (mem_lines I l).mpr ⟨p,hAI hp⟩
  have hC : lines C ⊆ lines I := by
    intro l hl
    obtain ⟨p,hp⟩ := (mem_lines C l).mp hl
    exact (mem_lines I l).mpr ⟨p,hAI (hCA hp)⟩
  have hI : ∀ l ∈ lines I, (g l).card = 2 := by
    intro l hl
    obtain ⟨p,hp⟩ := (mem_lines I l).mp hl
    exact hg ⟨(p,l),hp⟩
  have hfA (a : Owner A) : (f a.val.1).card = 2 := hf (ownerLift hAI a)
  have hgA (a : Owner A) : (g a.val.2).card = 2 := hg (ownerLift hAI a)
  have hfC (a : Owner C) : (f a.val.1).card = 2 := hfA (ownerLift hCA a)
  have hgC (a : Owner C) : (g a.val.2).card = 2 := hgA (ownerLift hCA a)
  have hQ : (∑ i ∈ bookIndices (lines A) (lines C) g,
      lineKernel A C f i.2.2.2 i.2.1) ≤ 4*A.card*D := by
    rw [line_kernel_index_sum,line_index_theta A C f g hgC]
    exact theta_degree_bound A C f g D hD hfi hgi hfA hgA hfC hgC
  have hb := weighted_book_bound (lines I) (lines A) (lines C) g
    (lineCount I g) (lineKernel A C f) (2*dL*(K+1)) (4*A.card*D)
    hA hgi hI (fun j hj => hI j (hC hj))
    (fun p _ j _ => line_kernel_cap I A C f g hAI p j dL K (hL p) hfA hK) hQ
  change lineBook I A C f g ^ 2 ≤ 2*lineGram I g*(2*dL*(K+1)*(4*A.card*D)) at hb
  calc
    _ ≤ 2*lineGram I g*(2*dL*(K+1)*(4*A.card*D)) := hb
    _ = _ := by ring

theorem frozen_both_book_bounds (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (D K dP dL : ℕ)
    (hP : ∀ p : P, (I.filter (fun a => a.1 = p)).card ≤ dP)
    (hL : ∀ l : L, (I.filter (fun a => a.2 = l)).card ≤ dL)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner I, (f a.val.1).card = 2)
    (hg : ∀ a : Owner I, (g a.val.2).card = 2) :
    let C := frozenCore I A f g D K
    pointBook I A C f g ^ 2 ≤ 16*dP*(K+1)*A.card*D*pointGram I f ∧
    lineBook I A C f g ^ 2 ≤ 16*dL*(K+1)*A.card*D*lineGram I g := by
  dsimp only
  have hCA := frozen_core_subset_full I A f g D K
  have hCl := frozen_core_subset_low I A f g D K
  have hD (z : X × Y) : degreeN (hostGraph (frozenCore I A f g D K) f g) z ≤ D :=
    le_trans (degree_mono _ _ (host_mono hCl f g) z) (low_host_degree_bound I f g D K z)
  have hK (a : Owner (frozenCore I A f g D K)) :
      degreeN (ownerGraph (frozenCore I A f g D K) f g) a ≤ K :=
    le_trans (owner_degree_mono hCl f g a)
      (low_owner_degree_bound I f g D K (ownerLift hCl a))
  exact ⟨point_book_bound I A _ f g hAI hCA dP D K hP hD hK hfi hgi hf hg,
    line_book_bound I A _ f g hAI hCA dL D K hL hD hK hfi hgi hf hg⟩

end Source

#print axioms mem_book_indices
#print axioms sum_book_indices
#print axioms index_pair_label
#print axioms forget_core_inj
#print axioms gram_target_sum
#print axioms first_factor_bound
#print axioms second_factor_bound
#print axioms weighted_book_bound
#print axioms mem_points
#print axioms mem_lines
#print axioms point_kernel_index_sum
#print axioms line_kernel_index_sum
#print axioms point_book_bound
#print axioms line_book_bound
#print axioms frozen_both_book_bounds
end Mathlab.GIO003.G6F16C
