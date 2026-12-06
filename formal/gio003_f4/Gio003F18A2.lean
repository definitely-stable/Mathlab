import Gio003F18A1

/-! G6-F18-A2: literal original projection census and exact Moore
defect on the active point-line universe. No completion assumption,
no PSD assumption for the structural identity. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F18A2
open scoped BigOperators Classical
open Mathlab.GIO003.G6F16C Mathlab.GIO003.G6F17C2
open Mathlab.GIO003.G6F17C5 Mathlab.GIO003.G6F17E Mathlab.GIO003.G6F18A1

section Census
variable {P L : Type*} [DecidableEq P] [DecidableEq L]

noncomputable def endpointUniverse (I : Finset (P × L)) : Finset (P × L) :=
  points I ×ˢ lines I

/-- All actual outer endpoint pairs of a fixed middle flag.
Both immediate returns are excluded. -/
noncomputable def projectionBucket (I : Finset (P × L)) (a : P × L) :
    Finset (P × L) :=
  ((onLine (points I) (sourceInc I) a.2).erase a.1) ×ˢ
    ((incident (lines I) (sourceInc I) a.1).erase a.2)

noncomputable def projectedEndpoints (I : Finset (P × L)) : Finset (P × L) :=
  I.biUnion (projectionBucket I)

noncomputable def missingEndpoints (I : Finset (P × L)) : Finset (P × L) :=
  endpointUniverse I \ (I ∪ projectedEndpoints I)

theorem mem_projection_bucket (I : Finset (P × L)) (a e : P × L)
    (ha : a ∈ I) :
    e ∈ projectionBucket I a ↔ sourceProjection I e.1 e.2 a.1 a.2 := by
  classical
  constructor
  · intro he
    obtain ⟨hp,hl⟩ := Finset.mem_product.mp he
    obtain ⟨hne,hp'⟩ := Finset.mem_erase.mp hp
    obtain ⟨hne',hl'⟩ := Finset.mem_erase.mp hl
    exact ⟨hne,hne'.symm,(Finset.mem_filter.mp hp').2,ha,
      (Finset.mem_filter.mp hl').2⟩
  · intro he
    refine Finset.mem_product.mpr ⟨Finset.mem_erase.mpr ⟨he.1,?_⟩,
      Finset.mem_erase.mpr ⟨he.2.1.symm,?_⟩⟩
    · exact Finset.mem_filter.mpr ⟨(mem_points I e.1).mpr ⟨a.2,he.2.2.1⟩,
        he.2.2.1⟩
    · exact Finset.mem_filter.mpr ⟨(mem_lines I e.2).mpr ⟨a.1,he.2.2.2.2⟩,
        he.2.2.2.2⟩

theorem mem_projected_endpoints (I : Finset (P × L)) (e : P × L) :
    e ∈ projectedEndpoints I ↔ ∃ p l, sourceProjection I e.1 e.2 p l := by
  classical
  constructor
  · intro he
    obtain ⟨a,ha,hm⟩ := Finset.mem_biUnion.mp he
    exact ⟨a.1,a.2,(mem_projection_bucket I a e ha).mp hm⟩
  · rintro ⟨p,l,h⟩
    exact Finset.mem_biUnion.mpr ⟨(p,l),h.2.2.2.1,
      (mem_projection_bucket I (p,l) e h.2.2.2.1).mpr h⟩

theorem flags_subset_endpoints (I : Finset (P × L)) : I ⊆ endpointUniverse I := by
  intro e he
  exact Finset.mem_product.mpr ⟨(mem_points I e.1).mpr ⟨e.2,he⟩,
    (mem_lines I e.2).mpr ⟨e.1,he⟩⟩

theorem projection_subset_endpoints (I : Finset (P × L)) :
    projectedEndpoints I ⊆ endpointUniverse I := by
  intro e he
  obtain ⟨p,l,h⟩ := (mem_projected_endpoints I e).mp he
  exact Finset.mem_product.mpr ⟨(mem_points I e.1).mpr ⟨l,h.2.2.1⟩,
    (mem_lines I e.2).mpr ⟨p,h.2.2.2.2⟩⟩

theorem incidence_projection_disjoint (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) : Disjoint I (projectedEndpoints I) := by
  apply Finset.disjoint_left.mpr
  intro e hI hP
  obtain ⟨p,l,h⟩ := (mem_projected_endpoints I e).mp hP
  exact original_projection_nonincident I h4 e.1 e.2 p l h hI

theorem mem_missing_endpoints (I : Finset (P × L)) (e : P × L) :
    e ∈ missingEndpoints I ↔ e.1 ∈ points I ∧ e.2 ∈ lines I ∧
      e ∉ I ∧ ¬ ∃ p l, sourceProjection I e.1 e.2 p l := by
  classical
  simp only [missingEndpoints,endpointUniverse,Finset.mem_sdiff,Finset.mem_product,
    Finset.mem_union,not_or,mem_projected_endpoints]
  tauto

/-- C4/C6 make distinct middle flags yield disjoint endpoint sets. -/
theorem projection_buckets_disjoint (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I)) :
    (I : Set (P × L)).PairwiseDisjoint (projectionBucket I) := by
  intro a ha b hb hne
  apply Finset.disjoint_left.mpr
  intro e hea heb
  have ha' := (mem_projection_bucket I a e ha).mp hea
  have hb' := (mem_projection_bucket I b e hb).mp heb
  obtain ⟨hp,hl⟩ := original_projection_unique I h4 h6 e.1 e.2
    a.1 b.1 a.2 b.2 ha' hb'
  exact hne (Prod.ext hp hl)

