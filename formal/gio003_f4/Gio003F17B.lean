import Gio003F17A

/-! G6-F17-B: assemble the accepted global moment and the actual
frozen inner loss, with conflict budgets on the original source. -/
set_option autoImplicit false
namespace Mathlab.GIO003.G6F17B
open scoped BigOperators Classical
open Mathlab.GIO003.G6F10 Mathlab.GIO003.G6F13A
open Mathlab.GIO003.G6F14B Mathlab.GIO003.G6F16C
open Mathlab.GIO003.G6F16E1 Mathlab.GIO003.G6F16E2
open Mathlab.GIO003.G6F16F Mathlab.GIO003.G6F17A

section Source
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- Restricting original owner IDs never creates a conflict.
Use the actual graph degree sums, not a surrogate conflict count. -/
theorem owner_edge_card_mono (I C : Finset (P × L)) (hCI : C ⊆ I)
    (f : P → Finset X) (g : L → Finset Y) :
    (ownerGraph C f g).edgeFinset.card ≤ (ownerGraph I f g).edgeFinset.card := by
  classical
  have hi : Set.InjOn (ownerLift hCI) (Finset.univ : Finset (Owner C)) :=
    (owner_lift_injective hCI).injOn
  have hs : (∑ a : Owner C, (ownerGraph C f g).degree a) ≤
      ∑ a : Owner I, (ownerGraph I f g).degree a := by
    apply Finset.sum_le_sum_of_injOn (ownerLift hCI) hi
    · intro a _
      exact Finset.mem_univ a
    · intro a _
      simpa only [degreeN_eq_degree] using owner_degree_mono hCI f g a
    · intro a _ _
      exact Nat.zero_le _
  rw [(ownerGraph C f g).sum_degrees_eq_twice_card_edges,
    (ownerGraph I f g).sum_degrees_eq_twice_card_edges] at hs
  omega

theorem frozen_original_conflict_cap (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (D K : ℕ) (J0 r : ℝ)
    (hJ : ((ownerGraph I f g).edgeFinset.card:ℝ) ≤ J0*r^4) :
    ((ownerGraph (frozenCore I A f g D K) f g).edgeFinset.card:ℝ) ≤ J0*r^4 := by
  have hCI := (frozen_core_subset_full I A f g D K).trans hAI
  have hmono : ((ownerGraph (frozenCore I A f g D K) f g).edgeFinset.card:ℝ) ≤
      ((ownerGraph I f g).edgeFinset.card:ℝ) := by
    exact_mod_cast owner_edge_card_mono I _ hCI f g
  exact hmono.trans hJ

/-- Eliminate both derived hypotheses in F16-F: use the original
source conflict edge budget and the literal FULL sixset cap. -/
theorem frozen_inner_low_from_source (I A : Finset (P × L)) (f : P → Finset X)
    (g : L → Finset Y) (hAI : A ⊆ I) (dP dL D K : ℕ)
    (hP : ∀ p : P, (I.filter (fun a => a.1 = p)).card ≤ dP)
    (hL : ∀ l : L, (I.filter (fun a => a.2 = l)).card ≤ dL)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner I, (f a.val.1).card = 2)
    (hg : ∀ a : Owner I, (g a.val.2).card = 2)
    (b n0 J0 T G0 BK L6 E4 L4 eps r : ℝ)
    (hb : 0 ≤ b) (hn : 0 ≤ n0) (hj : 0 ≤ J0) (hT : 0 ≤ T)
    (hG0 : 0 ≤ G0) (hBK : 0 ≤ BK) (hE40 : 0 ≤ E4) (hL4 : 0 ≤ L4)
    (he : 0 ≤ eps) (hr : 0 ≤ r)
    (hdP : (dP:ℝ) ≤ (b+1)*r) (hdL : (dL:ℝ) ≤ (b+1)*r)
    (hN : (I.card:ℝ) ≤ n0*r^4) (hcap : (D:ℝ) ≤ T*r)
    (hGP : (pointGram I f:ℝ)^2 ≤ G0^2*r^11)
    (hGL : (lineGram I g:ℝ)^2 ≤ G0^2*r^11)
    (hJ : ((ownerGraph I f g).edgeFinset.card:ℝ) ≤ J0*r^4)
    (hSix : ((sourceSixsets A f g).card:ℝ) ≤ r^6)
    (hL6 : 1+36*n0*T^2 ≤ L6) (hE4 : n0*L6 ≤ E4^2)
    (hBKcap : 16*(b+1)*((K:ℝ)+1)*n0*T*G0 ≤ BK^2)
    (hLcap : (twoPenalty K)^2*E4+T*(8*n0+4*J0) ≤ L4)
    (hgate : 4^8*BK^4*T^4*L4^4 ≤ eps^8*r) :
    let C := frozenCore I A f g D K
    ((literalWalks (hostGraph C f g) (anyInner A C f g)).card:ℝ) ≤ eps*r^6 := by
  have hJC := frozen_original_conflict_cap I A f g hAI D K J0 r hJ
  have hM4 := frozen_selected_fourth_cap I A f g hAI D K hfi hgi hf hg
    n0 T L6 E4 r hn hT hE40 hr hN hcap hSix hL6 hE4
  exact frozen_inner_low I A f g hAI dP dL D K hP hL hfi hgi hf hg
    b n0 J0 T G0 BK E4 L4 eps r hb hn hj hT hG0 hBK hL4 he hr
    hdP hdL hN hcap hGP hGL hJC hM4 hBKcap hLcap hgate

