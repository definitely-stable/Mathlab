import Gio003F18A2

/-! G6-F18-A3: literal three-role anchor charging, original deletion
loss and physical endpoint lifting. All charging counts on I. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F18A3
open scoped BigOperators Classical
open Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F17C2
open Mathlab.GIO003.G6F17C5 Mathlab.GIO003.G6F17E
open Mathlab.GIO003.G6F18A1 Mathlab.GIO003.G6F18A2

section Anchors
variable {P L : Type*} [DecidableEq P] [DecidableEq L]

noncomputable def otherPoints (I : Finset (P × L)) (a : P × L) : Finset P :=
  (onLine (points I) (sourceInc I) a.2).erase a.1
noncomputable def otherLines (I : Finset (P × L)) (a : P × L) : Finset L :=
  (incident (lines I) (sourceInc I) a.1).erase a.2

theorem mem_other_points (I : Finset (P × L)) (a : P × L) (q : P) :
    q ∈ otherPoints I a ↔ q ≠ a.1 ∧ (q,a.2) ∈ I := by
  classical
  constructor
  · intro h
    obtain ⟨hn,hm⟩ := Finset.mem_erase.mp h
    exact ⟨hn,(Finset.mem_filter.mp hm).2⟩
  · rintro ⟨hn,hm⟩
    exact Finset.mem_erase.mpr ⟨hn,Finset.mem_filter.mpr
      ⟨(mem_points I q).mpr ⟨a.2,hm⟩,hm⟩⟩

theorem mem_other_lines (I : Finset (P × L)) (a : P × L) (z : L) :
    z ∈ otherLines I a ↔ z ≠ a.2 ∧ (a.1,z) ∈ I := by
  classical
  constructor
  · intro h
    obtain ⟨hn,hm⟩ := Finset.mem_erase.mp h
    exact ⟨hn,(Finset.mem_filter.mp hm).2⟩
  · rintro ⟨hn,hm⟩
    exact Finset.mem_erase.mpr ⟨hn,Finset.mem_filter.mpr
      ⟨(mem_lines I z).mpr ⟨a.1,hm⟩,hm⟩⟩

theorem other_points_card (I : Finset (P × L)) (s : ℕ)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1)
    (a : P × L) (ha : a ∈ I) : (otherPoints I a).card=s := by
  classical
  have hp := (mem_points I a.1).mpr ⟨a.2,ha⟩
  have hl := (mem_lines I a.2).mpr ⟨a.1,ha⟩
  have hm : a.1 ∈ onLine (points I) (sourceInc I) a.2 :=
    Finset.mem_filter.mpr ⟨hp,ha⟩
  unfold otherPoints
  rw [Finset.card_erase_of_mem hm,he a.2 hl]
  omega

