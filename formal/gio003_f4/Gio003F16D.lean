import Gio003F16C

/-! Literal original named book keys, their cardinality, and the
three-corner reconstruction. A triple does not include the middle
vertex v2. The source witness superset need not extend to a 3walk. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F16D
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F13A
open Mathlab.GIO003.G6F16A Mathlab.GIO003.G6F16C

section Generic
variable {U X Y V W : Type*} [DecidableEq U] [Fintype X] [DecidableEq X]
  [Fintype Y] [DecidableEq Y] [DecidableEq V] [DecidableEq W]

abbrev MixedChoice (Y V W : Type*) := Sigma (fun _ : Y => V × W)
abbrev NamedKey (U X Y V W : Type*) :=
  Sigma (fun _ : BookIndex U X => U × MixedChoice Y V W)
abbrev CornerTriple (X Y : Type*) := (X × Y) × ((X × Y) × (X × Y))

noncomputable def mixedChoices (a : Y → Finset V) (c : Y → Finset W) :
    Finset (MixedChoice Y V W) :=
  Finset.univ.sigma (fun y => a y ×ˢ c y)

theorem mixed_choices_card (a : Y → Finset V) (c : Y → Finset W) :
    (mixedChoices a c).card = mixedKernel (fun y => (a y).card) (fun y => (c y).card) := by
  classical
  simp [mixedChoices,mixedKernel,Finset.card_sigma,Finset.card_product]

noncomputable def namedKeys (RA RC : Finset U) (label : U → Finset X)
    (qs : U → X → Finset U) (a : U → Y → Finset V)
    (c : U → Y → Finset W) : Finset (NamedKey U X Y V W) :=
  (bookIndices RA RC label).sigma (fun i =>
    qs i.2.2.2 i.2.2.1 ×ˢ mixedChoices (a i.2.2.2) (c i.2.1))

theorem mem_named_keys (RA RC : Finset U) (label : U → Finset X)
    (qs : U → X → Finset U) (a : U → Y → Finset V)
    (c : U → Y → Finset W) (k : NamedKey U X Y V W) :
    k ∈ namedKeys RA RC label qs a c ↔
      k.1 ∈ bookIndices RA RC label ∧
      k.2.1 ∈ qs k.1.2.2.2 k.1.2.2.1 ∧
      k.2.2.2.1 ∈ a k.1.2.2.2 k.2.2.1 ∧
      k.2.2.2.2 ∈ c k.1.2.1 k.2.2.1 := by
  classical
  simp [namedKeys,mixedChoices,Finset.mem_product,and_assoc]

theorem named_keys_card (RA RC : Finset U) (label : U → Finset X)
    (qs : U → X → Finset U) (a : U → Y → Finset V)
    (c : U → Y → Finset W) :
    (namedKeys RA RC label qs a c).card =
      bookWeight RA RC label (fun p x => (qs p x).card)
        (fun p j => mixedKernel (fun y => (a p y).card) (fun y => (c j y).card)) := by
  classical
  simp [namedKeys,bookWeight,Finset.card_sigma,Finset.card_product,mixed_choices_card]

/-- Exact opposite coordinate recovery; no order on symbols is needed. -/
theorem pair_tail_unique {T : Type*} [DecidableEq T] (a b c d : T)
    (hab : a = b) (hca : c ≠ a) (h : ({a,c} : Finset T) = {b,d}) : c = d := by
  subst b
  have hm : c ∈ ({a,d} : Finset T) := by rw [← h]; simp
  simp only [Finset.mem_insert,Finset.mem_singleton] at hm
  exact hm.resolve_left hca

