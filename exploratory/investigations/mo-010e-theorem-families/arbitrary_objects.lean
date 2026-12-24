import Mathlib.Analysis.PSeries
import Mathlib.Order.Lattice.Nat
import Mathlib.Order.Interval.Set.UnorderedInterval
import Mathlib.Logic.Equiv.List
import Mathlib.Tactic

/-! MO-010E: links between forms, with the subject theorem removed.

Each statement is about an arbitrary set of naturals or an arbitrary
function between linear orders. Primality and continuity are never used. -/

open Set OrderDual

namespace MO010E

/-! ## Sets of naturals: "there is always a further one" and "infinite" -/

section Sets

variable (A : Set ℕ)

theorem unbounded_le_iff_lt :
    (∀ n, ∃ p, n ≤ p ∧ p ∈ A) ↔ ∀ n, ∃ p, n < p ∧ p ∈ A :=
  ⟨fun h n => let ⟨p, hp, hA⟩ := h (n + 1); ⟨p, hp, hA⟩,
   fun h n => let ⟨p, hp, hA⟩ := h n; ⟨p, hp.le, hA⟩⟩

theorem unbounded_iff_not_bddAbove :
    (∀ n, ∃ p, n < p ∧ p ∈ A) ↔ ¬BddAbove A := by
  rw [not_bddAbove_iff]
  exact forall_congr' fun n => exists_congr fun p => and_comm

theorem not_bddAbove_iff_infinite : ¬BddAbove A ↔ A.Infinite :=
  ⟨infinite_of_not_bddAbove, fun h hb => h hb.finite⟩

theorem infinite_iff_equiv_nat : A.Infinite ↔ Nonempty (A ≃ ℕ) := by
  constructor
  · intro h
    have := h.to_subtype
    exact ⟨(nonempty_denumerable A).some.eqv⟩
  · rintro ⟨e⟩
    exact infinite_coe_iff.1 (Infinite.of_injective e.symm e.symm.injective)

theorem unbounded_iff_real_bound :
    (∀ n : ℕ, ∃ p, n < p ∧ p ∈ A) ↔ ∀ r : ℝ, ∃ p : ℕ, r < p ∧ p ∈ A := by
  constructor
  · intro h r
    obtain ⟨n, hn⟩ := exists_nat_gt r
    obtain ⟨p, hp, hA⟩ := h n
    exact ⟨p, hn.trans (by exact_mod_cast hp), hA⟩
  · intro h n
    obtain ⟨p, hp, hA⟩ := h n
    exact ⟨p, by exact_mod_cast hp, hA⟩

theorem unbounded_iff_next :
    (∀ n, ∃ p, n < p ∧ p ∈ A) ↔
      ∀ n, ∃ p, n < p ∧ p ∈ A ∧ ∀ z, n < z → z < p → z ∉ A := by
  classical
  constructor
  · intro h n
    have hs := Nat.find_spec (h n)
    exact ⟨Nat.find (h n), hs.1, hs.2, fun z hz hzp hA =>
      Nat.find_min (h n) hzp ⟨hz, hA⟩⟩
  · intro h n
    obtain ⟨p, hp, hA, -⟩ := h n
    exact ⟨p, hp, hA⟩

/-- Infinite does not give a member between `n` and `2n`: a one-way link. -/
theorem not_infinite_imp_bertrand :
    ∃ A : Set ℕ, A.Infinite ∧ ¬∀ n, n ≠ 0 → ∃ p, p ∈ A ∧ n < p ∧ p ≤ 2 * n := by
  refine ⟨{p | 3 ≤ p}, not_bddAbove_iff_infinite _ |>.1 ?_, fun h => ?_⟩
  · rw [not_bddAbove_iff]
    exact fun n => ⟨n + 3, by simp, by omega⟩
  · obtain ⟨p, hA, -, h2⟩ := h 1 one_ne_zero
    simp only [mem_ofPred_eq] at hA
    omega

/-- Infinite does not give a divergent sum of reciprocals: the squares. -/
theorem not_infinite_imp_not_summable :
    ∃ A : Set ℕ, A.Infinite ∧ Summable (A.indicator fun n : ℕ => (1 : ℝ) / n) := by
  have inj : Function.Injective fun n : ℕ => n ^ 2 := Nat.pow_left_injective two_ne_zero
  refine ⟨range fun n : ℕ => n ^ 2, infinite_range_of_injective inj, ?_⟩
  rw [← inj.summable_iff (fun x hx => indicator_of_notMem hx _)]
  have : (range fun n : ℕ => n ^ 2).indicator (fun n : ℕ => (1 : ℝ) / n) ∘ (fun n => n ^ 2)
      = fun n : ℕ => 1 / (n : ℝ) ^ 2 := by
    funext n
    simp
  rw [this]
  exact Real.summable_one_div_nat_pow.2 one_lt_two

/-- A divergent sum of reciprocals does give infinite. -/
theorem infinite_of_not_summable
    (h : ¬Summable (A.indicator fun n : ℕ => (1 : ℝ) / n)) : A.Infinite := fun hf =>
  h (summable_of_hasFiniteSupport (hf.subset support_indicator_subset))