/-- Exact census also works in a nonregular or deleted source, provided
the original girth conditions hold. -/
theorem projected_card_fiber_sum (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I)) :
    (projectedEndpoints I).card = ∑ a ∈ I,(projectionBucket I a).card := by
  unfold projectedEndpoints
  exact Finset.card_biUnion (projection_buckets_disjoint I h4 h6)

theorem projection_bucket_card (I : Finset (P × L)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1)
    (a : P × L) (ha : a ∈ I) : (projectionBucket I a).card=s*t := by
  classical
  have hp := (mem_points I a.1).mpr ⟨a.2,ha⟩
  have hl := (mem_lines I a.2).mpr ⟨a.1,ha⟩
  have hpm : a.1 ∈ onLine (points I) (sourceInc I) a.2 :=
    Finset.mem_filter.mpr ⟨hp,ha⟩
  have hlm : a.2 ∈ incident (lines I) (sourceInc I) a.1 :=
    Finset.mem_filter.mpr ⟨hl,ha⟩
  have hcP : ((onLine (points I) (sourceInc I) a.2).erase a.1).card=s := by
    rw [Finset.card_erase_of_mem hpm,he a.2 hl]
    omega
  have hcL : ((incident (lines I) (sourceInc I) a.1).erase a.2).card=t := by
    rw [Finset.card_erase_of_mem hlm,hd a.1 hp]
    omega
  unfold projectionBucket
  rw [Finset.card_product,hcP,hcL]

theorem original_projection_census (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1) :
    (projectedEndpoints I).card=I.card*(s*t) := by
  rw [projected_card_fiber_sum I h4 h6]
  calc
    _ = ∑ _a ∈ I,s*t := Finset.sum_congr rfl (projection_bucket_card I s t hd he)
    _ = _ := by simp

/-- Cardinal partition of the complete active endpoint universe,
with no presumption that every nonincident pair has a projection. -/
theorem endpoint_card_partition (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) :
    I.card+(projectedEndpoints I).card+(missingEndpoints I).card =
      (points I).card*(lines I).card := by
  classical
  have hsub : I ∪ projectedEndpoints I ⊆ endpointUniverse I := by
    intro e he
    rcases Finset.mem_union.mp he with hi | hp
    · exact flags_subset_endpoints I hi
    · exact projection_subset_endpoints I hp
  have h := Finset.card_sdiff_add_card_eq_card hsub
  change (missingEndpoints I).card+(I ∪ projectedEndpoints I).card =
    (endpointUniverse I).card at h
  rw [Finset.card_union_of_disjoint (incidence_projection_disjoint I h4)] at h
  unfold endpointUniverse at h
  rw [Finset.card_product] at h
  omega

end Census

section Defect
variable {P L : Type*} [DecidableEq P] [DecidableEq L]

noncomputable def lineMooreDefect (I : Finset (P × L)) (s t : ℕ) : ℝ :=
  ((lines I).card:ℝ)-((t:ℝ)+1)*((s:ℝ)*(t:ℝ)+1)

noncomputable def pointMooreDefect (I : Finset (P × L)) (s t : ℕ) : ℝ :=
  ((points I).card:ℝ)-((s:ℝ)+1)*((s:ℝ)*(t:ℝ)+1)

/-- Both Moore defects count the very same missing endpoint pairs.
No nonnegative excess assumption is needed to derive the identity. -/
theorem original_missing_exact (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1) :
    ((missingEndpoints I).card:ℝ)=((points I).card:ℝ)*lineMooreDefect I s t ∧
    ((missingEndpoints I).card:ℝ)=((lines I).card:ℝ)*pointMooreDefect I s t := by
  have h := endpoint_card_partition I h4
  rw [original_projection_census I h4 h6 s t hd he] at h
  have hc : (I.card:ℝ)+(I.card:ℝ)*((s:ℝ)*(t:ℝ))+
      ((missingEndpoints I).card:ℝ)=((points I).card:ℝ)*((lines I).card:ℝ) := by
    exact_mod_cast h
  have hp : (I.card:ℝ)=((points I).card:ℝ)*((t:ℝ)+1) := by
    exact_mod_cast (flags_count_points I t hd)
  have hl : (I.card:ℝ)=((lines I).card:ℝ)*((s:ℝ)+1) := by
    exact_mod_cast (flags_count_lines I s he)
  constructor
  · unfold lineMooreDefect
    rw [hp] at hc
    linarith only [hc]
  · unfold pointMooreDefect
    rw [hl] at hc
    linarith only [hc]

