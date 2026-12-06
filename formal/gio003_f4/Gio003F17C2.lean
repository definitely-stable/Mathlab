import Gio003F17C1

/-! G6-F17-C2: literal original incidence C4/C6 restrictions imply
the common-neighbor envelope needed by F17-C1, on both source types. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17C2
open scoped BigOperators Classical
open Mathlab.GIO003.G6F15C Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F17C1

section Generic
variable {U V : Type*} [DecidableEq U] [DecidableEq V]

/-- Literal forbidden simple alternating incidence 4-cycle. -/
def NoFour (inc : U → V → Prop) : Prop :=
  ∀ p q l m, p ≠ q → l ≠ m →
    inc p l → inc q l → inc p m → inc q m → False

/-- Literal forbidden simple alternating incidence 6-cycle. -/
def NoSix (inc : U → V → Prop) : Prop :=
  ∀ p q z l m n, p ≠ q → q ≠ z → p ≠ z →
    l ≠ m → m ≠ n → l ≠ n →
    inc p l → inc q l → inc q m → inc z m → inc z n → inc p n → False

def related (inc : U → V → Prop) (p q : U) : Prop :=
  p ≠ q ∧ ∃ l, inc p l ∧ inc q l

noncomputable def incident (S : Finset V) (inc : U → V → Prop) (p : U) : Finset V :=
  S.filter (inc p)

noncomputable def onLine (R : Finset U) (inc : U → V → Prop) (l : V) : Finset U :=
  R.filter (fun p => inc p l)

noncomputable def commonRows (R : Finset U) (inc : U → V → Prop) (q z : U) :
    Finset U :=
  R.filter (fun p => related inc p q ∧ related inc p z)

theorem no_four_dual (inc : U → V → Prop) (h : NoFour inc) :
    NoFour (fun l p => inc p l) := by
  intro l m p q hlm hpq hpl hpm hql hqm
  exact h p q l m hpq hlm hpl hql hpm hqm

theorem no_six_dual (inc : U → V → Prop) (h : NoSix inc) :
    NoSix (fun l p => inc p l) := by
  intro l m n p q z hlm hmn hln hpq hqz hpz hpl hpm hqm hqn hzn hzl
  exact h p q z m n l hpq hqz hpz hmn hln.symm hlm.symm hpm hqm hqn hzn hzl hpl

theorem unique_join (inc : U → V → Prop) (h4 : NoFour inc)
    (p q : U) (l m : V) (hpq : p ≠ q)
    (hpl : inc p l) (hql : inc q l) (hpm : inc p m) (hqm : inc q m) :
    l = m := by
  by_contra hne
  exact h4 p q l m hpq hne hpl hql hpm hqm

theorem common_kernel_card (R : Finset U) (inc : U → V → Prop) (q z : U) :
    commonKernel R (related inc) q z = ((commonRows R inc q z).card:ℝ) := by
  classical
  unfold commonKernel commonRows
  rw [Finset.card_eq_sum_ones,Nat.cast_sum,Finset.sum_filter]
  apply Finset.sum_congr rfl
  intro p _
  by_cases hq : related inc p q <;> by_cases hz : related inc p z <;>
    simp [col,ind,hq,hz]

/-- The diagonal estimate needs only incidence degree caps. -/
theorem diagonal_common_cap (R : Finset U) (S : Finset V) (inc : U → V → Prop)
    (hs : ∀ p l, inc p l → l ∈ S)
    (s t : ℕ)
    (hd : ∀ p ∈ R, (incident S inc p).card ≤ t+1)
    (he : ∀ l ∈ S, (onLine R inc l).card ≤ s+1)
    (q : U) (hq : q ∈ R) :
    (commonRows R inc q q).card ≤ (t+1)*s := by
  classical
  let L := incident S inc q
  let T (l : V) := (onLine R inc l).erase q
  have hsub : commonRows R inc q q ⊆ L.biUnion T := by
    intro p hp
    obtain ⟨hpR,hpQ,_⟩ := Finset.mem_filter.mp hp
    obtain ⟨hne,l,hpl,hql⟩ := hpQ
    apply Finset.mem_biUnion.mpr
    refine ⟨l,Finset.mem_filter.mpr ⟨hs q l hql,hql⟩,?_⟩
    exact Finset.mem_erase.mpr ⟨hne,Finset.mem_filter.mpr ⟨hpR,hpl⟩⟩
  have hT (l : V) (hl : l ∈ L) : (T l).card ≤ s := by
    obtain ⟨hlS,hql⟩ := Finset.mem_filter.mp hl
    have hm : q ∈ onLine R inc l := Finset.mem_filter.mpr ⟨hq,hql⟩
    have h := he l hlS
    dsimp only [T]
    rw [Finset.card_erase_of_mem hm]
    omega
  calc
    _ ≤ (L.biUnion T).card := Finset.card_le_card hsub
    _ ≤ ∑ l ∈ L, (T l).card := Finset.card_biUnion_le
    _ ≤ ∑ _l ∈ L, s := Finset.sum_le_sum hT
    _ = L.card*s := by simp
    _ ≤ (t+1)*s := Nat.mul_le_mul_right s (hd q hq)

