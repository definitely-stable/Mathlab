import Gio003F16E2

/-! G6-F16-F: original source budgets specialize the four-blocker
certificate on the same frozen CORE and one global selector. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F16F
open MeasureTheory ProbabilityTheory
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F11
open Mathlab.GIO003.G6F13A Mathlab.GIO003.G6F13B
open Mathlab.GIO003.G6F13C1B Mathlab.GIO003.G6F13C2
open Mathlab.GIO003.G6F15B Mathlab.GIO003.G6F16C
open Mathlab.GIO003.G6F16E1 Mathlab.GIO003.G6F16E2

section Scalar

/-- The factor 16 and both source degree caps are kept exactly. -/
theorem source_book_scale (B G d k N D b n0 T r : ℝ)
    (hG : 0 ≤ G) (hd : 0 ≤ d) (hk : 0 ≤ k) (hN : 0 ≤ N) (hD : 0 ≤ D)
    (hb : 0 ≤ b) (hn : 0 ≤ n0) (hT : 0 ≤ T) (hr : 0 ≤ r)
    (hbook : B^2 ≤ 16*d*k*N*D*G)
    (hdeg : d ≤ (b+1)*r) (hcard : N ≤ n0*r^4) (hcap : D ≤ T*r) :
    B^2 ≤ (16*(b+1)*k*n0*T)*r^6*G := by
  calc
    B^2 ≤ 16*d*k*N*D*G := hbook
    _ ≤ 16*((b+1)*r)*k*(n0*r^4)*(T*r)*G := by
      gcongr
    _ = _ := by ring

/-- No fractional exponent, and the same two typed Gram budgets. -/
theorem source_book_scale_fourth (B G d k N D b n0 T G0 BK r : ℝ)
    (hB : 0 ≤ B) (hG : 0 ≤ G) (hd : 0 ≤ d) (hk : 0 ≤ k)
    (hN : 0 ≤ N) (hD : 0 ≤ D) (hb : 0 ≤ b) (hn : 0 ≤ n0)
    (hT : 0 ≤ T) (hG0 : 0 ≤ G0) (hBK : 0 ≤ BK) (hr : 0 ≤ r)
    (hbook : B^2 ≤ 16*d*k*N*D*G)
    (hdeg : d ≤ (b+1)*r) (hcard : N ≤ n0*r^4) (hcap : D ≤ T*r)
    (hGram : G^2 ≤ G0^2*r^11)
    (hBKcap : 16*(b+1)*k*n0*T*G0 ≤ BK^2) :
    B^4 ≤ BK^4*r^23 := by
  apply book_fourth_certificate B G (16*(b+1)*k*n0*T) G0 BK r
    hB hG (by positivity) hG0 hBK hr
  · exact source_book_scale B G d k N D b n0 T r hG hd hk hN hD hb hn hT hr
      hbook hdeg hcard hcap
  · exact hGram
  · exact hBKcap

theorem trace_budget_scalar (Q P N J D P0 n0 J0 T L4 r : ℝ)
    (hN : 0 ≤ N) (hJ : 0 ≤ J) (hD : 0 ≤ D)
    (hn : 0 ≤ n0) (hj : 0 ≤ J0) (hT : 0 ≤ T) (hr : 0 ≤ r)
    (htrace : Q ≤ P+D*(8*N+4*J))
    (hP : P ≤ P0*r^5) (hcard : N ≤ n0*r^4)
    (hedge : J ≤ J0*r^4) (hcap : D ≤ T*r)
    (hL : P0+T*(8*n0+4*J0) ≤ L4) :
    Q ≤ L4*r^5 := by
  calc
    Q ≤ P+D*(8*N+4*J) := htrace
    _ ≤ P0*r^5+(T*r)*(8*(n0*r^4)+4*(J0*r^4)) := by gcongr
    _ = (P0+T*(8*n0+4*J0))*r^5 := by ring
    _ ≤ _ := mul_le_mul_of_nonneg_right hL (by positivity)

end Scalar

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

