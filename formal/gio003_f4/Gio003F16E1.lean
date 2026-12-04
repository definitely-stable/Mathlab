import Gio003F16D

/-! G6-F16-E1: literal first-inner blocker walks and their missing-middle
fibres. Both types use the actual unselected CORE fourth trace. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F16E1
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F12B
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13B
open Mathlab.GIO003.G6F13C1B Mathlab.GIO003.G6F13C2
open Mathlab.GIO003.G6F15B Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F16D

section Generic
variable {V : Type*} [Fintype V] [DecidableEq V]
abbrev Triple (V : Type*) := V × (V × V)
abbrev NamedWalk (V : Type*) := Sigma (fun _ : Triple V => V)

noncomputable def common (G : SimpleGraph V) (v z : V) : Finset V :=
  Finset.univ.filter (fun w => G.Adj v w ∧ G.Adj z w)

noncomputable def middle (G : SimpleGraph V) (ok : Triple V → V → Prop)
    (t : Triple V) : Finset V :=
  (common G t.2.1 t.2.2).filter (ok t)

noncomputable def projected (G : SimpleGraph V) (ok : Triple V → V → Prop) :
    Finset (Triple V) :=
  Finset.univ.filter (fun t => G.Adj t.1 t.2.1 ∧ (middle G ok t).Nonempty)

/-- One literal walk is (u,v,z) together with its actual middle w.
Only the projected triples, not these full walks, use book keys. -/
noncomputable def literalWalks (G : SimpleGraph V) (ok : Triple V → V → Prop) :
    Finset (NamedWalk V) :=
  (projected G ok).sigma (middle G ok)

theorem mem_projected (G : SimpleGraph V) (ok : Triple V → V → Prop)
    (t : Triple V) : t ∈ projected G ok ↔
      G.Adj t.1 t.2.1 ∧ ∃ w, G.Adj t.2.1 w ∧ G.Adj t.2.2 w ∧ ok t w := by
  classical
  simp [projected,middle,common,Finset.Nonempty,and_assoc]

theorem mem_literal_walks (G : SimpleGraph V) (ok : Triple V → V → Prop)
    (t : Triple V) (w : V) : (⟨t,w⟩ : NamedWalk V) ∈ literalWalks G ok ↔
      G.Adj t.1 t.2.1 ∧ G.Adj t.2.1 w ∧ G.Adj t.2.2 w ∧ ok t w := by
  classical
  constructor
  · intro h
    obtain ⟨ht,hw⟩ := Finset.mem_sigma.mp h
    exact ⟨((mem_projected G ok t).mp ht).1,
      by simpa [middle,common,and_assoc] using hw⟩
  · rintro ⟨h0,h1,h2,ho⟩
    exact Finset.mem_sigma.mpr ⟨(mem_projected G ok t).mpr ⟨h0,w,h1,h2,ho⟩,
      by simp [middle,common,h1,h2,ho]⟩

theorem literal_walk_card (G : SimpleGraph V) (ok : Triple V → V → Prop) :
    (literalWalks G ok).card = ∑ t ∈ projected G ok, (middle G ok t).card := by
  classical
  simp [literalWalks,Finset.card_sigma]

theorem middle_card_le_common (G : SimpleGraph V) (ok : Triple V → V → Prop)
    (t : Triple V) : (middle G ok t).card ≤ (common G t.2.1 t.2.2).card := by
  classical
  exact Finset.card_le_card (Finset.filter_subset _ _)

noncomputable def energyDomain (G : SimpleGraph V) : Finset ((V × V) × V) :=
  Finset.univ.filter (fun a => G.Adj a.1.1 a.2)

