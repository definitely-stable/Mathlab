import Gio003F17C5
import Mathlib.Algebra.BigOperators.Group.Finset.Sigma

/-! G6-F17-D: exact original owner-conflict count, through the
literal two typed overlap masses. Only C4-freeness is needed for
the unique joins; no biregularity or spectral condition for the identity. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17D
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F13A
open Mathlab.GIO003.G6F15C Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F17C1
open Mathlab.GIO003.G6F17C2 Mathlab.GIO003.G6F17C3A

section Generic
variable {U V X T : Type*} [DecidableEq U] [DecidableEq V]
  [DecidableEq X] [Fintype X] [Fintype T] [DecidableEq T]

noncomputable def sidePairs (R : Finset U) (inc : U → V → Prop)
    (label : U → Finset X) : Finset (U × U) :=
  (R.product R).filter (fun a =>
    related inc a.1 a.2 ∧ (label a.1 ∩ label a.2).Nonempty)

noncomputable def sideArcs (row : T → U) (join : T → V)
    (label : U → Finset X) : Finset (T × T) :=
  ((Finset.univ : Finset T).product Finset.univ).filter (fun a =>
    row a.1 ≠ row a.2 ∧ join a.1 = join a.2 ∧
      (label (row a.1) ∩ label (row a.2)).Nonempty)

