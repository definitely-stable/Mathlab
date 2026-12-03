import Gio003F14C
import Mathlib.Combinatorics.SimpleGraph.DegreeSum

/-! G6-F15-A. Literal unselected CORE two-walk coordinate returns.
No selector, source girth, regularity or PSD premise. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F15A

open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F14A

section Pair
variable {U : Type*} [DecidableEq U]

theorem pair_at_member (S : Finset U) (v : U) (hS : S.card = 2)
    (hv : v ∈ S) : ∃ w, w ≠ v ∧ S = {w,v} := by
  obtain ⟨a,b,hab,he⟩ := Finset.card_eq_two.mp hS
  rw [he] at hv
  simp only [Finset.mem_insert, Finset.mem_singleton] at hv
  rcases hv with hv | hv
  · subst v
    exact ⟨b,hab.symm,he.trans (Finset.pair_comm _ _)⟩
  · subst v
    exact ⟨a,hab,he⟩

theorem distinct_pair_inter_card (S T : Finset U)
    (hS : S.card = 2) (hT : T.card = 2) (hne : S ≠ T) :
    (S ∩ T).card = if ∃ v, v ∈ S ∧ v ∈ T then 1 else 0 := by
  classical
  by_cases h : ∃ v, v ∈ S ∧ v ∈ T
  · rw [if_pos h]
    obtain ⟨v,hvS,hvT⟩ := h
    obtain ⟨u,hu,heS⟩ := pair_at_member S v hS hvS
    obtain ⟨w,hw,heT⟩ := pair_at_member T v hT hvT
    have huw : u ≠ w := by
      intro he
      exact hne (heS.trans ((congrArg (fun z : U => ({z,v} : Finset U)) he).trans heT.symm))
    have he : S ∩ T = {v} := by
      rw [heS,heT]
      ext z
      simp only [Finset.mem_inter, Finset.mem_insert, Finset.mem_singleton]
      constructor
      · rintro ⟨hz, hz'⟩
        rcases hz with hz | hz
        · rcases hz' with hz' | hz'
          · exact (huw (hz.symm.trans hz')).elim
          · exact hz'
        · exact hz
      · intro hz
        exact ⟨Or.inr hz,Or.inr hz⟩
    rw [he]
    simp
  · rw [if_neg h]
    apply Finset.card_eq_zero.mpr
    apply Finset.eq_empty_iff_forall_notMem.mpr
    intro v hv
    exact h ⟨v,Finset.mem_inter.mp hv⟩
end Pair

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

abbrev Walk2 (X Y : Type*) := (X × Y) × ((X × Y) × (X × Y))

/-- The second edge is written w--v, equivalent to v--w by symmetry.
Both edges use the actual unselected hostGraph. -/
def typedReturn (side : Bool) (u w : X × Y) : Prop :=
  if side then u.1 = w.1 else u.2 = w.2

noncomputable def literalReturns (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (side : Bool) : Finset (Walk2 X Y) := by
  classical
  exact Finset.univ.filter (fun t => (hostGraph C f g).Adj t.1 t.2.1 ∧
    (hostGraph C f g).Adj t.2.2 t.2.1 ∧ typedReturn side t.1 t.2.2)

theorem mem_literal_returns (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool) (t : Walk2 X Y) :
    t ∈ literalReturns C f g side ↔
      (hostGraph C f g).Adj t.1 t.2.1 ∧
      (hostGraph C f g).Adj t.2.2 t.2.1 ∧ typedReturn side t.1 t.2.2 := by
  classical
  simp [literalReturns]

/-- Partition by the ordered ORIGINAL owners of the two edges. -/
noncomputable def ownerWalks (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (side : Bool)
    (a b : Owner C) : Finset (Walk2 X Y) := by
  classical
  exact (literalReturns C f g side).filter (fun t =>
    labelsMatch C f g a t.1 t.2.1 ∧ labelsMatch C f g b t.2.2 t.2.1)

theorem mem_owner_walks (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool) (a b : Owner C) (t : Walk2 X Y) :
    t ∈ ownerWalks C f g side a b ↔
      ((hostGraph C f g).Adj t.1 t.2.1 ∧
       (hostGraph C f g).Adj t.2.2 t.2.1 ∧ typedReturn side t.1 t.2.2) ∧
      labelsMatch C f g a t.1 t.2.1 ∧ labelsMatch C f g b t.2.2 t.2.1 := by
  classical
  simp only [ownerWalks, Finset.mem_filter, mem_literal_returns]

/-- In a two-element rectangle the opposite corner exists and is
unique. The endpoint must differ in BOTH coordinates. -/
theorem corner_has_edge (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (a : Owner C) (v : X × Y)
    (hf : (f a.val.1).card = 2) (hg : (g a.val.2).card = 2)
    (hx : v.1 ∈ f a.val.1) (hy : v.2 ∈ g a.val.2) :
    ∃ u : X × Y, (hostGraph C f g).Adj u v ∧ labelsMatch C f g a u v := by
  obtain ⟨x,hxne,hfx⟩ := pair_at_member (f a.val.1) v.1 hf hx
  obtain ⟨y,hyne,hgy⟩ := pair_at_member (g a.val.2) v.2 hg hy
  exact ⟨(x,y),⟨hxne,hyne,a,hfx,hgy⟩,hfx,hgy⟩

theorem opposite_corner_unique (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (a : Owner C) (u v w : X × Y)
    (hu : (hostGraph C f g).Adj u v)
    (ha : labelsMatch C f g a u v) (hb : labelsMatch C f g a w v) :
    u = w := by
  exact Prod.ext
    (shared_middle_cancel hu.1 ((ha.1.symm.trans hb.1).trans (Finset.pair_comm _ _)))
    (shared_middle_cancel hu.2.1 ((ha.2.symm.trans hb.2).trans (Finset.pair_comm _ _)))

/-- A typed return is exactly equality of the corresponding original
factor, conditional on actual adjacent corners and pair labels. -/
theorem typed_return_iff_factor (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool) (a b : Owner C) (u v w : X × Y)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hu : (hostGraph C f g).Adj u v)
    (ha : labelsMatch C f g a u v) (hb : labelsMatch C f g b w v) :
    typedReturn side u w ↔
      (if side then a.val.1 = b.val.1 else a.val.2 = b.val.2) := by
  cases side
  · change u.2 = w.2 ↔ a.val.2 = b.val.2
    constructor
    · intro he
      exact hgi (ha.2.trans ((congrArg (fun y : Y => ({y,v.2} : Finset Y)) he).trans hb.2.symm))
    · intro he
      exact shared_middle_cancel hu.2.1
        ((ha.2.symm.trans ((congrArg g he).trans hb.2)).trans (Finset.pair_comm _ _))
  · change u.1 = w.1 ↔ a.val.1 = b.val.1
    constructor
    · intro he
      exact hfi (ha.1.trans ((congrArg (fun x : X => ({x,v.1} : Finset X)) he).trans hb.1.symm))
    · intro he
      exact shared_middle_cancel hu.1
        ((ha.1.symm.trans ((congrArg f he).trans hb.1)).trans (Finset.pair_comm _ _))

/-- The literal middle corners for this ordered pair of owners.
An empty intersection gives no paths, even if a factor agrees. -/
noncomputable def returnMiddles (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool) (a b : Owner C) : Finset (X × Y) := by
  classical
  exact if (if side then a.val.1 = b.val.1 else a.val.2 = b.val.2) then
    (f a.val.1 ∩ f b.val.1).product (g a.val.2 ∩ g b.val.2) else ∅

theorem mem_return_middles (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool) (a b : Owner C) (v : X × Y) :
    v ∈ returnMiddles C f g side a b ↔
      (if side then a.val.1 = b.val.1 else a.val.2 = b.val.2) ∧
      (v.1 ∈ f a.val.1 ∧ v.1 ∈ f b.val.1) ∧
      (v.2 ∈ g a.val.2 ∧ v.2 ∈ g b.val.2) := by
  classical
  cases side
  · by_cases h : a.val.2 = b.val.2 <;>
      simp [returnMiddles, h, Finset.mem_product, Finset.mem_inter]
  · by_cases h : a.val.1 = b.val.1 <;>
      simp [returnMiddles, h, Finset.mem_product, Finset.mem_inter]

/-- Actual ordered walks are in bijection with their middle corners
for fixed original owners. No counting by a surrogate walk graph. -/
theorem owner_walks_card (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool) (a b : Owner C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    (ownerWalks C f g side a b).card = (returnMiddles C f g side a b).card := by
  classical
  apply Finset.card_bij (fun t _ => t.2.1)
  · intro t ht
    obtain ⟨⟨hu,hw,hr⟩,ha,hb⟩ := (mem_owner_walks C f g side a b t).mp ht
    apply (mem_return_middles C f g side a b t.2.1).mpr
    exact ⟨(typed_return_iff_factor C f g side a b _ _ _ hfi hgi hu ha hb).mp hr,
      ⟨by rw [ha.1]; simp,by rw [hb.1]; simp⟩,
      ⟨by rw [ha.2]; simp,by rw [hb.2]; simp⟩⟩
  · intro t ht t' ht' he
    rcases t with ⟨u,v,w⟩
    rcases t' with ⟨u',v',w'⟩
    change v = v' at he
    subst v'
    obtain ⟨⟨hu,hw,_⟩,ha,hb⟩ := (mem_owner_walks C f g side a b (u,v,w)).mp ht
    obtain ⟨_,ha',hb'⟩ := (mem_owner_walks C f g side a b (u',v,w')).mp ht'
    exact Prod.ext (opposite_corner_unique C f g a u v u' hu ha ha')
      (Prod.ext rfl (opposite_corner_unique C f g b w v w' hw hb hb'))
  · intro v hv
    obtain ⟨he,⟨hxa,hxb⟩,⟨hya,hyb⟩⟩ :=
      (mem_return_middles C f g side a b v).mp hv
    obtain ⟨u,hu,ha⟩ := corner_has_edge C f g a v (hf a) (hg a) hxa hya
    obtain ⟨w,hw,hb⟩ := corner_has_edge C f g b v (hf b) (hg b) hxb hyb
    refine ⟨(u,v,w),(mem_owner_walks C f g side a b (u,v,w)).mpr ?_,rfl⟩
    exact ⟨⟨hu,hw,(typed_return_iff_factor C f g side a b u v w hfi hgi hu ha hb).mpr he⟩,ha,hb⟩

/-- Distinct original ordered-owner fibers are disjoint, and their
union is every literal typed return. -/
theorem literal_returns_union (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool) :
    literalReturns C f g side =
      (Finset.univ : Finset (Owner C × Owner C)).biUnion
        (fun ab => ownerWalks C f g side ab.1 ab.2) := by
  classical
  ext t
  rw [mem_literal_returns,Finset.mem_biUnion]
  constructor
  · rintro ⟨hu,hw,hr⟩
    have hu' := hu
    have hw' := hw
    obtain ⟨_,_,a,ha⟩ := hu'
    obtain ⟨_,_,b,hb⟩ := hw'
    refine ⟨(a,b),Finset.mem_univ _,(mem_owner_walks C f g side a b t).mpr ?_⟩
    exact ⟨⟨hu,hw,hr⟩,ha,hb⟩
  · rintro ⟨ab,_,ht⟩
    exact ((mem_owner_walks C f g side ab.1 ab.2 t).mp ht).1

theorem literal_returns_card_sum (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (side : Bool)
    (hfi : Function.Injective f) (hgi : Function.Injective g) :
    (literalReturns C f g side).card =
      ∑ ab : Owner C × Owner C, (ownerWalks C f g side ab.1 ab.2).card := by
  classical
  rw [literal_returns_union C f g side]
  apply Finset.card_biUnion
  intro ab _ cd _ hne
  apply Finset.disjoint_left.mpr
  intro t ht ht'
  obtain ⟨_,ha,hb⟩ := (mem_owner_walks C f g side ab.1 ab.2 t).mp ht
  obtain ⟨_,hc,hd⟩ := (mem_owner_walks C f g side cd.1 cd.2 t).mp ht'
  exact hne (Prod.ext
    (physical_edge_owner_unique C f g hfi hgi ab.1 cd.1 _ _ ha hc)
    (physical_edge_owner_unique C f g hfi hgi ab.2 cd.2 _ _ hb hd))

/-- Per ordered owner pair: same owner gives four middle corners
per type, a genuine conflict gives two in precisely one type. -/
theorem ordered_pair_return_count (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (a b : Owner C)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    (returnMiddles C f g true a b).card + (returnMiddles C f g false a b).card =
      (if a = b then 8 else 0) + (if (ownerGraph C f g).Adj a b then 2 else 0) := by
  classical
  by_cases hab : a = b
  · subst b
    have hn : ¬ (ownerGraph C f g).Adj a a := fun h => h.1 rfl
    simp [returnMiddles,hf a,hg a,hn]
  · by_cases hp : a.val.1 = b.val.1
    · have hl : a.val.2 ≠ b.val.2 := fun he => hab (Subtype.ext (Prod.ext hp he))
      have hc := distinct_pair_inter_card (g a.val.2) (g b.val.2) (hg a) (hg b)
        (fun he => hl (hgi he))
      by_cases hs : ∃ y, y ∈ g a.val.2 ∧ y ∈ g b.val.2
      · have ha : (ownerGraph C f g).Adj a b := ⟨hab,Or.inl ⟨hp,hs⟩⟩
        have hcard : (g a.val.2 ∩ g b.val.2).card = 1 := by simpa [hs] using hc
        simp [returnMiddles,hp,hl,hab,ha,hcard,hf a,hf b]
      · have ha : ¬ (ownerGraph C f g).Adj a b := by
          intro h
          rcases h.2 with h | h
          · exact hs h.2
          · exact hl h.1
        have hcard : (g a.val.2 ∩ g b.val.2).card = 0 := by simpa [hs] using hc
        simp [returnMiddles,hp,hl,hab,ha,hcard,hf a,hf b]
    · by_cases hl : a.val.2 = b.val.2
      · have hc := distinct_pair_inter_card (f a.val.1) (f b.val.1) (hf a) (hf b)
          (fun he => hp (hfi he))
        by_cases hs : ∃ x, x ∈ f a.val.1 ∧ x ∈ f b.val.1
        · have ha : (ownerGraph C f g).Adj a b := ⟨hab,Or.inr ⟨hl,hs⟩⟩
          have hcard : (f a.val.1 ∩ f b.val.1).card = 1 := by simpa [hs] using hc
          simp [returnMiddles,hp,hl,hab,ha,hcard,hg a,hg b]
        · have ha : ¬ (ownerGraph C f g).Adj a b := by
            intro h
            rcases h.2 with h | h
            · exact hp h.1
            · exact hs h.2
          have hcard : (f a.val.1 ∩ f b.val.1).card = 0 := by simpa [hs] using hc
          simp [returnMiddles,hp,hl,hab,ha,hcard,hg a,hg b]
      · have ha : ¬ (ownerGraph C f g).Adj a b := by
          intro h
          rcases h.2 with h | h
          · exact hp h.1
          · exact hl h.1
        simp [returnMiddles,hp,hl,hab,ha]

theorem diagonal_owner_card (C : Finset (P × L)) :
    ((Finset.univ : Finset (Owner C × Owner C)).filter (fun ab => ab.1 = ab.2)).card =
      C.card := by
  classical
  rw [← Fintype.card_coe C, ← Finset.card_univ]
  apply Finset.card_bij (fun ab _ => ab.1)
  · intro ab hab
    exact Finset.mem_univ _
  · intro ab hab cd hcd he
    have ha := (Finset.mem_filter.mp hab).2
    have hc := (Finset.mem_filter.mp hcd).2
    exact Prod.ext he (ha.symm.trans (he.trans hc))
  · intro a ha
    exact ⟨(a,a),Finset.mem_filter.mpr ⟨Finset.mem_univ _,rfl⟩,rfl⟩

/-- F3 §6, exact ORIGINAL return identity, with actual Mathlib
unordered conflict edges (not directed conflict pairs). -/
theorem literal_coordinate_return_identity (C : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2) :
    (literalReturns C f g true).card + (literalReturns C f g false).card =
      8 * C.card + 4 * (ownerGraph C f g).edgeFinset.card := by
  classical
  rw [literal_returns_card_sum C f g true hfi hgi,
    literal_returns_card_sum C f g false hfi hgi, ← Finset.sum_add_distrib]
  calc
    _ = ∑ ab : Owner C × Owner C,
        ((if ab.1 = ab.2 then (8 : ℕ) else 0) +
         (if (ownerGraph C f g).Adj ab.1 ab.2 then (2 : ℕ) else 0)) := by
      apply Finset.sum_congr rfl
      intro ab _
      rw [owner_walks_card C f g true ab.1 ab.2 hfi hgi hf hg,
        owner_walks_card C f g false ab.1 ab.2 hfi hgi hf hg]
      exact ordered_pair_return_count C f g ab.1 ab.2 hfi hgi hf hg
    _ = _ := by
      rw [Finset.sum_add_distrib, ← Finset.sum_filter, ← Finset.sum_filter]
      simp only [Finset.sum_const, nsmul_eq_mul, Nat.cast_id]
      rw [diagonal_owner_card, ← (ownerGraph C f g).two_mul_card_edgeFinset]
      ring

end Source
#print axioms pair_at_member
#print axioms distinct_pair_inter_card
#print axioms mem_literal_returns
#print axioms mem_owner_walks
#print axioms corner_has_edge
#print axioms opposite_corner_unique
#print axioms typed_return_iff_factor
#print axioms mem_return_middles
#print axioms owner_walks_card
#print axioms literal_returns_union
#print axioms literal_returns_card_sum
#print axioms ordered_pair_return_count
#print axioms diagonal_owner_card
#print axioms literal_coordinate_return_identity
end Mathlab.GIO003.G6F15A