/-- Nonnegative Moore defects follow from literal girth and exact
biregularity on a nonempty source; no spectral assumption. -/
theorem original_moore_nonneg (I : Finset (P × L)) (hI : I.Nonempty)
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1) :
    0 ≤ lineMooreDefect I s t ∧ 0 ≤ pointMooreDefect I s t := by
  obtain ⟨a,ha⟩ := hI
  have hp : 0 < ((points I).card:ℝ) := by
    exact_mod_cast Finset.card_pos.mpr
      (show (points I).Nonempty from ⟨a.1,(mem_points I a.1).mpr ⟨a.2,ha⟩⟩)
  have hl : 0 < ((lines I).card:ℝ) := by
    exact_mod_cast Finset.card_pos.mpr
      (show (lines I).Nonempty from ⟨a.2,(mem_lines I a.2).mpr ⟨a.1,ha⟩⟩)
  obtain ⟨hP,hL⟩ := original_missing_exact I h4 h6 s t hd he
  have hn : 0 ≤ ((missingEndpoints I).card:ℝ) := by positivity
  constructor
  · by_contra! hbad
    have hh := mul_neg_of_pos_of_neg hp hbad
    linarith only [hP,hn,hh]
  · by_contra! hbad
    have hh := mul_neg_of_pos_of_neg hl hbad
    linarith only [hL,hn,hh]

theorem zero_line_defect_complete_projection (I : Finset (P × L))
    (h4 : NoFour (sourceInc I)) (h6 : NoSix (sourceInc I)) (s t : ℕ)
    (hd : ∀ p ∈ points I,(incident (lines I) (sourceInc I) p).card=t+1)
    (he : ∀ l ∈ lines I,(onLine (points I) (sourceInc I) l).card=s+1)
    (hzero : lineMooreDefect I s t=0)
    (q : P) (z : L) (hq : q ∈ points I) (hz : z ∈ lines I) (hn : (q,z) ∉ I) :
    ∃ p l, sourceProjection I q z p l := by
  have h := (original_missing_exact I h4 h6 s t hd he).1
  rw [hzero,mul_zero] at h
  have hc : (missingEndpoints I).card=0 := by exact_mod_cast h
  have hempty := Finset.card_eq_zero.mp hc
  by_contra hnone
  have hm := (mem_missing_endpoints I (q,z)).mpr ⟨hq,hz,hn,hnone⟩
  rw [hempty] at hm
  simpa using hm

end Defect

section Budget
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- The actual original missing-endpoint set in the F3 source.
Its scale is r^5, not a separately assumed endpoint-error bound. -/
theorem original_missing_budget (I : Finset (P × L)) (f : P → Finset X) (g : L → Finset Y)
    (WP : P → P → ℝ) (WL : L → L → ℝ) (s t : ℕ)
    (b C ell : ℝ) (M : ℕ) (r u : ℝ)
    (h : SourceInput I f g WP WL s t b C ell M r u) :
    ((missingEndpoints I).card:ℝ) ≤ sourceV0 b C*C*r^5 := by
  have cert := original_source_certificate I f g WP WL s t b C ell M r u h
  have hD : lineMooreDefect I s t ≤ C*r^2 := by
    unfold lineMooreDefect
    linarith only [h.moore_upper]
  rw [(original_missing_exact I h.no4 h.no6 s t h.point_regular h.line_regular).1]
  calc
    _ ≤ ((points I).card:ℝ)*(C*r^2) := mul_le_mul_of_nonneg_left hD (by positivity)
    _ ≤ (sourceV0 b C*r^3)*(C*r^2) :=
      mul_le_mul_of_nonneg_right cert.points_cap (mul_nonneg h.excess (sq_nonneg r))
    _ = _ := by ring

end Budget

#print axioms mem_projection_bucket
#print axioms mem_projected_endpoints
#print axioms flags_subset_endpoints
#print axioms projection_subset_endpoints
#print axioms incidence_projection_disjoint
#print axioms mem_missing_endpoints
#print axioms projection_buckets_disjoint
#print axioms projected_card_fiber_sum
#print axioms projection_bucket_card
#print axioms original_projection_census
#print axioms endpoint_card_partition
#print axioms original_missing_exact
#print axioms original_moore_nonneg
#print axioms zero_line_defect_complete_projection
#print axioms original_missing_budget
end Mathlab.GIO003.G6F18A2