/-- A key fixes v0, the x of v1, and the opposite coordinates
from three actual labels. It does NOT fix the omitted v2. -/
def keyRealizes (label : U → Finset X) (labA : V → Finset Y)
    (labC : W → Finset Y) (k : NamedKey U X Y V W)
    (t : CornerTriple X Y) : Prop :=
  t.1 = (k.1.2.2.1,k.2.2.1) ∧
  t.2.1.1 = k.1.1 ∧
  t.2.1.2 ≠ t.1.2 ∧ t.2.2.1 ≠ t.1.1 ∧ t.2.2.2 ≠ t.1.2 ∧
  labC k.2.2.2.2 = {t.1.2,t.2.1.2} ∧
  label k.2.1 = {t.1.1,t.2.2.1} ∧
  labA k.2.2.2.1 = {t.1.2,t.2.2.2}

theorem key_realizes_unique (label : U → Finset X) (labA : V → Finset Y)
    (labC : W → Finset Y) (k : NamedKey U X Y V W)
    (t z : CornerTriple X Y) (ht : keyRealizes label labA labC k t)
    (hz : keyRealizes label labA labC k z) : t = z := by
  obtain ⟨ht0,ht1,hty,htx,htz,htC,htQ,htA⟩ := ht
  obtain ⟨hz0,hz1,_,_,_,hzC,hzQ,hzA⟩ := hz
  have h0 := ht0.trans hz0.symm
  have hx := congrArg Prod.fst h0
  have hy := congrArg Prod.snd h0
  have h1y := pair_tail_unique _ _ _ _ hy hty (htC.symm.trans hzC)
  have h3x := pair_tail_unique _ _ _ _ hx htx (htQ.symm.trans hzQ)
  have h3y := pair_tail_unique _ _ _ _ hy htz (htA.symm.trans hzA)
  exact Prod.ext h0 (Prod.ext (Prod.ext (ht1.trans hz1.symm) h1y) (Prod.ext h3x h3y))

/-- Existence of a real key for each DISTINCT triple suffices; no
uniqueness of the chosen key per triple and no injection of 3walks. -/
theorem triples_card_le_keys (S : Finset (CornerTriple X Y))
    (B : Finset (NamedKey U X Y V W))
    (label : U → Finset X) (labA : V → Finset Y) (labC : W → Finset Y)
    (h : ∀ t ∈ S, ∃ k ∈ B, keyRealizes label labA labC k t) :
    S.card ≤ B.card := by
  classical
  by_cases he : B.Nonempty
  · obtain ⟨k0,_⟩ := he
    let chooseKey (t : CornerTriple X Y) :=
      if ht : t ∈ S then Classical.choose (h t ht) else k0
    have hk (t : CornerTriple X Y) (ht : t ∈ S) :
        chooseKey t ∈ B ∧ keyRealizes label labA labC (chooseKey t) t := by
      simpa [chooseKey,ht] using Classical.choose_spec (h t ht)
    apply Finset.card_le_card_of_injOn chooseKey
    · intro t ht
      exact (hk t ht).1
    · intro t ht z hz eq
      apply key_realizes_unique label labA labC (chooseKey t) t z (hk t ht).2
      rw [eq]
      exact (hk z hz).2
  · have hs : S = ∅ := by
      apply Finset.not_nonempty_iff_eq_empty.mp
      rintro ⟨t,ht⟩
      obtain ⟨k,hk,_⟩ := h t ht
      exact he ⟨k,hk⟩
    simp [hs]

end Generic

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]


