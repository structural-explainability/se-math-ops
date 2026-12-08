/-
Copyright (c) 2020 Ada Example, Brook Sample. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Ada Example, Brook Sample,
  Cy Third & Dee Fourth
-/
module

public import Batteries.Tactic.Basic
public meta import Aesop

/-!
# Basic order facts

A toy module. See [A. Author, *Orders*][author2001] and also [Other][missingKey].
Notation like R[X][Y] is not a citation.
-/

namespace Toy.Order

/-- A documented definition. -/
def double (n : Nat) : Nat := n + n

@[simp]
theorem double_zero : double 0 = 0 := rfl

-- theorem commented_out : True := trivial
/- block comment /- nested -/ theorem still_comment : True := trivial -/

lemma string_lemma : "-- not a comment" = "-- not a comment" := rfl

theorem char_lemma : ('"' : Char) = '"' := rfl

private noncomputable def hidden : Nat := 0

instance (priority := 100) instNamed : Inhabited Nat := ⟨0⟩

instance : Inhabited Bool := ⟨true⟩

example : True := trivial

end Toy.Order

theorem _root_.Global.fact : True := trivial