/-- Three distinct pairwise collinear points lie on the same line.
Otherwise their three joins form a forbidden simple C6. -/
theorem triangle_on_join (inc : U → V → Prop) (h4 : NoFour inc)
    (h6 : NoSix inc) (q z p : U) (l : V)
    (hqz : q ≠ z) (hql : inc q l) (hzl : inc z l)
    (hpq : related inc p q) (hpz : related inc p z) : inc p l := by
  obtain ⟨hpqn,a,hpa,hqa⟩ := hpq
  obtain ⟨hpzn,b,hpb,hzb⟩ := hpz
  by_cases hal : a = l
  · simpa [hal] using hpa
  by_cases hbl : b = l
  · simpa [hbl] using hpb
  by_cases hab : a = b
  · have hza : inc z a := by simpa [hab] using hzb
    exact (hal (unique_join inc h4 q z a l hqz hqa hza hql hzl)).elim
  exact (h6 q z p l b a hqz hpzn.symm hpqn.symm
    (Ne.symm hbl) (Ne.symm hab) (Ne.symm hal) hql hzl hzb hpb hpa hqa).elim

theorem adjacent_common_cap (R : Finset U) (S : Finset V) (inc : U → V → Prop)
    (h4 : NoFour inc) (h6 : NoSix inc) (hs : ∀ p l, inc p l → l ∈ S)
    (s : ℕ) (he : ∀ l ∈ S, (onLine R inc l).card ≤ s+1)
    (q z : U) (hq : q ∈ R) (hz : z ∈ R) (hrel : related inc q z) :
    (commonRows R inc q z).card ≤ s-1 := by
  classical
  obtain ⟨hne,l,hql,hzl⟩ := hrel
  have hqL : q ∈ onLine R inc l := Finset.mem_filter.mpr ⟨hq,hql⟩
  have hzL : z ∈ onLine R inc l := Finset.mem_filter.mpr ⟨hz,hzl⟩
  have hzE : z ∈ (onLine R inc l).erase q := Finset.mem_erase.mpr ⟨hne.symm,hzL⟩
  have hsub : commonRows R inc q z ⊆ ((onLine R inc l).erase q).erase z := by
    intro p hp
    obtain ⟨hpR,hpq,hpz⟩ := Finset.mem_filter.mp hp
    exact Finset.mem_erase.mpr ⟨hpz.1,Finset.mem_erase.mpr ⟨hpq.1,
      Finset.mem_filter.mpr ⟨hpR,triangle_on_join inc h4 h6 q z p l hne hql hzl hpq hpz⟩⟩⟩
  have hc := Finset.card_le_card hsub
  rw [Finset.card_erase_of_mem hzE,Finset.card_erase_of_mem hqL] at hc
  have hd := he l (hs q l hql)
  omega

/-- A noncollinear point z sees at most one point of a line through q.
Two such points would give an incidence C4 or C6. -/
theorem nonadjacent_join_injective (inc : U → V → Prop)
    (h4 : NoFour inc) (h6 : NoSix inc) (q z p w : U) (l : V)
    (hne : q ≠ z) (hn : ¬ related inc q z)
    (hql : inc q l) (hpl : inc p l) (hwl : inc w l)
    (hpz : related inc p z) (hwz : related inc w z) : p = w := by
  obtain ⟨hpzn,a,hpa,hza⟩ := hpz
  obtain ⟨hwzn,b,hwb,hzb⟩ := hwz
  have hzl : ¬ inc z l := fun hz => hn ⟨hne,l,hql,hz⟩
  have hal : a ≠ l := fun he => hzl (he ▸ hza)
  have hbl : b ≠ l := fun he => hzl (he ▸ hzb)
  by_contra hpw
  by_cases hab : a = b
  · have hwa : inc w a := by simpa [hab] using hwb
    exact h4 p w l a hpw hal.symm hpl hwl hpa hwa
  · exact h6 p z w a b l hpzn hwzn.symm hpw hab hbl hal
      hpa hza hzb hwb hwl hpl