theorem other_lines_card (I : Finset (P × L)) (t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (a : P × L) (ha : a ∈ I) : (otherLines I a).card=t := by
  classical
  have hp := (mem_points I a.1).mpr ⟨a.2,ha⟩
  have hl := (mem_lines I a.2).mpr ⟨a.1,ha⟩
  have hm : a.2 ∈ incident (lines I) (sourceInc I) a.1 :=
    Finset.mem_filter.mpr ⟨hl,ha⟩
  unfold otherLines
  rw [Finset.card_erase_of_mem hm,hd a.1 hp]
  omega

noncomputable def leftAnchor (I : Finset (P × L)) (a : P × L) : Finset (P × L) :=
  (otherPoints I a).biUnion (fun p =>
    (otherLines I (p,a.2)).image (fun z => (a.1,z)))
noncomputable def rightAnchor (I : Finset (P × L)) (a : P × L) : Finset (P × L) :=
  (otherLines I a).biUnion (fun l =>
    (otherPoints I (a.1,l)).image (fun q => (q,a.2)))
noncomputable def allAnchors (I : Finset (P × L)) (a : P × L) : Finset (P × L) :=
  (leftAnchor I a ∪ projectionBucket I a) ∪ rightAnchor I a

theorem mem_left_anchor (I : Finset (P × L)) (a e : P × L) (ha : a ∈ I) :
    e ∈ leftAnchor I a ↔ e.1=a.1 ∧ ∃ p, sourceProjection I e.1 e.2 p a.2 := by
  classical
  constructor
  · intro h
    obtain ⟨p,hp,hm⟩ := Finset.mem_biUnion.mp h
    obtain ⟨z,hz,he⟩ := Finset.mem_image.mp hm
    obtain ⟨hne,hpl⟩ := (mem_other_points I a p).mp hp
    obtain ⟨hnz,hpz⟩ := (mem_other_lines I (p,a.2) z).mp hz
    have hq := congrArg (fun w : P × L => w.1) he
    change a.1=e.1 at hq
    have hl : z=e.2 := congrArg Prod.snd he
    refine ⟨hq.symm,p,?_⟩
    rw [← hq,← hl]
    exact ⟨hne.symm,hnz.symm,ha,hpl,hpz⟩
  · rintro ⟨hq,p,h⟩
    refine Finset.mem_biUnion.mpr ⟨p,(mem_other_points I a p).mpr
      ⟨by rw [← hq]; exact h.1.symm,h.2.2.2.1⟩,?_⟩
    exact Finset.mem_image.mpr ⟨e.2,(mem_other_lines I (p,a.2) e.2).mpr
      ⟨h.2.1.symm,h.2.2.2.2⟩,Prod.ext hq.symm rfl⟩

theorem mem_right_anchor (I : Finset (P × L)) (a e : P × L) (ha : a ∈ I) :
    e ∈ rightAnchor I a ↔ e.2=a.2 ∧ ∃ l, sourceProjection I e.1 e.2 a.1 l := by
  classical
  constructor
  · intro h
    obtain ⟨l,hl,hm⟩ := Finset.mem_biUnion.mp h
    obtain ⟨q,hq,he⟩ := Finset.mem_image.mp hm
    obtain ⟨hne,hpl⟩ := (mem_other_lines I a l).mp hl
    obtain ⟨hnq,hql⟩ := (mem_other_points I (a.1,l) q).mp hq
    have hp : q=e.1 := congrArg Prod.fst he
    have hz := congrArg (fun w : P × L => w.2) he
    change a.2=e.2 at hz
    refine ⟨hz.symm,l,?_⟩
    rw [← hp,← hz]
    exact ⟨hnq,hne,hql,hpl,ha⟩
  · rintro ⟨hz,l,h⟩
    refine Finset.mem_biUnion.mpr ⟨l,(mem_other_lines I a l).mpr
      ⟨by rw [← hz]; exact h.2.1,h.2.2.2.1⟩,?_⟩
    exact Finset.mem_image.mpr ⟨e.1,(mem_other_points I (a.1,l) e.1).mpr
      ⟨h.1,h.2.2.1⟩,Prod.ext rfl hz.symm⟩

theorem left_anchor_cap (I : Finset (P × L)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1)
    (a : P × L) (ha : a ∈ I) : (leftAnchor I a).card ≤ s*t := by
  classical
  unfold leftAnchor
  calc
    _ ≤ ∑ p ∈ otherPoints I a,((otherLines I (p,a.2)).image (fun z => (a.1,z))).card :=
      Finset.card_biUnion_le
    _ ≤ ∑ _p ∈ otherPoints I a,t := by
      apply Finset.sum_le_sum
      intro p hp
      exact Finset.card_image_le.trans (le_of_eq
        (other_lines_card I t hd (p,a.2) ((mem_other_points I a p).mp hp).2))
    _ = _ := by simp [other_points_card I s he a ha]

theorem right_anchor_cap (I : Finset (P × L)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1)
    (a : P × L) (ha : a ∈ I) : (rightAnchor I a).card ≤ s*t := by
  classical
  unfold rightAnchor
  calc
    _ ≤ ∑ l ∈ otherLines I a,((otherPoints I (a.1,l)).image (fun q => (q,a.2))).card :=
      Finset.card_biUnion_le
    _ ≤ ∑ _l ∈ otherLines I a,s := by
      apply Finset.sum_le_sum
      intro l hl
      exact Finset.card_image_le.trans (le_of_eq
        (other_points_card I s he (a.1,l) ((mem_other_lines I a l).mp hl).2))
    _ = _ := by simp [other_lines_card I t hd a ha,Nat.mul_comm]

theorem mem_all_anchors (I : Finset (P × L)) (a e : P × L) (ha : a ∈ I) :
    e ∈ allAnchors I a ↔ ∃ p l, sourceProjection I e.1 e.2 p l ∧
      (a=(e.1,l) ∨ a=(p,l) ∨ a=(p,e.2)) := by
  classical
  constructor
  · intro h
    rcases Finset.mem_union.mp h with h | h
    · rcases Finset.mem_union.mp h with h | h
      · obtain ⟨hq,p,hp⟩ := (mem_left_anchor I a e ha).mp h
        exact ⟨p,a.2,hp,Or.inl (Prod.ext hq.symm rfl)⟩
      · exact ⟨a.1,a.2,(mem_projection_bucket I a e ha).mp h,Or.inr (Or.inl rfl)⟩
    · obtain ⟨hz,l,hl⟩ := (mem_right_anchor I a e ha).mp h
      exact ⟨a.1,l,hl,Or.inr (Or.inr (Prod.ext rfl hz.symm))⟩
  · rintro ⟨p,l,h,hrole⟩
    rcases hrole with hrole | hrole | hrole
    · subst a
      exact Finset.mem_union.mpr (Or.inl (Finset.mem_union.mpr
        (Or.inl ((mem_left_anchor I (e.1,l) e ha).mpr ⟨rfl,p,h⟩))))
    · subst a
      exact Finset.mem_union.mpr (Or.inl (Finset.mem_union.mpr
        (Or.inr ((mem_projection_bucket I (p,l) e ha).mpr h))))
    · subst a
      exact Finset.mem_union.mpr (Or.inr ((mem_right_anchor I (p,e.2) e ha).mpr ⟨rfl,l,h⟩))

theorem anchor_extension_cap (I : Finset (P × L)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1)
    (a : P × L) (ha : a ∈ I) : (allAnchors I a).card ≤ 3*(s*t) := by
  classical
  unfold allAnchors
  have h1 := Finset.card_union_le (leftAnchor I a) (projectionBucket I a)
  have h2 := Finset.card_union_le (leftAnchor I a ∪ projectionBucket I a) (rightAnchor I a)
  have h3 := left_anchor_cap I s t hd he a ha
  have h4 := right_anchor_cap I s t hd he a ha
  have h5 := projection_bucket_card I s t hd he a ha
  omega

noncomputable def deletedEndpoints (I A : Finset (P × L)) : Finset (P × L) :=
  projectedEndpoints I \ projectedEndpoints A

/-- Lost availability is exactly the union of original projection
buckets touching a deleted flag, not a new geometrical defect. -/
theorem deleted_endpoints_exact (I A : Finset (P × L)) (hAI : A ⊆ I)
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I)) :
    deletedEndpoints I A = (I \ A).biUnion (allAnchors I) := by
  classical
  ext e
  constructor
  · intro hm
    obtain ⟨hI,hA⟩ := Finset.mem_sdiff.mp hm
    obtain ⟨p,l,h⟩ := (mem_projected_endpoints I e).mp hI
    by_cases h1 : (e.1,l) ∈ A
    · by_cases h2 : (p,l) ∈ A
      · by_cases h3 : (p,e.2) ∈ A
        · exact (hA ((mem_projected_endpoints A e).mpr
            ⟨p,l,h.1,h.2.1,h1,h2,h3⟩)).elim
        · exact Finset.mem_biUnion.mpr ⟨(p,e.2),
            Finset.mem_sdiff.mpr ⟨h.2.2.2.2,h3⟩,
            (mem_all_anchors I (p,e.2) e h.2.2.2.2).mpr ⟨p,l,h,Or.inr (Or.inr rfl)⟩⟩
      · exact Finset.mem_biUnion.mpr ⟨(p,l),
          Finset.mem_sdiff.mpr ⟨h.2.2.2.1,h2⟩,
          (mem_all_anchors I (p,l) e h.2.2.2.1).mpr ⟨p,l,h,Or.inr (Or.inl rfl)⟩⟩
    · exact Finset.mem_biUnion.mpr ⟨(e.1,l),
        Finset.mem_sdiff.mpr ⟨h.2.2.1,h1⟩,
        (mem_all_anchors I (e.1,l) e h.2.2.1).mpr ⟨p,l,h,Or.inl rfl⟩⟩
  · intro hm
    obtain ⟨a,ha,hm⟩ := Finset.mem_biUnion.mp hm
    obtain ⟨haI,haA⟩ := Finset.mem_sdiff.mp ha
    obtain ⟨p,l,h,hr⟩ := (mem_all_anchors I a e haI).mp hm
    refine Finset.mem_sdiff.mpr ⟨(mem_projected_endpoints I e).mpr ⟨p,l,h⟩,?_⟩
    intro heA
    obtain ⟨p',l',h'⟩ := (mem_projected_endpoints A e).mp heA
    have h'I : sourceProjection I e.1 e.2 p' l' :=
      ⟨h'.1,h'.2.1,hAI h'.2.2.1,hAI h'.2.2.2.1,hAI h'.2.2.2.2⟩
    obtain ⟨hp,hl⟩ := original_projection_unique I h4 h6 e.1 e.2 p p' l l' h h'I
    subst p'
    subst l'
    rcases hr with hr | hr | hr
    · exact haA (hr.symm ▸ h'.2.2.1)
    · exact haA (hr.symm ▸ h'.2.2.2.1)
    · exact haA (hr.symm ▸ h'.2.2.2.2)

theorem deleted_endpoint_cap (I A : Finset (P × L)) (hAI : A ⊆ I)
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1) :
    (deletedEndpoints I A).card ≤ 3*(s*t)*(I \ A).card := by
  classical
  rw [deleted_endpoints_exact I A hAI h4 h6]
  calc
    _ ≤ ∑ a ∈ I \ A,(allAnchors I a).card := Finset.card_biUnion_le
    _ ≤ ∑ _a ∈ I \ A,3*(s*t) := by
      apply Finset.sum_le_sum
      intro a ha
      exact anchor_extension_cap I s t hd he a (Finset.mem_sdiff.mp ha).1
    _ = _ := by simp [Nat.mul_comm]

end Anchors

section Corners
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y]

noncomputable def orderedPairs {U : Type*} [DecidableEq U] (S : Finset U) : Finset (U × U) :=
  S.biUnion (fun x => (S.erase x).image (fun y => (x,y)))

theorem mem_ordered_pairs {U : Type*} [DecidableEq U] (S : Finset U) (x y : U) :
    (x,y) ∈ orderedPairs S ↔ x ∈ S ∧ y ∈ S ∧ x ≠ y := by
  classical
  constructor
  · intro h
    obtain ⟨a,ha,hm⟩ := Finset.mem_biUnion.mp h
    obtain ⟨b,hb,he⟩ := Finset.mem_image.mp hm
    obtain ⟨hn,hbS⟩ := Finset.mem_erase.mp hb
    have hx : a=x := congrArg Prod.fst he
    have hy : b=y := congrArg Prod.snd he
    subst a
    subst b
    exact ⟨ha,hbS,hn.symm⟩
  · rintro ⟨hx,hy,hn⟩
    exact Finset.mem_biUnion.mpr ⟨x,hx,Finset.mem_image.mpr
      ⟨y,Finset.mem_erase.mpr ⟨hn.symm,hy⟩,rfl⟩⟩

theorem ordered_pair_cap {U : Type*} [DecidableEq U] (S : Finset U)
    (hS : S.card=2) : (orderedPairs S).card ≤ 2 := by
  classical
  unfold orderedPairs
  calc
    _ ≤ ∑ x ∈ S,((S.erase x).image (fun y => (x,y))).card := Finset.card_biUnion_le
    _ ≤ ∑ _x ∈ S,1 := by
      apply Finset.sum_le_sum
      intro x hx
      apply Finset.card_image_le.trans
      rw [Finset.card_erase_of_mem hx,hS] <;> decide
    _ = _ := by simp [hS]

noncomputable def cornerBucket (f : P → Finset X) (g : L → Finset Y) (e : P × L) :
    Finset ((X × Y) × (X × Y)) :=
  ((orderedPairs (f e.1)) ×ˢ (orderedPairs (g e.2))).image
    (fun a => ((a.1.1,a.2.1),(a.1.2,a.2.2)))

theorem mem_corner_bucket (f : P → Finset X) (g : L → Finset Y)
    (e : P × L) (u v : X × Y) :
    (u,v) ∈ cornerBucket f g e ↔
      u.1 ∈ f e.1 ∧ v.1 ∈ f e.1 ∧ u.1 ≠ v.1 ∧
      u.2 ∈ g e.2 ∧ v.2 ∈ g e.2 ∧ u.2 ≠ v.2 := by
  classical
  constructor
  · intro h
    obtain ⟨⟨⟨x,x'⟩,⟨y,y'⟩⟩,hm,he⟩ := Finset.mem_image.mp h
    obtain ⟨hx,hy⟩ := Finset.mem_product.mp hm
    have hu : (x,y)=u := congrArg Prod.fst he
    have hv : (x',y')=v := congrArg Prod.snd he
    subst u
    subst v
    obtain ⟨h1,h2,h3⟩ := (mem_ordered_pairs _ x x').mp hx
    obtain ⟨h4,h5,h6⟩ := (mem_ordered_pairs _ y y').mp hy
    exact ⟨h1,h2,h3,h4,h5,h6⟩
  · rintro ⟨h1,h2,h3,h4,h5,h6⟩
    exact Finset.mem_image.mpr ⟨((u.1,v.1),(u.2,v.2)),
      Finset.mem_product.mpr ⟨(mem_ordered_pairs _ _ _).mpr ⟨h1,h2,h3⟩,
        (mem_ordered_pairs _ _ _).mpr ⟨h4,h5,h6⟩⟩,rfl⟩

theorem corner_bucket_cap (f : P → Finset X) (g : L → Finset Y)
    (e : P × L) (hf : (f e.1).card=2) (hg : (g e.2).card=2) :
    (cornerBucket f g e).card ≤ 4 := by
  classical
  unfold cornerBucket
  apply Finset.card_image_le.trans
  rw [Finset.card_product]
  exact Nat.mul_le_mul (ordered_pair_cap _ hf) (ordered_pair_cap _ hg)

noncomputable def physicalEndpointLift (E : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : Finset ((X × Y) × (X × Y)) :=
  E.biUnion (cornerBucket f g)

theorem physical_lift_cap (E : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (hf : ∀ e ∈ E,(f e.1).card=2) (hg : ∀ e ∈ E,(g e.2).card=2) :
    (physicalEndpointLift E f g).card ≤ 4*E.card := by
  classical
  unfold physicalEndpointLift
  calc
    _ ≤ ∑ e ∈ E,(cornerBucket f g e).card := Finset.card_biUnion_le
    _ ≤ ∑ _e ∈ E,4 := Finset.sum_le_sum (fun e he => corner_bucket_cap f g e (hf e he) (hg e he))
    _ = _ := by simp [Nat.mul_comm]

theorem physical_deleted_endpoint_cap (I A : Finset (P × L)) (hAI : A ⊆ I)
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1)
    (f : P → Finset X) (g : L → Finset Y)
    (hf : ∀ p ∈ points I,(f p).card=2) (hg : ∀ l ∈ lines I,(g l).card=2) :
    (physicalEndpointLift (deletedEndpoints I A) f g).card ≤ 12*(s*t)*(I \ A).card := by
  classical
  have hs : ∀ e ∈ deletedEndpoints I A,e ∈ endpointUniverse I := by
    intro e he
    exact projection_subset_endpoints I (Finset.mem_sdiff.mp he).1
  have h := physical_lift_cap (deletedEndpoints I A) f g
    (fun e he => hf e.1 (Finset.mem_product.mp (hs e he)).1)
    (fun e he => hg e.2 (Finset.mem_product.mp (hs e he)).2)
  calc
    _ ≤ 4*(deletedEndpoints I A).card := h
    _ ≤ 4*(3*(s*t)*(I \ A).card) :=
      Nat.mul_le_mul_left 4 (deleted_endpoint_cap I A hAI h4 h6 s t hd he)
    _ = _ := by ring

end Corners

#print axioms mem_other_points
#print axioms mem_other_lines
#print axioms other_points_card
#print axioms other_lines_card
#print axioms mem_left_anchor
#print axioms mem_right_anchor
#print axioms left_anchor_cap
#print axioms right_anchor_cap
#print axioms mem_all_anchors
#print axioms anchor_extension_cap
#print axioms deleted_endpoints_exact
#print axioms deleted_endpoint_cap
#print axioms mem_ordered_pairs
#print axioms ordered_pair_cap
#print axioms mem_corner_bucket
#print axioms corner_bucket_cap
#print axioms physical_lift_cap
#print axioms physical_deleted_endpoint_cap
end Mathlab.GIO003.G6F18A3
