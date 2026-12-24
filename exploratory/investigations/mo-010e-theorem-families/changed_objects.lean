import Mathlib.Order.Interval.Set.ProjIcc
import Mathlib.Order.Lattice.Nat
import Mathlib.Topology.Order.IntermediateValue
import Mathlib.Topology.Order.ProjIcc

/-! MO-010E: the changed-object rules used by Reader 2.

Written after the second assessment. It is not part of the original design.

A changed-object link from Φ to Ψ by a rule T can be read in two directions:

- the brief's definition: Φ (T X) gives Ψ X;
- the other reading: Φ X gives Ψ (T X). -/

open Set Filter Function

namespace MO010E

/-! ## Rule D: all positive integers up to a member of the set -/

section Down

/-- Reader 2's rule D. -/
def down (S : Set ℕ) : Set ℕ := {m | 0 < m ∧ ∃ s ∈ S, m ≤ s}

/-- For an infinite set, D gives all positive integers. -/
theorem down_eq_positive {S : Set ℕ} (h : S.Infinite) : down S = {m | 0 < m} := by
  ext m
  refine ⟨fun hm => hm.1, fun hm => ⟨hm, ?_⟩⟩
  obtain ⟨s, hs, hms⟩ := h.exists_gt m
  exact ⟨s, hs, hms.le⟩

/-- So, in the other reading, "infinite" is linked by D to **any** property of
the positive integers. -/
theorem other_reading_links_everything (Ψ : Set ℕ → Prop) (hΨ : Ψ {m | 0 < m}) :
    ∀ S : Set ℕ, S.Infinite → Ψ (down S) :=
  fun _ h => (down_eq_positive h).symm ▸ hΨ

/-- D keeps and reflects being infinite. -/
theorem down_infinite_iff (S : Set ℕ) : (down S).Infinite ↔ S.Infinite := by
  constructor
  · intro h
    by_contra hS
    obtain ⟨b, hb⟩ := (not_infinite.1 hS).bddAbove
    exact h ((finite_Iic b).subset fun m ⟨_, s, hs, hms⟩ => hms.trans (hb hs))
  · intro h
    rw [down_eq_positive h]
    exact infinite_of_forall_exists_gt fun n => ⟨n + 1, n.succ_pos, n.lt_succ_self⟩

/-- So, in the brief's definition, a link by D from "infinite" says no more
than the same-object link. -/
theorem brief_reading_by_down (Ψ : Set ℕ → Prop) :
    (∀ S : Set ℕ, (down S).Infinite → Ψ S) ↔ ∀ S : Set ℕ, S.Infinite → Ψ S :=
  forall_congr' fun S => by rw [down_infinite_iff]

end Down

/-! ## An encoding that the stated conditions do not clearly exclude -/

section Encoding

/-- The numbers up to which a statement has held so far. -/
def heldSoFar (ψ : ℕ → Set ℕ → Prop) (S : Set ℕ) : Set ℕ := {n | ∀ m ≤ n, ψ m S}

/-- In the brief's definition too, "infinite" can be linked to any statement
of the form "for every number m, ψ m", by this rule. -/
theorem heldSoFar_infinite_iff (ψ : ℕ → Set ℕ → Prop) (S : Set ℕ) :
    (heldSoFar ψ S).Infinite ↔ ∀ m, ψ m S := by
  constructor
  · intro h m
    obtain ⟨n, hn, hmn⟩ := h.exists_gt m
    exact hn m hmn.le
  · intro h
    have : heldSoFar ψ S = univ := eq_univ_of_forall fun _ m _ => h m
    rw [this]
    exact infinite_univ

end Encoding

/-! ## Rule C: restrict to the interval and clip the values -/

section Clip

variable {α δ : Type*} [LinearOrder α] [LinearOrder δ] {a b : α} {f : α → δ}

/-- Reader 2's rule C, for endpoint values in increasing order. -/
def clip (f : α → δ) (hv : f a ≤ f b) (x : Icc a b) : Icc (f a) (f b) :=
  projIcc (f a) (f b) hv (f x)

/-- The clipped function has the limit required on the right. -/
theorem clip_tendsto_atTop (hab : a ≤ b) (hv : f a ≤ f b) :
    Tendsto (clip f hv : Icc a b → _) atTop atTop := by
  refine tendsto_atTop.2 fun t => ?_
  filter_upwards [eventually_ge_atTop (⟨b, hab, le_rfl⟩ : Icc a b)] with x hx
  have hxb : (x : α) = b := le_antisymm x.2.2 hx
  rw [← Subtype.coe_le_coe, clip, hxb, projIcc_right]
  exact t.2.2

/-- The clipped function has the limit required on the left. -/
theorem clip_tendsto_atBot (hab : a ≤ b) (hv : f a ≤ f b) :
    Tendsto (clip f hv : Icc a b → _) atBot atBot := by
  refine tendsto_atBot.2 fun t => ?_
  filter_upwards [eventually_le_atBot (⟨a, le_rfl, hab⟩ : Icc a b)] with x hx
  have hxa : (x : α) = a := le_antisymm hx x.2.1
  rw [← Subtype.coe_le_coe, clip, hxa, projIcc_left]
  exact t.2.1

/-- The brief's direction, for an arbitrary function: if the clipped function
is surjective, then the function takes every value between its endpoints. -/
theorem of_clip_surjective (hab : a ≤ b) (hv : f a ≤ f b)
    (h : Surjective (clip f hv : Icc a b → _)) : Icc (f a) (f b) ⊆ f '' Icc a b := by
  intro t ht
  rcases ht.1.eq_or_lt with rfl | h1
  · exact ⟨a, left_mem_Icc.2 hab, rfl⟩
  rcases ht.2.eq_or_lt with rfl | h2
  · exact ⟨b, right_mem_Icc.2 hab, rfl⟩
  obtain ⟨x, hx⟩ := h ⟨t, ht⟩
  have hx' : max (f a) (min (f b) (f x)) = t := congrArg Subtype.val hx
  refine ⟨x, x.2, ?_⟩
  rcases le_total (f b) (f x) with h3 | h3
  · rw [min_eq_left h3, max_eq_right hv] at hx'
    exact absurd hx' h2.ne'
  rw [min_eq_right h3] at hx'
  rcases le_total (f a) (f x) with h4 | h4
  · rwa [max_eq_right h4] at hx'
  · rw [max_eq_left h4] at hx'
    exact absurd hx' h1.ne

/-- The rule keeps continuity. -/
theorem clip_continuous [TopologicalSpace α] [TopologicalSpace δ] [OrderClosedTopology δ]
    (hv : f a ≤ f b) (hf : ContinuousOn f (Icc a b)) :
    Continuous (clip f hv : Icc a b → _) :=
  (continuous_const.max (continuous_const.min
    (continuousOn_iff_continuous_domRestrict.1 hf))).subtype_mk _

end Clip

end MO010E
