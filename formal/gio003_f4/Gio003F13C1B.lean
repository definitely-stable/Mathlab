import Gio003F13C1
import Mathlib.Combinatorics.SimpleGraph.Walk.Operations

/-! G6-F13-C1b: the actual closed-sequence trace bridge and free
rotation/reversal classes of simple six-cycles. -/

set_option autoImplicit false
namespace Mathlab.GIO003.G6F13C1B

open scoped BigOperators
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13B Mathlab.GIO003.G6F13C1

section Trace
open scoped Fin.NatCast
variable {V : Type*} [Fintype V] [DecidableEq V]

/-- Build a genuine Mathlib walk by appending one actual edge. -/
def prefixWalk (G : SimpleGraph V) (a : ℕ → V)
    (ha : ∀ k, G.Adj (a k) (a (k+1))) :
    (n : ℕ) → G.Walk (a 0) (a n)
  | 0 => .nil
  | n+1 => (prefixWalk G a ha n).append (.cons (ha n) .nil)

theorem prefix_walk_length (G : SimpleGraph V) (a : ℕ → V)
    (ha : ∀ k, G.Adj (a k) (a (k+1))) (n : ℕ) :
    (prefixWalk G a ha n).length = n := by
  induction n with
  | zero => rfl
  | succ n ih =>
    simp [prefixWalk, SimpleGraph.Walk.length_append, ih]

theorem prefix_walk_get (G : SimpleGraph V) (a : ℕ → V)
    (ha : ∀ k, G.Adj (a k) (a (k+1))) (n k : ℕ) (hk : k ≤ n) :
    (prefixWalk G a ha n).getVert k = a k := by
  induction n generalizing k with
  | zero =>
    have h : k = 0 := by omega
    subst k
    rfl
  | succ n ih =>
    by_cases h : k ≤ n
    · change ((prefixWalk G a ha n).append
        (.cons (ha n) .nil)).getVert k = a k
      rw [SimpleGraph.Walk.getVert_append', prefix_walk_length,
        if_pos h]
      exact ih k h
    · have he : k = n+1 := by omega
      subst k
      have hl := prefix_walk_length G a ha (n+1)
      exact (prefixWalk G a ha (n+1)).getVert_of_length_le (by rw [hl])

theorem fin_cast_val {n : ℕ} [NeZero n] (i : Fin n) :
    (i.val : Fin n) = i := by
  apply Fin.ext
  simp [Fin.val_natCast, Nat.mod_eq_of_lt i.isLt]

theorem fin_cast_succ {n : ℕ} [NeZero n] (k : ℕ) :
    ((k+1 : ℕ) : Fin n) = (k : Fin n)+1 := by
  rw [Nat.cast_add, Nat.cast_one]

theorem fin_cast_self (n : ℕ) [NeZero n] : (n : Fin n) = 0 := by
  apply Fin.ext
  simp [Fin.val_natCast]