theorem nonadjacent_common_cap (R : Finset U) (S : Finset V) (inc : U → V → Prop)
    (h4 : NoFour inc) (h6 : NoSix inc) (hs : ∀ p l, inc p l → l ∈ S)
    (t : ℕ) (hd : ∀ p ∈ R, (incident S inc p).card ≤ t+1)
    (q z : U) (hq : q ∈ R) (hne : q ≠ z) (hn : ¬ related inc q z) :
    (commonRows R inc q z).card ≤ t+1 := by
  classical
  let T := commonRows R inc q z
  have hex (p : U) (hp : p ∈ T) : ∃ l, inc q l ∧ inc p l := by
    obtain ⟨_,⟨_,l,hpl,hql⟩,_⟩ := Finset.mem_filter.mp hp
    exact ⟨l,hql,hpl⟩
  by_cases hT : T.Nonempty
  · obtain ⟨p0,hp0⟩ := hT
    let join (p : U) : V := if h : p ∈ T then Classical.choose (hex p h)
      else Classical.choose (hex p0 hp0)
    have hj (p : U) (hp : p ∈ T) : inc q (join p) ∧ inc p (join p) := by
      dsimp only [join]
      rw [dif_pos hp]
      exact Classical.choose_spec (hex p hp)
    have hc : T.card ≤ (incident S inc q).card := by
      apply Finset.card_le_card_of_injOn join
      · intro p hp
        exact Finset.mem_filter.mpr ⟨hs q (join p) (hj p hp).1,(hj p hp).1⟩
      · intro p hp w hw heq
        have hpz := (Finset.mem_filter.mp hp).2.2
        have hwz := (Finset.mem_filter.mp hw).2.2
        exact nonadjacent_join_injective inc h4 h6 q z p w (join p)
          hne hn (hj p hp).1 (hj p hp).2 (by rw [heq]; exact (hj w hw).2) hpz hwz
    exact hc.trans (hd q hq)
  · have he : T = ∅ := Finset.not_nonempty_iff_eq_empty.mp hT
    change T.card ≤ t+1
    simp [he]

/-- Direct common-neighbor envelope, sufficient for the F3 Gram bound.
No defect-matrix equality or source completion is needed. -/
theorem common_kernel_envelope (R : Finset U) (S : Finset V) (inc : U → V → Prop)
    (h4 : NoFour inc) (h6 : NoSix inc) (hs : ∀ p l, inc p l → l ∈ S)
    (s t : ℕ) (hs1 : 1 ≤ s)
    (hd : ∀ p ∈ R, (incident S inc p).card ≤ t+1)
    (he : ∀ l ∈ S, (onLine R inc l).card ≤ s+1)
    (q : U) (hq : q ∈ R) (z : U) (hz : z ∈ R) :
    commonKernel R (related inc) q z ≤
      ((t:ℝ)+1)*(s:ℝ)*ind (q=z)+
      max 0 ((s:ℝ)-(t:ℝ)-2)*col (related inc) q z+((t:ℝ)+1) := by
  rw [common_kernel_card]
  by_cases hqz : q = z
  · subst z
    have hc : ((commonRows R inc q q).card:ℝ) ≤ ((t:ℝ)+1)*(s:ℝ) := by
      exact_mod_cast diagonal_common_cap R S inc hs s t hd he q hq
    have hn : ¬ related inc q q := fun h => h.1 rfl
    simp [ind,col,hn]
    have ht : 0 ≤ (t:ℝ) := Nat.cast_nonneg _
    linarith only [hc,ht]
  · by_cases hr : related inc q z
    · have hcard := adjacent_common_cap R S inc h4 h6 hs s he q z hq hz hr
      have hh : (commonRows R inc q z).card+1 ≤ s := by omega
      have hc : ((commonRows R inc q z).card:ℝ)+1 ≤ (s:ℝ) := by exact_mod_cast hh
      have hm := le_max_right (0:ℝ) ((s:ℝ)-(t:ℝ)-2)
      simp [ind,col,hqz,hr]
      linarith only [hc,hm]
    · have hc : ((commonRows R inc q z).card:ℝ) ≤ (t:ℝ)+1 := by
        exact_mod_cast nonadjacent_common_cap R S inc h4 h6 hs t hd q z hq hqz hr
      simpa [ind,col,hqz,hr] using hc