noncomputable def properTwoEnergy (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : ℝ :=
  ∑ u : X × Y, ∑ z : X × Y, eligibleCount (fun v => properHost C f g (seq2 u v z))^2

noncomputable def selectedFourth (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) : ℝ :=
  ∫ ω, Matrix.trace (sampledAdj C f g ω ^ 4) ∂selectorLaw C

noncomputable def twoPenalty (K : ℕ) : ℝ := 16*((K:ℝ)+1)^2

/-- Transfer on the actual same global selector, not resampling paths. -/
theorem proper_two_energy_cap (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (K : ℕ)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hK : ∀ a : Owner C, degreeN (ownerGraph C f g) a ≤ K)
    (E4 r : ℝ) (hE4 : selectedFourth C f g ≤ E4*r^5) :
    properTwoEnergy C f g ≤ (twoPenalty K)^2*E4*r^5 := by
  classical
  have hh := proper_two_walk_moment C f g K hf hg hfi hgi hK
  change properTwoEnergy C f g ≤ (twoPenalty K)^2*selectedFourth C f g at hh
  calc
    _ ≤ _ := hh
    _ ≤ (twoPenalty K)^2*(E4*r^5) :=
      mul_le_mul_of_nonneg_left hE4 (sq_nonneg _)
    _ = _ := by ring

theorem source_trace_four_cap (C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (D K : ℕ)
    (hf : ∀ a : Owner C, (f a.val.1).card = 2)
    (hg : ∀ a : Owner C, (g a.val.2).card = 2)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hD : ∀ v, degreeN (hostGraph C f g) v ≤ D)
    (hK : ∀ a : Owner C, degreeN (ownerGraph C f g) a ≤ K)
    (n0 J0 T E4 L4 r : ℝ) (hn : 0 ≤ n0) (hj : 0 ≤ J0)
    (hT : 0 ≤ T) (hr : 0 ≤ r)
    (hcard : (C.card:ℝ) ≤ n0*r^4)
    (hedge : ((ownerGraph C f g).edgeFinset.card:ℝ) ≤ J0*r^4)
    (hcap : (D:ℝ) ≤ T*r) (hE4 : selectedFourth C f g ≤ E4*r^5)
    (hL : (twoPenalty K)^2*E4+T*(8*n0+4*J0) ≤ L4) :
    Matrix.trace (realAdj (hostGraph C f g)^4) ≤ L4*r^5 := by
  classical
  have ht := host_trace4_original_bound C f g D hD hfi hgi hf hg
  change Matrix.trace (realAdj (hostGraph C f g)^4) ≤
    properTwoEnergy C f g + (D:ℝ)*(8*(C.card:ℝ)+4*((ownerGraph C f g).edgeFinset.card:ℝ)) at ht
  exact trace_budget_scalar _ _ _ _ _ ((twoPenalty K)^2*E4) n0 J0 T L4 r
    (by positivity) (by positivity) (by positivity) hn hj hT hr ht
    (proper_two_energy_cap C f g K hf hg hfi hgi hK E4 r hE4)
    hcard hedge hcap hL

theorem source_both_book_fourth (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (hCA : C ⊆ A)
    (dP dL D K : ℕ)
    (hP : ∀ p : P, (I.filter (fun a => a.1 = p)).card ≤ dP)
    (hL : ∀ l : L, (I.filter (fun a => a.2 = l)).card ≤ dL)
    (hD : ∀ v, degreeN (hostGraph C f g) v ≤ D)
    (hK : ∀ a, degreeN (ownerGraph C f g) a ≤ K)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner I, (f a.val.1).card = 2)
    (hg : ∀ a : Owner I, (g a.val.2).card = 2)
    (b n0 T G0 BK r : ℝ)
    (hb : 0 ≤ b) (hn : 0 ≤ n0) (hT : 0 ≤ T) (hG0 : 0 ≤ G0)
    (hBK : 0 ≤ BK) (hr : 0 ≤ r)
    (hdP : (dP:ℝ) ≤ (b+1)*r) (hdL : (dL:ℝ) ≤ (b+1)*r)
    (hN : (I.card:ℝ) ≤ n0*r^4) (hcap : (D:ℝ) ≤ T*r)
    (hGP : (pointGram I f:ℝ)^2 ≤ G0^2*r^11)
    (hGL : (lineGram I g:ℝ)^2 ≤ G0^2*r^11)
    (hBKcap : 16*(b+1)*((K:ℝ)+1)*n0*T*G0 ≤ BK^2) :
    (pointBook I A C f g:ℝ)^4 ≤ BK^4*r^23 ∧
    (lineBook I A C f g:ℝ)^4 ≤ BK^4*r^23 := by
  classical
  have hcard : (A.card:ℝ) ≤ n0*r^4 := by
    have hh : (A.card:ℝ) ≤ (I.card:ℝ) := by exact_mod_cast Finset.card_le_card hAI
    exact hh.trans hN
  have hp : (pointBook I A C f g:ℝ)^2 ≤
      16*(dP:ℝ)*((K:ℝ)+1)*(A.card:ℝ)*(D:ℝ)*(pointGram I f:ℝ) := by
    exact_mod_cast point_book_bound I A C f g hAI hCA dP D K hP hD hK hfi hgi hf hg
  have hl : (lineBook I A C f g:ℝ)^2 ≤
      16*(dL:ℝ)*((K:ℝ)+1)*(A.card:ℝ)*(D:ℝ)*(lineGram I g:ℝ) := by
    exact_mod_cast line_book_bound I A C f g hAI hCA dL D K hL hD hK hfi hgi hf hg
  constructor
  · exact source_book_scale_fourth _ _ _ _ _ _ b n0 T G0 BK r
      (by positivity) (by positivity) (by positivity) (by positivity) (by positivity)
      (by positivity) hb hn hT hG0 hBK hr hp hdP hcard hcap hGP hBKcap
  · exact source_book_scale_fourth _ _ _ _ _ _ b n0 T G0 BK r
      (by positivity) (by positivity) (by positivity) (by positivity) (by positivity)
      (by positivity) hb hn hT hG0 hBK hr hl hdL hcard hcap hGL hBKcap

/- Apply the audited scalar gate to literal walk counts on an abstract
CORE. This keeps normalization of the frozen filter out of cast and
arithmetic tactics. -/
set_option maxHeartbeats 800000 in
theorem inner_low_from_caps (I A C : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (D : ℕ)
    (hD : ∀ v, degreeN (hostGraph C f g) v ≤ D)
    (BK T L4 eps r : ℝ)
    (hBK : 0 ≤ BK) (hT : 0 ≤ T) (hL4 : 0 ≤ L4)
    (he : 0 ≤ eps) (hr : 0 ≤ r)
    (hBP : (pointBook I A C f g:ℝ)^4 ≤ BK^4*r^23)
    (hBL : (lineBook I A C f g:ℝ)^4 ≤ BK^4*r^23)
    (hcap : (D:ℝ) ≤ T*r)
    (hQ : Matrix.trace (realAdj (hostGraph C f g)^4) ≤ L4*r^5)
    (hgate : 4^8*BK^4*T^4*L4^4 ≤ eps^8*r) :
    ((literalWalks (hostGraph C f g) (anyInner A C f g)).card:ℝ) ≤ eps*r^6 := by
  classical
  have hQ0 : 0 ≤ Matrix.trace (realAdj (hostGraph C f g)^4) := by
    exact even_trace_nonneg (realAdj (hostGraph C f g))
      (real_adj_symm (hostGraph C f g)) 2
  let x : ℝ := (literalWalks (hostGraph C f g) (firstPoint A C f g)).card
  let y : ℝ := (literalWalks (hostGraph C f g) (firstLine A C f g)).card
  let N : ℝ := (literalWalks (hostGraph C f g) (anyInner A C f g)).card
  have hx : 0 ≤ x := by exact Nat.cast_nonneg _
  have hy : 0 ≤ y := by exact Nat.cast_nonneg _
  have hNN : 0 ≤ N := by exact Nat.cast_nonneg _
  have hU : N ≤ 2*x+2*y := by
    change ((literalWalks (hostGraph C f g) (anyInner A C f g)).card:ℝ) ≤
      2*((literalWalks (hostGraph C f g) (firstPoint A C f g)).card:ℝ) +
      2*((literalWalks (hostGraph C f g) (firstLine A C f g)).card:ℝ)
    exact_mod_cast any_inner_card A C f g
  have hX : x^8 ≤ BK^4*T^4*L4^4*r^47 :=
    blocker_eighth x (pointBook I A C f g:ℝ) (D:ℝ) _ BK T L4 r
      hx (by positivity) (by positivity) hQ0 hBK hT hL4 hr
      (first_point_walk_bound I A C f g hAI D hD) hBP hcap hQ
  have hY : y^8 ≤ BK^4*T^4*L4^4*r^47 :=
    blocker_eighth y (lineBook I A C f g:ℝ) (D:ℝ) _ BK T L4 r
      hy (by positivity) (by positivity) hQ0 hBK hT hL4 hr
      (first_line_walk_bound I A C f g hAI D hD) hBL hcap hQ
  exact four_blocker_low_gate N x y BK T L4 eps r hNN hx hy he hr hU hX hY hgate

/- Assemble the accepted literal source books, trace bound and
four-position union on the frozen original LOW core. The Gram,
selected fourth moment and original size/conflict budgets are explicit
inputs; no derived book or unselected trace bound is assumed. -/
set_option maxHeartbeats 800000 in
theorem frozen_inner_low (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (dP dL D K : ℕ)
    (hP : ∀ p : P, (I.filter (fun a => a.1 = p)).card ≤ dP)
    (hL : ∀ l : L, (I.filter (fun a => a.2 = l)).card ≤ dL)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner I, (f a.val.1).card = 2)
    (hg : ∀ a : Owner I, (g a.val.2).card = 2)
    (b n0 J0 T G0 BK E4 L4 eps r : ℝ)
    (hb : 0 ≤ b) (hn : 0 ≤ n0) (hj : 0 ≤ J0) (hT : 0 ≤ T)
    (hG0 : 0 ≤ G0) (hBK : 0 ≤ BK) (hL4 : 0 ≤ L4)
    (he : 0 ≤ eps) (hr : 0 ≤ r)
    (hdP : (dP:ℝ) ≤ (b+1)*r) (hdL : (dL:ℝ) ≤ (b+1)*r)
    (hN : (I.card:ℝ) ≤ n0*r^4) (hcap : (D:ℝ) ≤ T*r)
    (hGP : (pointGram I f:ℝ)^2 ≤ G0^2*r^11)
    (hGL : (lineGram I g:ℝ)^2 ≤ G0^2*r^11)
    (hJ : ((ownerGraph (frozenCore I A f g D K) f g).edgeFinset.card:ℝ) ≤ J0*r^4)
    (hE4 : selectedFourth (frozenCore I A f g D K) f g ≤ E4*r^5)
    (hBKcap : 16*(b+1)*((K:ℝ)+1)*n0*T*G0 ≤ BK^2)
    (hLcap : (twoPenalty K)^2*E4+T*(8*n0+4*J0) ≤ L4)
    (hgate : 4^8*BK^4*T^4*L4^4 ≤ eps^8*r) :
    let C := frozenCore I A f g D K
    ((literalWalks (hostGraph C f g) (anyInner A C f g)).card:ℝ) ≤ eps*r^6 := by
  classical
  dsimp only
  let C := frozenCore I A f g D K
  have hCA : C ⊆ A := frozen_core_subset_full I A f g D K
  have hCI : C ⊆ I := hCA.trans hAI
  have hCl : C ⊆ lowCore I f g D K := frozen_core_subset_low I A f g D K
  have hD (v : X × Y) : degreeN (hostGraph C f g) v ≤ D :=
    (degree_mono _ _ (host_mono hCl f g) v).trans (low_host_degree_bound I f g D K v)
  have hK (a : Owner C) : degreeN (ownerGraph C f g) a ≤ K :=
    (owner_degree_mono hCl f g a).trans (low_owner_degree_bound I f g D K (ownerLift hCl a))
  have hfC (a : Owner C) : (f a.val.1).card = 2 := hf (ownerLift hCI a)
  have hgC (a : Owner C) : (g a.val.2).card = 2 := hg (ownerLift hCI a)
  have hc : (C.card:ℝ) ≤ n0*r^4 := by
    have hh : (C.card:ℝ) ≤ (I.card:ℝ) := by exact_mod_cast Finset.card_le_card hCI
    exact hh.trans hN
  obtain ⟨hBP,hBL⟩ := source_both_book_fourth I A C f g hAI hCA dP dL D K
    hP hL hD hK hfi hgi hf hg b n0 T G0 BK r hb hn hT hG0 hBK hr
    hdP hdL hN hcap hGP hGL hBKcap
  have hQ := source_trace_four_cap C f g D K hfC hgC hfi hgi hD hK
    n0 J0 T E4 L4 r hn hj hT hr hc hJ hcap hE4 hLcap
  exact inner_low_from_caps I A C f g hAI D hD BK T L4 eps r
    hBK hT hL4 he hr hBP hBL hcap hQ hgate

end Source

#print axioms source_book_scale
#print axioms source_book_scale_fourth
#print axioms trace_budget_scalar
#print axioms proper_two_energy_cap
#print axioms source_trace_four_cap
#print axioms source_both_book_fourth
#print axioms inner_low_from_caps
#print axioms frozen_inner_low
end Mathlab.GIO003.G6F16F