end Source

section Scalar

/-- The F3 loss constant U = 4 ceil_sqrt(BK*T*L4) satisfies this
square certificate. A frozen threshold r0 propagates to all r >= r0. -/
theorem frozen_inner_gate_from_threshold (BK T L4 U eps r0 r : ℝ)
    (hBK : 0 ≤ BK) (hT : 0 ≤ T) (hL : 0 ≤ L4)
    (hU : 16*BK*T*L4 ≤ U^2)
    (hthreshold : U^8 ≤ eps^8*r0) (hr : r0 ≤ r) :
    4^8*BK^4*T^4*L4^4 ≤ eps^8*r := by
  have hpow := pow_le_pow_left₀
    (show 0 ≤ 16*BK*T*L4 by positivity) hU 4
  calc
    _ = (16*BK*T*L4)^4 := by ring
    _ ≤ (U^2)^4 := hpow
    _ = U^8 := by ring
    _ ≤ eps^8*r0 := hthreshold
    _ ≤ eps^8*r := mul_le_mul_of_nonneg_left hr (by positivity)

end Scalar

section FrozenThreshold
variable {P L X Y : Type*} [DecidableEq P] [DecidableEq L]
  [DecidableEq X] [DecidableEq Y] [Fintype X] [Fintype Y]

/-- Source-only LOW inner bound at every scale past the fixed threshold.
The source Gram budgets and literal sixset LOW assumption remain explicit. -/
theorem frozen_inner_low_uniform_threshold (I A : Finset (P × L))
    (f : P → Finset X) (g : L → Finset Y) (hAI : A ⊆ I) (dP dL D K : ℕ)
    (hP : ∀ p : P, (I.filter (fun a => a.1 = p)).card ≤ dP)
    (hL : ∀ l : L, (I.filter (fun a => a.2 = l)).card ≤ dL)
    (hfi : Function.Injective f) (hgi : Function.Injective g)
    (hf : ∀ a : Owner I, (f a.val.1).card = 2)
    (hg : ∀ a : Owner I, (g a.val.2).card = 2)
    (b n0 J0 T G0 BK L6 E4 L4 U eps r0 r : ℝ)
    (hb : 0 ≤ b) (hn : 0 ≤ n0) (hj : 0 ≤ J0) (hT : 0 ≤ T)
    (hG0 : 0 ≤ G0) (hBK : 0 ≤ BK) (hE40 : 0 ≤ E4) (hL4 : 0 ≤ L4)
    (he : 0 ≤ eps) (hr : 0 ≤ r)
    (hdP : (dP:ℝ) ≤ (b+1)*r) (hdL : (dL:ℝ) ≤ (b+1)*r)
    (hN : (I.card:ℝ) ≤ n0*r^4) (hcap : (D:ℝ) ≤ T*r)
    (hGP : (pointGram I f:ℝ)^2 ≤ G0^2*r^11)
    (hGL : (lineGram I g:ℝ)^2 ≤ G0^2*r^11)
    (hJ : ((ownerGraph I f g).edgeFinset.card:ℝ) ≤ J0*r^4)
    (hSix : ((sourceSixsets A f g).card:ℝ) ≤ r^6)
    (hL6 : 1+36*n0*T^2 ≤ L6) (hE4 : n0*L6 ≤ E4^2)
    (hBKcap : 16*(b+1)*((K:ℝ)+1)*n0*T*G0 ≤ BK^2)
    (hLcap : (twoPenalty K)^2*E4+T*(8*n0+4*J0) ≤ L4)
    (hU : 16*BK*T*L4 ≤ U^2)
    (hthreshold : U^8 ≤ eps^8*r0) (hr0 : r0 ≤ r) :
    let C := frozenCore I A f g D K
    ((literalWalks (hostGraph C f g) (anyInner A C f g)).card:ℝ) ≤ eps*r^6 :=
  frozen_inner_low_from_source I A f g hAI dP dL D K hP hL hfi hgi hf hg
    b n0 J0 T G0 BK L6 E4 L4 eps r hb hn hj hT hG0 hBK hE40 hL4 he hr
    hdP hdL hN hcap hGP hGL hJ hSix hL6 hE4 hBKcap hLcap
    (frozen_inner_gate_from_threshold BK T L4 U eps r0 r hBK hT hL4 hU hthreshold hr0)

end FrozenThreshold

#print axioms owner_edge_card_mono
#print axioms frozen_original_conflict_cap
#print axioms frozen_inner_low_from_source
#print axioms frozen_inner_gate_from_threshold
#print axioms frozen_inner_low_uniform_threshold
end Mathlab.GIO003.G6F17B