end Generic

section Typed
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- Source girth hypotheses are expressed as forbidden original flag
patterns; they do not depend on deletion or on the label maps. -/
def sourceInc (I : Finset (P × L)) (p : P) (l : L) : Prop := (p,l) ∈ I

theorem point_kernel_from_incidence (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I))
    (s t : ℕ) (hs1 : 1 ≤ s)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card ≤ t+1)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card ≤ s+1)
    (q : P) (hq : q ∈ points I) (z : P) (hz : z ∈ points I) :
    commonKernel (points I) (pointCollinear I) q z ≤
      ((t:ℝ)+1)*(s:ℝ)*ind (q=z)+
      max 0 ((s:ℝ)-(t:ℝ)-2)*col (pointCollinear I) q z+((t:ℝ)+1) :=
  common_kernel_envelope (points I) (lines I) (sourceInc I) h4 h6
    (fun p l h => (mem_lines I l).mpr ⟨p,h⟩) s t hs1 hd he q hq z hz

theorem line_kernel_from_incidence (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I))
    (s t : ℕ) (ht1 : 1 ≤ t)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card ≤ t+1)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card ≤ s+1)
    (q : L) (hq : q ∈ lines I) (z : L) (hz : z ∈ lines I) :
    commonKernel (lines I) (lineCollinear I) q z ≤
      ((s:ℝ)+1)*(t:ℝ)*ind (q=z)+
      max 0 ((t:ℝ)-(s:ℝ)-2)*col (lineCollinear I) q z+((s:ℝ)+1) :=
  common_kernel_envelope (lines I) (points I) (fun l p => sourceInc I p l)
    (no_four_dual _ h4) (no_six_dual _ h6)
    (fun l p h => (mem_points I p).mpr ⟨l,h⟩) t s ht1 he hd q hq z hz

theorem point_gram_from_incidence (I : Finset (P × L)) (f : P → Finset X)
    (hi : Function.Injective f) (hp : ∀ p ∈ points I, (f p).card = 2)
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I))
    (s t : ℕ) (hs1 : 1 ≤ s)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card ≤ t+1)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card ≤ s+1) :
    (pointGram I f:ℝ) ≤ 2*((points I).card:ℝ)*(((t:ℝ)+1)*(s:ℝ))+
      max 0 ((s:ℝ)-(t:ℝ)-2)*overlapMass (points I) (pointCollinear I) f+
      2*((t:ℝ)+1)*((points I).card:ℝ)*(Fintype.card X:ℝ) :=
  point_gram_kernel_cap I f hi hp _ _ _ (by positivity)
    (point_kernel_from_incidence I h4 h6 s t hs1 hd he)

theorem line_gram_from_incidence (I : Finset (P × L)) (g : L → Finset Y)
    (hi : Function.Injective g) (hp : ∀ l ∈ lines I, (g l).card = 2)
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I))
    (s t : ℕ) (ht1 : 1 ≤ t)
    (hd : ∀ p ∈ points I, (incident (lines I) (sourceInc I) p).card ≤ t+1)
    (he : ∀ l ∈ lines I, (onLine (points I) (sourceInc I) l).card ≤ s+1) :
    (lineGram I g:ℝ) ≤ 2*((lines I).card:ℝ)*(((s:ℝ)+1)*(t:ℝ))+
      max 0 ((t:ℝ)-(s:ℝ)-2)*overlapMass (lines I) (lineCollinear I) g+
      2*((s:ℝ)+1)*((lines I).card:ℝ)*(Fintype.card Y:ℝ) :=
  line_gram_kernel_cap I g hi hp _ _ _ (by positivity)
    (line_kernel_from_incidence I h4 h6 s t ht1 hd he)

end Typed

#print axioms no_four_dual
#print axioms no_six_dual
#print axioms unique_join
#print axioms common_kernel_card
#print axioms diagonal_common_cap
#print axioms triangle_on_join
#print axioms adjacent_common_cap
#print axioms nonadjacent_join_injective
#print axioms nonadjacent_common_cap
#print axioms common_kernel_envelope
#print axioms point_kernel_from_incidence
#print axioms line_kernel_from_incidence
#print axioms point_gram_from_incidence
#print axioms line_gram_from_incidence
end Mathlab.GIO003.G6F17C2