theorem projected_energy_bound (G : SimpleGraph V) (ok : Triple V → V → Prop)
    (D : ℕ) (hD : ∀ v, degreeN G v ≤ D) :
    (∑ t ∈ projected G ok, (common G t.2.1 t.2.2).card^2) ≤
      D * ∑ v : V, ∑ z : V, (common G v z).card^2 := by
  classical
  let S := projected G ok
  let W := energyDomain G
  let weight (a : (V × V) × V) := (common G a.1.1 a.1.2).card^2
  have hi : Set.InjOn (fun t : Triple V => (t.2,t.1)) (S : Set (Triple V)) := by
    intro t _ z _ h
    exact Prod.ext (congrArg Prod.snd h) (congrArg Prod.fst h)
  have he : (∑ t ∈ S, (common G t.2.1 t.2.2).card^2) ≤ ∑ a ∈ W, weight a := by
    apply Finset.sum_le_sum_of_injOn (fun t : Triple V => (t.2,t.1)) hi
    · intro a ha
      obtain ⟨t,ht,rfl⟩ := Finset.mem_image.mp ha
      have hh := ((mem_projected G ok t).mp ht).1.symm
      simp [W,energyDomain,hh]
    · intro t _
      exact le_rfl
    · intro a _ _
      exact Nat.zero_le _
  refine he.trans ?_
  have hpart : (∑ a ∈ W, weight a) =
      ∑ vz : V × V, (G.neighborFinset vz.1).card * (common G vz.1 vz.2).card^2 := by
    rw [Finset.sum_finset_product W (Finset.univ : Finset (V × V))
      (fun vz => G.neighborFinset vz.1)
      (by intro a; simp [W,energyDomain,G.mem_neighborFinset])]
    apply Finset.sum_congr rfl
    intro vz _
    simp [weight,Finset.sum_const,Nat.mul_comm]
  rw [hpart]
  calc
    _ ≤ ∑ vz : V × V, D * (common G vz.1 vz.2).card^2 := by
      apply Finset.sum_le_sum
      intro vz _
      apply Nat.mul_le_mul_right
      rw [G.card_neighborFinset_eq_degree,← degreeN_eq_degree]
      exact hD _
    _ = _ := by
      rw [← Finset.mul_sum]
      congr 1
      exact Fintype.sum_prod_type' (fun v z : V => (common G v z).card^2)

theorem literal_walk_square_bound (G : SimpleGraph V) (ok : Triple V → V → Prop)
    (D B : ℕ) (hD : ∀ v, degreeN G v ≤ D)
    (hB : (projected G ok).card ≤ B) :
    (literalWalks G ok).card^2 ≤
      B * (D * ∑ v : V, ∑ z : V, (common G v z).card^2) := by
  classical
  let S := projected G ok
  let m (t : Triple V) := (common G t.2.1 t.2.2).card
  have hs : (literalWalks G ok).card ≤ ∑ t ∈ S, m t := by
    rw [literal_walk_card]
    exact Finset.sum_le_sum (fun t _ => middle_card_le_common G ok t)
  have hc := Finset.sum_mul_sq_le_sq_mul_sq S (fun _ => (1 : ℕ)) m
  have hc' : (∑ t ∈ S, m t)^2 ≤ S.card * ∑ t ∈ S, (m t)^2 := by
    simpa using hc
  calc
    _ ≤ (∑ t ∈ S, m t)^2 := by
      simp only [pow_two]
      exact Nat.mul_le_mul hs hs
    _ ≤ _ := hc'
    _ ≤ _ := Nat.mul_le_mul hB (projected_energy_bound G ok D hD)

end Generic

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

