/-
Copyright (c) 2018-2021 Ada Example. All rights reserved.
Released under Apache 2.0 license as described in the file LICENSE.
Authors: Ada Example
-/
module

public import Mathlib.Order.Basic

/-!
# Group definitions

Cites [author2001] in brackets.
-/

namespace Toy.Group.Inner

/-- A class. -/
class MyGroup (G : Type) where
  one : G

structure Pair where
  a : Nat

end Inner

theorem in_group : True := trivial

end Toy.Group

/-- docs `sorry` inside a comment is not counted -/
theorem uses_sorry : True := by sorry