noncomputable def pointNamedKeys (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : Finset (NamedKey P X Y (Owner A) (Owner C)) :=
  namedKeys (points A) (points C) f
    (fun p x => (points I).filter (fun q => pointCollinear I p q ∧ x ∈ f q))
    (pointLayer A g) (pointLayer C g)

theorem point_named_keys_card (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : (pointNamedKeys I A C f g).card = pointBook I A C f g := by
  classical
  unfold pointNamedKeys
  rw [named_keys_card]
  rfl

/-- Superset of eligible first-inner blockers, oriented with the
point coordinate first. q is an original endpoint, a an actual FULL
anchor, b the actual CORE first edge. No invented projection. -/
def pointWitness (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (t : CornerTriple X Y) : Prop :=
  ∃ (q : P) (a : Owner A) (b : Owner C),
    q ∈ points I ∧ pointCollinear I a.val.1 q ∧ t.2.1.1 ∈ f a.val.1 ∧
    t.1.1 ≠ t.2.1.1 ∧ t.2.1.2 ≠ t.1.2 ∧
    t.2.2.1 ≠ t.1.1 ∧ t.2.2.2 ≠ t.1.2 ∧
    f b.val.1 = {t.1.1,t.2.1.1} ∧
    g b.val.2 = {t.1.2,t.2.1.2} ∧
    f q = {t.1.1,t.2.2.1} ∧
    g a.val.2 = {t.1.2,t.2.2.2}

theorem point_witness_has_key (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (t : CornerTriple X Y)
    (h : pointWitness I A C f g t) :
    ∃ k ∈ pointNamedKeys I A C f g,
      keyRealizes f (fun a : Owner A => g a.val.2)
        (fun b : Owner C => g b.val.2) k t := by
  classical
  obtain ⟨q,a,b,hq,hcol,hinner,hx,hy,hqx,hqy,hb1,hb2,hq1,ha2⟩ := h
  let k : NamedKey P X Y (Owner A) (Owner C) :=
    ⟨(t.2.1.1,b.val.1,t.1.1,a.val.1),(q,⟨t.1.2,(a,b)⟩)⟩
  refine ⟨k,?_,?_⟩
  · unfold pointNamedKeys
    apply (mem_named_keys _ _ _ _ _ _ k).mpr
    refine ⟨(mem_book_indices _ _ _ _).mpr ⟨?_,?_,?_,?_,hinner⟩,?_,?_,?_⟩
    · exact (mem_points C _).mpr ⟨b.val.2,b.property⟩
    · exact (mem_points A _).mpr ⟨a.val.2,a.property⟩
    · change t.2.1.1 ∈ f b.val.1
      rw [hb1]
      simp
    · change t.1.1 ∈ (f b.val.1).erase t.2.1.1
      rw [hb1]
      exact Finset.mem_erase.mpr ⟨hx,by simp⟩
    · change q ∈ (points I).filter (fun q => pointCollinear I a.val.1 q ∧ t.1.1 ∈ f q)
      exact Finset.mem_filter.mpr ⟨hq,hcol,by rw [hq1]; simp⟩
    · apply (mem_point_layer _ _ _ _ _).mpr
      refine ⟨rfl,?_⟩
      change t.1.2 ∈ g a.val.2
      rw [ha2]
      simp
    · apply (mem_point_layer _ _ _ _ _).mpr
      refine ⟨rfl,?_⟩
      change t.1.2 ∈ g b.val.2
      rw [hb2]
      simp
  · exact ⟨rfl,rfl,hy,hqx,hqy,hb2,hq1,ha2⟩

theorem point_witness_triples_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : Finset (CornerTriple X Y))
    (h : ∀ t ∈ S, pointWitness I A C f g t) : S.card ≤ pointBook I A C f g := by
  rw [← point_named_keys_card]
  exact triples_card_le_keys S (pointNamedKeys I A C f g) f
    (fun a : Owner A => g a.val.2) (fun b : Owner C => g b.val.2)
    (fun t ht => point_witness_has_key I A C f g t (h t ht))


noncomputable def lineNamedKeys (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : Finset (NamedKey L Y X (Owner A) (Owner C)) :=
  namedKeys (lines A) (lines C) g
    (fun p x => (lines I).filter (fun q => lineCollinear I p q ∧ x ∈ g q))
    (lineLayer A f) (lineLayer C f)

theorem line_named_keys_card (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : (lineNamedKeys I A C f g).card = lineBook I A C f g := by
  classical
  unfold lineNamedKeys
  rw [named_keys_card]
  rfl

/-- Superset of eligible first-inner blockers, oriented with the
line coordinate first. q is an original endpoint, a an actual FULL
anchor, b the actual CORE first edge. No invented projection. -/
def lineWitness (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (t : CornerTriple Y X) : Prop :=
  ∃ (q : L) (a : Owner A) (b : Owner C),
    q ∈ lines I ∧ lineCollinear I a.val.2 q ∧ t.2.1.1 ∈ g a.val.2 ∧
    t.1.1 ≠ t.2.1.1 ∧ t.2.1.2 ≠ t.1.2 ∧
    t.2.2.1 ≠ t.1.1 ∧ t.2.2.2 ≠ t.1.2 ∧
    g b.val.2 = {t.1.1,t.2.1.1} ∧
    f b.val.1 = {t.1.2,t.2.1.2} ∧
    g q = {t.1.1,t.2.2.1} ∧
    f a.val.1 = {t.1.2,t.2.2.2}

theorem line_witness_has_key (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (t : CornerTriple Y X)
    (h : lineWitness I A C f g t) :
    ∃ k ∈ lineNamedKeys I A C f g,
      keyRealizes g (fun a : Owner A => f a.val.1)
        (fun b : Owner C => f b.val.1) k t := by
  classical
  obtain ⟨q,a,b,hq,hcol,hinner,hx,hy,hqx,hqy,hb1,hb2,hq1,ha2⟩ := h
  let k : NamedKey L Y X (Owner A) (Owner C) :=
    ⟨(t.2.1.1,b.val.2,t.1.1,a.val.2),(q,⟨t.1.2,(a,b)⟩)⟩
  refine ⟨k,?_,?_⟩
  · unfold lineNamedKeys
    apply (mem_named_keys _ _ _ _ _ _ k).mpr
    refine ⟨(mem_book_indices _ _ _ _).mpr ⟨?_,?_,?_,?_,hinner⟩,?_,?_,?_⟩
    · exact (mem_lines C _).mpr ⟨b.val.1,b.property⟩
    · exact (mem_lines A _).mpr ⟨a.val.1,a.property⟩
    · change t.2.1.1 ∈ g b.val.2
      rw [hb1]
      simp
    · change t.1.1 ∈ (g b.val.2).erase t.2.1.1
      rw [hb1]
      exact Finset.mem_erase.mpr ⟨hx,by simp⟩
    · change q ∈ (lines I).filter (fun q => lineCollinear I a.val.2 q ∧ t.1.1 ∈ g q)
      exact Finset.mem_filter.mpr ⟨hq,hcol,by rw [hq1]; simp⟩
    · apply (mem_line_layer _ _ _ _ _).mpr
      refine ⟨rfl,?_⟩
      change t.1.2 ∈ f a.val.1
      rw [ha2]
      simp
    · apply (mem_line_layer _ _ _ _ _).mpr
      refine ⟨rfl,?_⟩
      change t.1.2 ∈ f b.val.1
      rw [hb2]
      simp
  · exact ⟨rfl,rfl,hy,hqx,hqy,hb2,hq1,ha2⟩

theorem line_witness_triples_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (S : Finset (CornerTriple Y X))
    (h : ∀ t ∈ S, lineWitness I A C f g t) : S.card ≤ lineBook I A C f g := by
  rw [← line_named_keys_card]
  exact triples_card_le_keys S (lineNamedKeys I A C f g) g
    (fun a : Owner A => f a.val.1) (fun b : Owner C => f b.val.1)
    (fun t ht => line_witness_has_key I A C f g t (h t ht))

end Source

#print axioms mixed_choices_card
#print axioms mem_named_keys
#print axioms named_keys_card
#print axioms pair_tail_unique
#print axioms key_realizes_unique
#print axioms triples_card_le_keys
#print axioms point_named_keys_card
#print axioms point_witness_has_key
#print axioms point_witness_triples_bound
#print axioms line_named_keys_card
#print axioms line_witness_has_key
#print axioms line_witness_triples_bound
end Mathlab.GIO003.G6F16D