theorem common_card_two_count (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (v z : X × Y) :
    ((common (hostGraph C f g) v z).card : ℝ) = twoCount C f g v z := by
  classical
  unfold common twoCount eligibleCount
  rw [Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
  simp only [Nat.cast_one]
  apply Finset.sum_congr rfl
  intro w _
  by_cases h1 : (hostGraph C f g).Adj v w <;>
    by_cases h2 : (hostGraph C f g).Adj z w <;> simp [twoWalkOK,h1,h2]

theorem common_energy_trace (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) :
    ((∑ v : X × Y, ∑ z : X × Y, (common (hostGraph C f g) v z).card^2 : ℕ) : ℝ) =
      Matrix.trace (realAdj (hostGraph C f g)^4) := by
  classical
  have h := symmetric_trace_even (realAdj (hostGraph C f g))
    (real_adj_symm (hostGraph C f g)) 2
  change Matrix.trace (realAdj (hostGraph C f g)^4) = _ at h
  rw [h]
  push_cast
  simp only [common_card_two_count,two_count_matrix]

/-- Original surviving threeflag projection, with clean outer symbols.
No completion of missing original flags. No uniqueness needed for this
upper bound; any witness satisfies the same named-key injection. -/
def cleanProjection (A : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (u z : X × Y) (p : P) (l : L) : Prop :=
  ∃ q r, p ≠ q ∧ l ≠ r ∧ (q,l) ∈ A ∧ (p,l) ∈ A ∧ (p,r) ∈ A ∧
    f q = {u.1,z.1} ∧ g r = {u.2,z.2} ∧
    u.1 ∉ f p ∧ z.1 ∉ f p ∧ u.2 ∉ g l ∧ z.2 ∉ g l

def firstPoint (A C : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (t : Triple (X × Y)) (w : X × Y) : Prop :=
  properHost C f g (seq3 t.1 t.2.2 (t.2.1,w)) ∧
    ∃ p l, cleanProjection A f g t.1 t.2.2 p l ∧ t.2.1.1 ∈ f p

def firstLine (A C : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (t : Triple (X × Y)) (w : X × Y) : Prop :=
  properHost C f g (seq3 t.1 t.2.2 (t.2.1,w)) ∧
    ∃ p l, cleanProjection A f g t.1 t.2.2 p l ∧ t.2.1.2 ∈ g l

theorem proper_outer_distinct (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (t : Triple (X × Y)) (w : X × Y)
    (h : properHost C f g (seq3 t.1 t.2.2 (t.2.1,w))) :
    t.2.2.1 ≠ t.1.1 ∧ t.2.2.2 ≠ t.1.2 := by
  constructor
  · intro he
    have hh : (seq3 t.1 t.2.2 (t.2.1,w) (3 : Fin 4)).1 =
        (seq3 t.1 t.2.2 (t.2.1,w) (0 : Fin 4)).1 := by simpa [seq3] using he
    exact (by decide : (3 : Fin 4) ≠ 0) (h.1 hh)
  · intro he
    have hh : (seq3 t.1 t.2.2 (t.2.1,w) (3 : Fin 4)).2 =
        (seq3 t.1 t.2.2 (t.2.1,w) (0 : Fin 4)).2 := by simpa [seq3] using he
    exact (by decide : (3 : Fin 4) ≠ 0) (h.2.1 hh)

theorem point_projected_witness (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (t : Triple (X × Y))
    (ht : t ∈ projected (hostGraph C f g) (firstPoint A C f g)) :
    pointWitness I A C f g t := by
  obtain ⟨h0,w,_,_,hp,p,l,hproj,hinner⟩ :=
    (mem_projected _ _ t).mp ht
  obtain ⟨q,r,hpq,_,hql,hpl,hpr,hq,hr,_,_,_,_⟩ := hproj
  obtain ⟨hx,hy,b,hb⟩ := h0
  obtain ⟨h3x,h3y⟩ := proper_outer_distinct C f g t w hp
  exact ⟨q,⟨(p,r),hpr⟩,b,(mem_points I q).mpr ⟨l,hAI hql⟩,
    ⟨hpq,l,hAI hpl,hAI hql⟩,hinner,hx,hy.symm,h3x,h3y,hb.1,hb.2,hq,hr⟩

def swapTriple (t : Triple (X × Y)) : Triple (Y × X) :=
  ((t.1.2,t.1.1),((t.2.1.2,t.2.1.1),(t.2.2.2,t.2.2.1)))

theorem swap_triple_injective : Function.Injective (swapTriple : Triple (X × Y) → Triple (Y × X)) := by
  intro t z h
  have he := congrArg (swapTriple : Triple (Y × X) → Triple (X × Y)) h
  simpa [swapTriple] using he

theorem line_projected_witness (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (t : Triple (X × Y))
    (ht : t ∈ projected (hostGraph C f g) (firstLine A C f g)) :
    lineWitness I A C f g (swapTriple t) := by
  obtain ⟨h0,w,_,_,hp,p,l,hproj,hinner⟩ :=
    (mem_projected _ _ t).mp ht
  obtain ⟨q,r,_,hlr,hql,hpl,hpr,hq,hr,_,_,_,_⟩ := hproj
  obtain ⟨hx,hy,b,hb⟩ := h0
  obtain ⟨h3x,h3y⟩ := proper_outer_distinct C f g t w hp
  exact ⟨r,⟨(q,l),hql⟩,b,(mem_lines I r).mpr ⟨p,hAI hpr⟩,
    ⟨hlr,p,hAI hpl,hAI hpr⟩,hinner,hy,hx.symm,h3y,h3x,hb.2,hb.1,hr,hq⟩

theorem first_point_projected_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) :
    (projected (hostGraph C f g) (firstPoint A C f g)).card ≤ pointBook I A C f g :=
  point_witness_triples_bound I A C f g _ (fun t ht => point_projected_witness I A C f g hAI t ht)

theorem first_line_projected_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) :
    (projected (hostGraph C f g) (firstLine A C f g)).card ≤ lineBook I A C f g := by
  classical
  let S := projected (hostGraph C f g) (firstLine A C f g)
  have hb : (S.image swapTriple).card ≤ lineBook I A C f g := by
    apply line_witness_triples_bound
    intro t ht
    obtain ⟨z,hz,rfl⟩ := Finset.mem_image.mp ht
    exact line_projected_witness I A C f g hAI z hz
  rw [Finset.card_image_of_injective _ swap_triple_injective] at hb
  exact hb

theorem first_point_walk_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (D : ℕ)
    (hD : ∀ v, degreeN (hostGraph C f g) v ≤ D) :
    ((literalWalks (hostGraph C f g) (firstPoint A C f g)).card : ℝ)^2 ≤
      (pointBook I A C f g : ℝ) * (D : ℝ) * Matrix.trace (realAdj (hostGraph C f g)^4) := by
  have hn := literal_walk_square_bound (hostGraph C f g) (firstPoint A C f g) D
    (pointBook I A C f g) hD (first_point_projected_bound I A C f g hAI)
  have hr : ((literalWalks (hostGraph C f g) (firstPoint A C f g)).card : ℝ)^2 ≤
      (pointBook I A C f g : ℝ) * ((D : ℝ) *
        ((∑ v : X × Y, ∑ z : X × Y, (common (hostGraph C f g) v z).card^2 : ℕ) : ℝ)) := by
    exact_mod_cast hn
  rw [common_energy_trace C f g,← mul_assoc] at hr
  exact hr

theorem first_line_walk_bound (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (D : ℕ)
    (hD : ∀ v, degreeN (hostGraph C f g) v ≤ D) :
    ((literalWalks (hostGraph C f g) (firstLine A C f g)).card : ℝ)^2 ≤
      (lineBook I A C f g : ℝ) * (D : ℝ) * Matrix.trace (realAdj (hostGraph C f g)^4) := by
  have hn := literal_walk_square_bound (hostGraph C f g) (firstLine A C f g) D
    (lineBook I A C f g) hD (first_line_projected_bound I A C f g hAI)
  have hr : ((literalWalks (hostGraph C f g) (firstLine A C f g)).card : ℝ)^2 ≤
      (lineBook I A C f g : ℝ) * ((D : ℝ) *
        ((∑ v : X × Y, ∑ z : X × Y, (common (hostGraph C f g) v z).card^2 : ℕ) : ℝ)) := by
    exact_mod_cast hn
  rw [common_energy_trace C f g,← mul_assoc] at hr
  exact hr

end Source

#print axioms mem_projected
#print axioms mem_literal_walks
#print axioms literal_walk_card
#print axioms middle_card_le_common
#print axioms projected_energy_bound
#print axioms literal_walk_square_bound
#print axioms common_card_two_count
#print axioms common_energy_trace
#print axioms proper_outer_distinct
#print axioms point_projected_witness
#print axioms swap_triple_injective
#print axioms line_projected_witness
#print axioms first_point_projected_bound
#print axioms first_line_projected_bound
#print axioms first_point_walk_bound
#print axioms first_line_walk_bound
end Mathlab.GIO003.G6F16E1