end Sets

/-! ## Functions between linear orders: the value property on `[a, b]` -/

section Functions

variable {α δ : Type*} [LinearOrder α] [LinearOrder δ] {a b : α} (f : α → δ)

theorem closed_iff_open (hab : a ≤ b) :
    Icc (f a) (f b) ⊆ f '' Icc a b ↔ Ioo (f a) (f b) ⊆ f '' Ioo a b := by
  constructor
  · rintro h t ⟨h1, h2⟩
    obtain ⟨c, ⟨hc1, hc2⟩, rfl⟩ := h ⟨h1.le, h2.le⟩
    exact ⟨c, ⟨lt_of_le_of_ne hc1 fun e => h1.ne (by rw [e]),
      lt_of_le_of_ne hc2 fun e => h2.ne (by rw [e])⟩, rfl⟩
  · rintro h t ⟨h1, h2⟩
    rcases h1.eq_or_lt with rfl | h1
    · exact ⟨a, left_mem_Icc.2 hab, rfl⟩
    rcases h2.eq_or_lt with rfl | h2
    · exact ⟨b, right_mem_Icc.2 hab, rfl⟩
    obtain ⟨c, hc, rfl⟩ := h ⟨h1, h2⟩
    exact ⟨c, Ioo_subset_Icc_self hc, rfl⟩

theorem closed_iff_Ico (hab : a ≤ b) :
    Icc (f a) (f b) ⊆ f '' Icc a b ↔ Ico (f a) (f b) ⊆ f '' Ico a b := by
  constructor
  · rintro h t ⟨h1, h2⟩
    obtain ⟨c, ⟨hc1, hc2⟩, rfl⟩ := h ⟨h1, h2.le⟩
    exact ⟨c, ⟨hc1, lt_of_le_of_ne hc2 fun e => h2.ne (by rw [e])⟩, rfl⟩
  · rintro h t ⟨h1, h2⟩
    rcases h2.eq_or_lt with rfl | h2
    · exact ⟨b, right_mem_Icc.2 hab, rfl⟩
    obtain ⟨c, hc, rfl⟩ := h ⟨h1, h2⟩
    exact ⟨c, Ico_subset_Icc_self hc, rfl⟩

theorem closed_iff_Ioc (hab : a ≤ b) :
    Icc (f a) (f b) ⊆ f '' Icc a b ↔ Ioc (f a) (f b) ⊆ f '' Ioc a b := by
  constructor
  · rintro h t ⟨h1, h2⟩
    obtain ⟨c, ⟨hc1, hc2⟩, rfl⟩ := h ⟨h1.le, h2⟩
    exact ⟨c, ⟨lt_of_le_of_ne hc1 fun e => h1.ne (by rw [e]), hc2⟩, rfl⟩
  · rintro h t ⟨h1, h2⟩
    rcases h1.eq_or_lt with rfl | h1
    · exact ⟨a, left_mem_Icc.2 hab, rfl⟩
    obtain ⟨c, hc, rfl⟩ := h ⟨h1, h2⟩
    exact ⟨c, Ioc_subset_Icc_self hc, rfl⟩

/-- The decreasing case for `f` is the increasing case for `f` with its
values reversed: a changed object, for any `f`. -/
theorem decreasing_iff_reversed :
    Icc (f b) (f a) ⊆ f '' Icc a b ↔
      Icc ((toDual ∘ f) a) ((toDual ∘ f) b) ⊆ (toDual ∘ f) '' Icc a b := by
  constructor
  · rintro h t ⟨h1, h2⟩
    obtain ⟨c, hc, e⟩ := h (a := ofDual t) ⟨h2, h1⟩
    exact ⟨c, hc, congrArg toDual e⟩
  · rintro h t ⟨h1, h2⟩
    obtain ⟨c, hc, e⟩ := h (a := toDual t) ⟨h2, h1⟩
    exact ⟨c, hc, congrArg ofDual e⟩

/-- For one and the same function the increasing case does not give the
decreasing case. -/
theorem not_increasing_imp_decreasing :
    ∃ f : ℕ → ℕ, Icc (f 0) (f 1) ⊆ f '' Icc 0 1 ∧ ¬Icc (f 1) (f 0) ⊆ f '' Icc 0 1 := by
  refine ⟨fun n => if n = 0 then 2 else 0, by simp, fun h => ?_⟩
  obtain ⟨c, -, hc⟩ := h (a := 1) ⟨by simp, by simp⟩
  dsimp only at hc
  split_ifs at hc; omega

theorem unordered_iff_both (hab : a ≤ b) :
    uIcc (f a) (f b) ⊆ f '' uIcc a b ↔
      Icc (f a) (f b) ⊆ f '' Icc a b ∧ Icc (f b) (f a) ⊆ f '' Icc a b := by
  rw [uIcc_of_le hab]
  constructor
  · exact fun h => ⟨Icc_subset_uIcc.trans h, Icc_subset_uIcc'.trans h⟩
  · rintro ⟨h1, h2⟩
    rcases le_total (f a) (f b) with h | h
    · rwa [uIcc_of_le h]
    · rwa [uIcc_of_ge h]

end Functions

end MO010E