/-- Actual length-n closed walks, indexed by their starting vertex. -/
abbrev ClosedWalk (G : SimpleGraph V) (n : ℕ) :=
  Σ u : V, {p : G.Walk u u // p.length = n}

def walkSeq (G : SimpleGraph V) {n : ℕ} (p : ClosedWalk G n) :
    Fin n → V := fun i => p.2.val.getVert i.val

theorem walk_seq_closed (G : SimpleGraph V) {n : ℕ} [NeZero n]
    (p : ClosedWalk G n) : closedSeq G (walkSeq G p) := by
  intro i
  have hp := p.2.property
  have hi : i.val < p.2.val.length := by rw [hp]; exact i.isLt
  have ha := p.2.val.adj_getVert_succ hi
  change G.Adj (p.2.val.getVert i.val) (p.2.val.getVert (i+1).val)
  have he : ((i.val+1 : ℕ) : Fin n) = i+1 := by
    rw [fin_cast_succ, fin_cast_val]
  by_cases hlt : i.val+1 < n
  · have hv : (i+1).val = i.val+1 := by
      rw [← he, Fin.val_natCast, Nat.mod_eq_of_lt hlt]
    rw [hv]
    exact ha
  · have hn : i.val+1 = n := by omega
    have hz : i+1 = 0 := by rw [← he, hn, fin_cast_self]
    rw [hz]
    change G.Adj (p.2.val.getVert i.val) (p.2.val.getVert 0)
    rw [SimpleGraph.Walk.getVert_zero]
    have hend : p.2.val.getVert (i.val+1) = p.1 :=
      p.2.val.getVert_of_length_le (by rw [hp,hn])
    rw [hend] at ha
    exact ha

def walkToClosed (G : SimpleGraph V) (n : ℕ) [NeZero n]
    (p : ClosedWalk G n) : ↥(closedFinset G n) :=
  ⟨walkSeq G p, (mem_closed G _).mpr (walk_seq_closed G p)⟩

theorem walk_to_closed_injective (G : SimpleGraph V) (n : ℕ) [NeZero n] :
    Function.Injective (walkToClosed G n) := by
  rintro ⟨u,p⟩ ⟨v,q⟩ h
  have hn : 0 < n := Nat.pos_of_ne_zero (NeZero.ne n)
  have he := congrArg (fun z : ↥(closedFinset G n) => z.val ⟨0,hn⟩) h
  change p.val.getVert 0 = q.val.getVert 0 at he
  rw [SimpleGraph.Walk.getVert_zero, SimpleGraph.Walk.getVert_zero] at he
  subst v
  have hpq : p.val = q.val := by
    apply SimpleGraph.Walk.ext_getVert_le_length (p.property.trans q.property.symm)
    intro k hk
    by_cases hlt : k < n
    · have hh := congrArg (fun z : ↥(closedFinset G n) => z.val ⟨k,hlt⟩) h
      exact hh
    · have hkn : k = n := by rw [p.property] at hk; omega
      subst k
      calc
        p.val.getVert n = u := p.val.getVert_of_length_le (by rw [p.property])
        _ = q.val.getVert n := (q.val.getVert_of_length_le (by rw [q.property])).symm
  have hs : p = q := Subtype.ext hpq
  subst q
  rfl

theorem walk_to_closed_surjective (G : SimpleGraph V) (n : ℕ) [NeZero n] :
    Function.Surjective (walkToClosed G n) := by
  intro z
  let a : ℕ → V := fun k => z.val (k : Fin n)
  have hz := (mem_closed G z.val).mp z.property
  have ha (k : ℕ) : G.Adj (a k) (a (k+1)) := by
    change G.Adj (z.val (k : Fin n)) (z.val ((k+1 : ℕ) : Fin n))
    rw [fin_cast_succ]
    exact hz (k : Fin n)
  have he : a n = a 0 := by
    change z.val (n : Fin n) = z.val (0 : Fin n)
    rw [fin_cast_self]
  let p := (prefixWalk G a ha n).copy rfl he
  have hp : p.length = n := by
    dsimp [p]
    rw [SimpleGraph.Walk.length_copy, prefix_walk_length]
  refine ⟨⟨a 0,⟨p,hp⟩⟩,?_⟩
  apply Subtype.ext
  funext i
  change p.getVert i.val = z.val i
  dsimp [p]
  rw [SimpleGraph.Walk.getVert_copy, prefix_walk_get G a ha n i.val i.isLt.le]
  change z.val (i.val : Fin n) = z.val i
  rw [fin_cast_val]

/-- Cardinal equality with actual Mathlib walks, including all
noninjective walks and every choice of root. -/
theorem closed_card_walks (G : SimpleGraph V) [DecidableRel G.Adj]
    (n : ℕ) [NeZero n] :
    (closedFinset G n).card =
      ∑ u : V, Fintype.card {p : G.Walk u u // p.length = n} := by
  classical
  have e := Equiv.ofBijective (walkToClosed G n)
    ⟨walk_to_closed_injective G n, walk_to_closed_surjective G n⟩
  have h := Fintype.card_congr e
  rw [Fintype.card_sigma, Fintype.card_coe] at h
  exact h.symm

/-- Literal real adjacency trace of a finite simple graph. -/
noncomputable def realAdj (G : SimpleGraph V) : Matrix V V ℝ := by
  classical
  exact G.adjMatrix ℝ

theorem trace_closed_card (G : SimpleGraph V) (n : ℕ) [NeZero n] :
    Matrix.trace (realAdj G ^ n) = ((closedFinset G n).card : ℝ) := by
  classical
  unfold realAdj
  rw [closed_card_walks G n, Nat.cast_sum]
  simp only [Matrix.trace, Matrix.diag_apply]
  apply Finset.sum_congr rfl
  intro u _
  exact G.adjMatrix_pow_apply_eq_card_walk n u u

end Trace

section Cycles
variable {V : Type*} [Fintype V] [DecidableEq V]

/-- The twelve cyclic index permutations, with true meaning reverse. -/
def index6 (p : Fin 6 × Bool) (j : Fin 6) : Fin 6 :=
  if p.2 then p.1-j else p.1+j

def act6 (p : Fin 6 × Bool) (z : Fin 6 → V) : Fin 6 → V :=
  fun j => z (index6 p j)

theorem index6_injective (p : Fin 6 × Bool) : Function.Injective (index6 p) := by
  rcases p with ⟨i,b⟩
  cases b
  · intro j k h
    change i+j = i+k at h
    exact add_left_cancel h
  · intro j k h
    change i-j = i-k at h
    have he := congrArg (fun t : Fin 6 => i-t) h
    have h1 : i-(i-j) = j := by abel
    have h2 : i-(i-k) = k := by abel
    rw [h1,h2] at he
    exact he

theorem act6_closed (G : SimpleGraph V) (p : Fin 6 × Bool) (z : Fin 6 → V)
    (hz : closedSeq G z) : closedSeq G (act6 p z) := by
  rcases p with ⟨i,b⟩
  cases b
  · exact rotation_closed G i z hz
  · intro j
    change G.Adj (z (i-j)) (z (i-(j+1)))
    have he : i-(j+1)+1 = i-j := by abel
    have h := hz (i-(j+1))
    rw [he] at h
    exact h.symm

theorem act6_rooted (G : SimpleGraph V) (p : Fin 6 × Bool) (z : Fin 6 → V)
    (hz : z ∈ rootedSix G) : act6 p z ∈ rootedSix G := by
  obtain ⟨hw,hi⟩ := (mem_rooted_six G z).mp hz
  exact (mem_rooted_six G _).mpr
    ⟨act6_closed G p z hw,hi.comp (index6_injective p)⟩

theorem index6_distinct (p q : Fin 6 × Bool)
    (h0 : index6 p 0 = index6 q 0) (h1 : index6 p 1 = index6 q 1) : p = q := by
  rcases p with ⟨i,b⟩
  rcases q with ⟨k,c⟩
  have he : i = k := by
    cases b <;> cases c <;> simpa [index6] using h0
  subst k
  have hn : i+1 ≠ i-1 := by
    intro h
    have hh := congrArg (fun t : Fin 6 => t-i) h
    have hL : i+1-i = 1 := by abel
    have hR : i-1-i = -1 := by abel
    rw [hL,hR] at hh
    exact (by decide : (1 : Fin 6) ≠ -1) hh
  cases b <;> cases c
  · rfl
  · exact (hn h1).elim
  · exact (hn h1.symm).elim
  · rfl

theorem act6_parameter_injective (z : Fin 6 → V) (hz : Function.Injective z) :
    Function.Injective (fun p : Fin 6 × Bool => act6 p z) := by
  intro p q h
  apply index6_distinct
  · exact hz (congrFun h 0)
  · exact hz (congrFun h 1)

def compose6 (p q : Fin 6 × Bool) : Fin 6 × Bool :=
  (index6 p q.1, p.2 != q.2)

theorem index6_compose (p q : Fin 6 × Bool) (j : Fin 6) :
    index6 p (index6 q j) = index6 (compose6 p q) j := by
  rcases p with ⟨i,b⟩
  rcases q with ⟨k,c⟩
  cases b <;> cases c <;> simp [index6,compose6] <;> abel

theorem act6_compose (p q : Fin 6 × Bool) (z : Fin 6 → V) :
    act6 q (act6 p z) = act6 (compose6 p q) z := by
  funext j
  change z (index6 p (index6 q j)) = z (index6 (compose6 p q) j)
  rw [index6_compose]

def inverse6 (p : Fin 6 × Bool) : Fin 6 × Bool :=
  (if p.2 then p.1 else -p.1,p.2)

theorem act6_inverse (p : Fin 6 × Bool) (z : Fin 6 → V) :
    act6 (inverse6 p) (act6 p z) = z := by
  funext j
  rcases p with ⟨i,b⟩
  change z (index6 (i,b) (index6 (inverse6 (i,b)) j)) = z j
  congr 1
  cases b <;> simp [index6,inverse6] <;> abel

theorem act6_identity (z : Fin 6 → V) : act6 (0,false) z = z := by
  funext j
  simp [act6,index6]

/-- A class is the full finite orbit, NOT the set of six vertices.
Different cyclic orders on the same vertex set need not coincide. -/
noncomputable def cycleOrbit (z : Fin 6 → V) : Finset (Fin 6 → V) := by
  classical
  exact Finset.univ.image (fun p : Fin 6 × Bool => act6 p z)

theorem mem_orbit (z w : Fin 6 → V) :
    w ∈ cycleOrbit z ↔ ∃ p : Fin 6 × Bool, act6 p z = w := by
  classical
  simp [cycleOrbit]

theorem self_mem_orbit (z : Fin 6 → V) : z ∈ cycleOrbit z :=
  (mem_orbit z z).mpr ⟨(0,false),act6_identity z⟩

theorem orbit_card (z : Fin 6 → V) (hz : Function.Injective z) :
    (cycleOrbit z).card = 12 := by
  classical
  unfold cycleOrbit
  rw [Finset.card_image_of_injective _ (act6_parameter_injective z hz)]
  simp

theorem orbit_eq_of_mem (z w : Fin 6 → V) (h : w ∈ cycleOrbit z) :
    cycleOrbit w = cycleOrbit z := by
  classical
  obtain ⟨p,hp⟩ := (mem_orbit z w).mp h
  subst w
  ext t
  constructor
  · intro ht
    obtain ⟨q,hq⟩ := (mem_orbit _ t).mp ht
    exact (mem_orbit z t).mpr ⟨compose6 p q,(act6_compose p q z).symm.trans hq⟩
  · intro ht
    obtain ⟨q,hq⟩ := (mem_orbit z t).mp ht
    apply (mem_orbit _ t).mpr
    refine ⟨compose6 (inverse6 p) q,?_⟩
    rw [← act6_compose,act6_inverse]
    exact hq

theorem orbit_subset_rooted (G : SimpleGraph V) (z : Fin 6 → V)
    (hz : z ∈ rootedSix G) : cycleOrbit z ⊆ rootedSix G := by
  intro w hw
  obtain ⟨p,hp⟩ := (mem_orbit z w).mp hw
  rw [← hp]
  exact act6_rooted G p z hz

noncomputable def cycleClasses (G : SimpleGraph V) :
    Finset (Finset (Fin 6 → V)) := by
  classical
  exact (rootedSix G).image cycleOrbit

theorem class_card (G : SimpleGraph V) (c : Finset (Fin 6 → V))
    (hc : c ∈ cycleClasses G) : c.card = 12 := by
  classical
  unfold cycleClasses at hc
  obtain ⟨z,hz,hzc⟩ := Finset.mem_image.mp hc
  rw [← hzc]
  exact orbit_card z ((mem_rooted_six G z).mp hz).2

theorem classes_disjoint (G : SimpleGraph V) :
    ((cycleClasses G : Finset (Finset (Fin 6 → V))) :
      Set (Finset (Fin 6 → V))).PairwiseDisjoint id := by
  classical
  intro c hc d hd hne
  apply Finset.disjoint_left.mpr
  intro w hw hdw
  change c ∈ cycleClasses G at hc
  change d ∈ cycleClasses G at hd
  unfold cycleClasses at hc hd
  obtain ⟨z,hz,hzc⟩ := Finset.mem_image.mp hc
  obtain ⟨t,ht,htd⟩ := Finset.mem_image.mp hd
  rw [← hzc] at hw
  rw [← htd] at hdw
  exact hne (hzc.symm.trans ((orbit_eq_of_mem z w hw).symm.trans
    ((orbit_eq_of_mem t w hdw).trans htd)))

theorem classes_union (G : SimpleGraph V) :
    (cycleClasses G).biUnion id = rootedSix G := by
  classical
  ext z
  constructor
  · intro hz
    obtain ⟨c,hc,hzc⟩ := Finset.mem_biUnion.mp hz
    unfold cycleClasses at hc
    obtain ⟨w,hw,he⟩ := Finset.mem_image.mp hc
    exact orbit_subset_rooted G w hw (by simpa only [id,← he] using hzc)
  · intro hz
    have hc : cycleOrbit z ∈ cycleClasses G := by
      unfold cycleClasses
      exact Finset.mem_image.mpr ⟨z,hz,rfl⟩
    exact Finset.mem_biUnion.mpr ⟨cycleOrbit z,hc,self_mem_orbit z⟩

/-- Genuine unoriented cycle count as cardinality of distinct
rotation/reversal classes of injective cyclic sequences. -/
theorem rooted_six_card_exact (G : SimpleGraph V) :
    (rootedSix G).card = 12 * (cycleClasses G).card := by
  classical
  rw [← classes_union G, Finset.card_biUnion (classes_disjoint G)]
  calc
    _ = ∑ _c ∈ cycleClasses G, 12 := by
      apply Finset.sum_congr rfl
      intro c hc
      exact class_card G c hc
    _ = _ := by simp [Nat.mul_comm]

theorem trace_six_bound (G : SimpleGraph V) (color : V → Bool)
    (hc : ∀ {u v}, G.Adj u v → color u ≠ color v)
    (D : ℕ) (hD : ∀ v, degreeN G v ≤ D) :
    Matrix.trace (realAdj G ^ 6) ≤
      12 * ((cycleClasses G).card : ℝ) +
        6 * (D : ℝ) * Matrix.trace (realAdj G ^ 4) := by
  rw [trace_closed_card G 6, trace_closed_card G 4]
  have h := rooted_closed_six_bound G color hc D hD
  rw [rooted_six_card_exact G] at h
  exact_mod_cast h

end Cycles

section Source
open Mathlab.GIO003.G6F12B

variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- The bound concerns precisely the random matrix of F13-B, not a
surrogate graph. The degree cap and coloring are inherited proofs. -/
theorem frozen_selected_trace_six_bound (I A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (D K : ℕ)
    (ω : Sample (X := X) (Y := Y) (frozenCore I A f g D K)) :
    let C := frozenCore I A f g D K
    Matrix.trace (sampledAdj C f g ω ^ 6) ≤
      12 * ((cycleClasses (physicalGraph C f g ω)).card : ℝ) +
        6 * (D : ℝ) * Matrix.trace (sampledAdj C f g ω ^ 4) := by
  dsimp only
  have h := trace_six_bound (physicalGraph (frozenCore I A f g D K) f g ω)
    (fun v => Mathlab.GIO003.G6F11.bit (ω.2.1 v.1))
    (fun h => (physical_graph_two_cuts _ f g ω _ _ h).1)
    D (frozen_core_degree_bounds I A f g D K ω).2.1
  exact h

end Source

#print axioms prefix_walk_length
#print axioms prefix_walk_get
#print axioms fin_cast_val
#print axioms fin_cast_succ
#print axioms fin_cast_self
#print axioms walk_seq_closed
#print axioms walk_to_closed_injective
#print axioms walk_to_closed_surjective
#print axioms closed_card_walks
#print axioms trace_closed_card
#print axioms index6_injective
#print axioms act6_closed
#print axioms act6_rooted
#print axioms index6_distinct
#print axioms act6_parameter_injective
#print axioms index6_compose
#print axioms act6_compose
#print axioms act6_inverse
#print axioms act6_identity
#print axioms mem_orbit
#print axioms self_mem_orbit
#print axioms orbit_card
#print axioms orbit_eq_of_mem
#print axioms orbit_subset_rooted
#print axioms class_card
#print axioms classes_disjoint
#print axioms classes_union
#print axioms rooted_six_card_exact
#print axioms trace_six_bound
#print axioms frozen_selected_trace_six_bound

end Mathlab.GIO003.G6F13C1B