theorem filter_card_indicator {A : Type*} (S : Finset A) (p : A → Prop)
    [DecidablePred p] :
    ((S.filter p).card:ℝ) = ∑ a ∈ S, ind (p a) := by
  classical
  rw [Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
  simp only [Nat.cast_one]
  apply Finset.sum_congr rfl
  intro a _
  by_cases h : p a <;> simp [ind,h]

/-- Every distinct collinear pair contributes at most one symbol,
and contributes exactly one iff its intersection is nonempty. -/
theorem overlap_pair_card (R : Finset U) (inc : U → V → Prop)
    (label : U → Finset X) (hi : Function.Injective label)
    (hp : ∀ q ∈ R, (label q).card=2) :
    overlapMass R (related inc) label = ((sidePairs R inc label).card:ℝ) := by
  classical
  rw [overlap_pairing_exact,pairing_entries]
  unfold sidePairs
  rw [filter_card_indicator,Finset.product_eq_sprod,Finset.sum_product]
  apply Finset.sum_congr rfl
  intro q hq
  apply Finset.sum_congr rfl
  intro z hz
  by_cases h : related inc q z
  · rw [overlap_off_indicator R label hi hp q z hq hz h.1]
    simp [col,ind,h]
  · simp [col,ind,h]

/-- The actual ordered flag pairs project bijectively to the
collinear ordered factor pairs. All joins come from actual flags. -/
theorem side_arc_projection_card (R : Finset U) (inc : U → V → Prop)
    (row : T → U) (join : T → V) (label : U → Finset X)
    (h4 : NoFour inc) (hrow : ∀ a, row a ∈ R)
    (hinc : ∀ a, inc (row a) (join a))
    (hlift : ∀ q l, inc q l → ∃ a, row a=q ∧ join a=l)
    (hcoords : Function.Injective (fun a => (row a,join a))) :
    (sideArcs row join label).card = (sidePairs R inc label).card := by
  classical
  let proj : T × T → U × U := fun a => (row a.1,row a.2)
  have heq : (sideArcs row join label).image proj = sidePairs R inc label := by
    ext q
    constructor
    · intro hq
      obtain ⟨a,ha,he⟩ := Finset.mem_image.mp hq
      obtain ⟨_,hne,hj,hov⟩ := Finset.mem_filter.mp ha
      rw [← he]
      exact Finset.mem_filter.mpr ⟨Finset.mem_product.mpr ⟨hrow _,hrow _⟩,
        ⟨hne,join a.1,hinc a.1,by rw [hj]; exact hinc a.2⟩,hov⟩
    · intro hq
      obtain ⟨_,⟨hne,l,hql,hzl⟩,hov⟩ := Finset.mem_filter.mp hq
      obtain ⟨a,ha,hal⟩ := hlift q.1 l hql
      obtain ⟨b,hb,hbl⟩ := hlift q.2 l hzl
      refine Finset.mem_image.mpr ⟨(a,b),?_,Prod.ext ha hb⟩
      apply Finset.mem_filter.mpr
      refine ⟨Finset.mem_product.mpr ⟨Finset.mem_univ _,Finset.mem_univ _⟩,?_⟩
      change row a ≠ row b ∧ join a=join b ∧
        (label (row a) ∩ label (row b)).Nonempty
      rw [ha,hb,hal,hbl]
      exact ⟨hne,rfl,hov⟩
  have hi : Set.InjOn proj (sideArcs row join label) := by
    intro a ha b hb he
    obtain ⟨_,hne,hja,_⟩ := Finset.mem_filter.mp ha
    obtain ⟨_,_,hjb,_⟩ := Finset.mem_filter.mp hb
    have hq : row a.1 = row b.1 := congrArg Prod.fst he
    have hz : row a.2 = row b.2 := congrArg Prod.snd he
    have hj : join a.1 = join b.1 := by
      apply unique_join inc h4 (row a.1) (row a.2) (join a.1) (join b.1) hne
      · exact hinc a.1
      · rw [hja]; exact hinc a.2
      · rw [hq]; exact hinc b.1
      · rw [hz,hjb]; exact hinc b.2
    exact Prod.ext (hcoords (Prod.ext hq hj))
      (hcoords (Prod.ext hz (hja.symm.trans (hj.trans hjb))))
  calc
    _ = ((sideArcs row join label).image proj).card :=
      (Finset.card_image_of_injOn hi).symm
    _ = _ := congrArg Finset.card heq

end Generic

section Graph
variable {T : Type*} [Fintype T] [DecidableEq T]

noncomputable def graphArcs (G : SimpleGraph T) : Finset (T × T) :=
  ((Finset.univ : Finset T).product Finset.univ).filter (fun a => G.Adj a.1 a.2)

theorem graph_arc_card (G : SimpleGraph T) :
    ((graphArcs G).card:ℝ) = 2*(G.edgeFinset.card:ℝ) := by
  classical
  unfold graphArcs
  rw [filter_card_indicator,Finset.product_eq_sprod,Finset.sum_product]
  change (∑ a : T, ∑ b : T, edge G a b) = _
  rw [Finset.sum_comm]
  simp_rw [edge_degree,degreeN_eq_degree]
  rw [← Nat.cast_sum,G.sum_degrees_eq_twice_card_edges]
  push_cast <;> ring

end Graph

section Typed
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

noncomputable def pointArcs (I : Finset (P × L)) (f : P → Finset X) :
    Finset (Owner I × Owner I) :=
  sideArcs (fun a : Owner I => a.val.1) (fun a => a.val.2) f

noncomputable def lineArcs (I : Finset (P × L)) (g : L → Finset Y) :
    Finset (Owner I × Owner I) :=
  sideArcs (fun a : Owner I => a.val.2) (fun a => a.val.1) g

theorem owner_arc_partition (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    graphArcs (ownerGraph I f g) = pointArcs I f ∪ lineArcs I g := by
  classical
  ext a
  simp only [graphArcs,pointArcs,lineArcs,sideArcs,Finset.mem_filter,
    Finset.product_eq_sprod,Finset.mem_product,Finset.mem_univ,true_and,Finset.mem_union]
  change (a.1 ≠ a.2 ∧
    ((a.1.val.1=a.2.val.1 ∧ ∃ y, y ∈ g a.1.val.2 ∧ y ∈ g a.2.val.2) ∨
     (a.1.val.2=a.2.val.2 ∧ ∃ x, x ∈ f a.1.val.1 ∧ x ∈ f a.2.val.1))) ↔ _
  constructor
  · rintro ⟨hne,⟨hp,y,hy,hy'⟩ | ⟨hl,x,hx,hx'⟩⟩
    · right
      exact ⟨fun h => hne (Subtype.ext (Prod.ext hp h)),hp,
        ⟨y,Finset.mem_inter.mpr ⟨hy,hy'⟩⟩⟩
    · left
      exact ⟨fun h => hne (Subtype.ext (Prod.ext h hl)),hl,
        ⟨x,Finset.mem_inter.mpr ⟨hx,hx'⟩⟩⟩
  · rintro (⟨hp,hl,x,hx⟩ | ⟨hl,hp,y,hy⟩)
    · exact ⟨fun h => hp (congrArg (fun z : Owner I => z.val.1) h),
        Or.inr ⟨hl,x,(Finset.mem_inter.mp hx).1,(Finset.mem_inter.mp hx).2⟩⟩
    · exact ⟨fun h => hl (congrArg (fun z : Owner I => z.val.2) h),
        Or.inl ⟨hp,y,(Finset.mem_inter.mp hy).1,(Finset.mem_inter.mp hy).2⟩⟩

theorem typed_arcs_disjoint (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : Disjoint (pointArcs I f) (lineArcs I g) := by
  classical
  apply Finset.disjoint_left.mpr
  intro a ha hb
  obtain ⟨_,hne,_,_⟩ := Finset.mem_filter.mp ha
  obtain ⟨_,_,he,_⟩ := Finset.mem_filter.mp hb
  exact hne he

theorem point_arc_overlap (I : Finset (P × L)) (f : P → Finset X)
    (h4 : NoFour (sourceInc I)) (hi : Function.Injective f)
    (hp : ∀ p ∈ points I, (f p).card=2) :
    ((pointArcs I f).card:ℝ) = overlapMass (points I) (pointCollinear I) f := by
  have h := side_arc_projection_card (points I) (sourceInc I)
    (fun a : Owner I => a.val.1) (fun a => a.val.2) f h4
    (fun a => (mem_points I a.val.1).mpr ⟨a.val.2,a.property⟩)
    (fun a => a.property)
    (fun p l h => ⟨⟨(p,l),h⟩,rfl,rfl⟩)
    (fun _ _ h => Subtype.ext h)
  unfold pointArcs
  rw [h]
  exact (overlap_pair_card (points I) (sourceInc I) f hi hp).symm

theorem line_arc_overlap (I : Finset (P × L)) (g : L → Finset Y)
    (h4 : NoFour (sourceInc I)) (hi : Function.Injective g)
    (hp : ∀ l ∈ lines I, (g l).card=2) :
    ((lineArcs I g).card:ℝ) = overlapMass (lines I) (lineCollinear I) g := by
  have h := side_arc_projection_card (lines I) (fun l p => sourceInc I p l)
    (fun a : Owner I => a.val.2) (fun a => a.val.1) g (no_four_dual _ h4)
    (fun a => (mem_lines I a.val.2).mpr ⟨a.val.1,a.property⟩)
    (fun a => a.property)
    (fun l p h => ⟨⟨(p,l),h⟩,rfl,rfl⟩)
    (fun _ _ h => Subtype.ext (Prod.ext (congrArg Prod.snd h) (congrArg Prod.fst h)))
  unfold lineArcs
  rw [h]
  exact (overlap_pair_card (lines I) (fun l p => sourceInc I p l) g hi hp).symm

/-- Literal original ownerGraph, not a separately defined conflict
counter. Each undirected edge contributes exactly two orientations. -/
theorem original_conflict_exact (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (h4 : NoFour (sourceInc I))
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ p ∈ points I, (f p).card=2) (hg : ∀ l ∈ lines I, (g l).card=2) :
    2*((ownerGraph I f g).edgeFinset.card:ℝ) =
      overlapMass (points I) (pointCollinear I) f+
      overlapMass (lines I) (lineCollinear I) g := by
  classical
  rw [← graph_arc_card,owner_arc_partition,
    Finset.card_union_of_disjoint (typed_arcs_disjoint I f g),Nat.cast_add,
    point_arc_overlap I f h4 hfi hf,line_arc_overlap I g h4 hgi hg]

theorem original_conflict_budget (I : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (h4 : NoFour (sourceInc I))
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ p ∈ points I, (f p).card=2) (hg : ∀ l ∈ lines I, (g l).card=2)
    (j0 r : ℝ)
    (hP : overlapMass (points I) (pointCollinear I) f ≤ 2*j0*r^4)
    (hL : overlapMass (lines I) (lineCollinear I) g ≤ 2*j0*r^4) :
    ((ownerGraph I f g).edgeFinset.card:ℝ) ≤ (2*j0)*r^4 := by
  have he := original_conflict_exact I f g h4 hfi hgi hf hg
  linarith only [he,hP,hL]

end Typed

#print axioms filter_card_indicator
#print axioms overlap_pair_card
#print axioms side_arc_projection_card
#print axioms graph_arc_card
#print axioms owner_arc_partition
#print axioms typed_arcs_disjoint
#print axioms point_arc_overlap
#print axioms line_arc_overlap
#print axioms original_conflict_exact
#print axioms original_conflict_budget
end Mathlab.GIO003.G6F17D
