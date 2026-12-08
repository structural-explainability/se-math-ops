/-
MathOpsAxiomAudit.lean (se-math-ops) - Axiom usage of every declaration

WHAT: Loads the built library (the .olean files of the given root modules)
      and records, for every declaration whose module lies under a root,
      the axioms it depends on:

      - axioms: a walk over the declaration bodies loaded here, memoized
        across declarations, for every declaration in scope.
      - lean_collectAxioms: Lean's own `Lean.collectAxioms`, the function
        behind `#print axioms`, for every declaration the walk flags with
        an axiom outside the expected list, and for every
        `leanApiSampleStride`-th declaration in the audit's sorted order.

      `Lean.collectAxioms` starts afresh on each call (measured 0.07 to
      0.6 s per Mathlib declaration on this toolchain), so calling it for
      every declaration would take more than a day; the memoized walk
      covers all of them in minutes. Lean's function confirms every
      flagged declaration and a uniform sample.

      Axioms outside the expected list (for example `sorryAx`,
      `Lean.ofReduceBool`, `Lean.trustCompiler`) are listed explicitly,
      as are checked declarations where the two computations differ.

RUN: From the Mathlib workspace (the runner does this):

        lake env lean --run <path>/MathOpsAxiomAudit.lean <out-dir> \
          propext,Classical.choice,Quot.sound Mathlib Archive Counterexamples

OUT: <out-dir>/axioms.jsonl  one line per declaration
     <out-dir>/summary.json  counts, unexpected axioms, differences

EXIT: 0 no unexpected axioms and no differences among checked declarations
      3 findings recorded (see summary.json)
      2 usage error; anything else is a failure of the audit itself

NOTE: This file is not a `module`, so imports load every part of each
      .olean (exported, server and private), including proof bodies.
NOTE: Not part of Mathlib.
-/
import Lean

open Lean

namespace MathOpsAxiomAudit

/-- A pure environment monad, enough to call `Lean.collectAxioms`. -/
abbrev EnvM := StateM Environment

instance : MonadEnv EnvM where
  getEnv := get
  modifyEnv f := modify f

def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => "def"
  | .thmInfo _ => "theorem"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

/-- Constants a declaration refers to, following `Lean.collectAxioms`. -/
def references : ConstantInfo → Array Name
  | .axiomInfo v => v.type.getUsedConstants
  | .defnInfo v => v.type.getUsedConstants ++ v.value.getUsedConstants
  | .thmInfo v => v.type.getUsedConstants ++ v.value.getUsedConstants
  | .opaqueInfo v => v.type.getUsedConstants ++ v.value.getUsedConstants
  | .quotInfo _ => #[]
  | .ctorInfo v => v.type.getUsedConstants
  | .recInfo v => v.type.getUsedConstants
  | .inductInfo v => v.type.getUsedConstants ++ v.ctors.toArray

abbrev Memo := Std.HashMap Name (Array Name)

/-- Axioms reachable from `c` through loaded declaration bodies. -/
partial def recompute (consts : Std.HashMap Name ConstantInfo) (c : Name) :
    StateM Memo (Array Name) := do
  if let some axs := (← get)[c]? then
    return axs
  -- WHY: a sentinel stops cycles (an inductive and its constructors).
  modify fun m => m.insert c #[]
  let mut acc : NameSet := {}
  match consts[c]? with
  | none => pure ()
  | some ci =>
    if let .axiomInfo _ := ci then
      acc := acc.insert c
    for d in references ci do
      for a in (← recompute consts d) do
        acc := acc.insert a
  let result := acc.toArray.qsort Name.lt
  modify fun m => m.insert c result
  return result

/-- Every this-many-th declaration (in sorted order) is also checked with
`Lean.collectAxioms`. -/
def leanApiSampleStride : Nat := 250

def names (xs : Array Name) : Json :=
  Json.arr (xs.map fun n => Json.str n.toString)

def union (a b : Array Name) : Array Name :=
  ((a ++ b).foldl (fun s n => s.insert n) ({} : NameSet)).toArray.qsort Name.lt

def sameSet (a b : Array Name) : Bool :=
  union a #[] == union b #[]

def usage : String :=
  "usage: lean --run MathOpsAxiomAudit.lean <out-dir> <expected,axioms> <root-module>..."

end MathOpsAxiomAudit

open MathOpsAxiomAudit in
unsafe def audit (outDir expectedCsv : String) (roots : List String) : IO UInt32 := do
  let expected : Array Name :=
    ((expectedCsv.splitOn ",").filter (· ≠ "")).toArray.map String.toName
  let rootNames := roots.toArray.map String.toName
  initSearchPath (← findSysroot)
  let out : System.FilePath := outDir
  IO.FS.createDirAll out
  let imports := rootNames.map fun m => ({ module := m } : Import)
  Lean.withImportModules imports {} fun env => do
    let consts : Std.HashMap Name ConstantInfo :=
      env.constants.map₁.foldl (fun m n c => m.insert n c) {}
    let modules := env.allImportedModuleNames
    let inScope (mod : Name) : Bool := rootNames.any (·.isPrefixOf mod)
    -- Declarations whose module lies under a root, sorted by name.
    let mut selected : Array (Name × Name × ConstantInfo) := #[]
    for (n, ci) in consts do
      if let some idx := env.getModuleIdxFor? n then
        let mod := modules[idx.toNat]!
        if inScope mod then
          selected := selected.push (n, mod, ci)
    selected := selected.qsort fun a b => Name.lt a.1 b.1

    -- WHY: one pass that threads the memo through `StateM`. Keeping the memo
    -- in a loop variable shares it, so every insert copied the whole table
    -- (quadratic over Mathlib's declarations).
    let recomputedAll : Array (Array Name) :=
      Id.run ((selected.mapM fun (d : Name × Name × ConstantInfo) =>
        recompute consts d.1).run' {})
    let mut axiomCounts : Std.HashMap Name Nat := {}
    let mut kindCounts : Std.HashMap String Nat := {}
    let mut unexpected : Array Json := #[]
    let mut differing : Array Json := #[]
    let mut declaredAxioms : Array Json := #[]
    let mut checked := 0
    let mut checkedFlagged := 0
    -- WHY: a handle, not `withFile`, so the loop can update the counters.
    let h ← IO.FS.Handle.mk (out / "axioms.jsonl") .write
    for i in [0:selected.size] do
      let (n, mod, ci) := selected[i]!
      let walked := recomputedAll[i]!
      let flagged := walked.any fun a => !expected.contains a
      let sampled := i % leanApiSampleStride == 0
      let recorded? : Option (Array Name) :=
        if flagged || sampled then
          some (Id.run ((Lean.collectAxioms n : EnvM (Array Name)).run' env))
        else none
      let kind := kindOf ci
      kindCounts := kindCounts.insert kind ((kindCounts.getD kind 0) + 1)
      for a in walked do
        axiomCounts := axiomCounts.insert a ((axiomCounts.getD a 0) + 1)
      let both := match recorded? with
        | some r => union r walked
        | none => walked
      let extra := both.filter fun a => !expected.contains a
      let leanFields : List (String × Json) := match recorded? with
        | some r => [("lean_collectAxioms", names r)]
        | none => []
      let row := Json.mkObj <|
        [("name", Json.str n.toString), ("module", Json.str mod.toString),
         ("kind", Json.str kind), ("axioms", names walked)] ++ leanFields
      h.putStrLn row.compress
      if kind == "axiom" then
        declaredAxioms := declaredAxioms.push <| Json.mkObj
          [("name", Json.str n.toString), ("module", Json.str mod.toString)]
      unless extra.isEmpty do
        unexpected := unexpected.push <| Json.mkObj
          [("name", Json.str n.toString), ("module", Json.str mod.toString),
           ("kind", Json.str kind), ("unexpected", names extra),
           ("confirmed_by_lean_collectAxioms",
             Json.bool (recorded?.any fun r => extra.all r.contains))]
      if let some r := recorded? then
        checked := checked + 1
        if flagged then checkedFlagged := checkedFlagged + 1
        unless sameSet r walked do
          differing := differing.push <| Json.mkObj
            [("name", Json.str n.toString), ("module", Json.str mod.toString),
             ("recorded", names r), ("recomputed", names walked)]
    h.flush
    let axiomRows := (axiomCounts.toArray.qsort fun a b => Name.lt a.1 b.1).map
      fun (a, k) => Json.mkObj [("axiom", Json.str a.toString), ("declarations", toJson k)]
    let kindRows := (kindCounts.toArray.qsort fun a b => a.1 < b.1).map
      fun (k, v) => Json.mkObj [("kind", Json.str k), ("declarations", toJson v)]
    let summary := Json.mkObj
      [("schema", Json.str "se-math-ops/lean-axiom-audit/0.2.0"),
       ("lean_version", Json.str Lean.versionString),
       ("lean_githash", Json.str Lean.githash),
       ("roots", names rootNames),
       ("expected_axioms", names expected),
       ("modules_loaded", toJson modules.size),
       ("constants_loaded", toJson consts.size),
       ("declarations_audited", toJson selected.size),
       ("method", Json.str ("memoized body walk for every declaration; " ++
          "Lean.collectAxioms for flagged declarations and a uniform sample")),
       ("lean_api_sample_stride", toJson leanApiSampleStride),
       ("lean_api_checked", toJson checked),
       ("lean_api_checked_flagged", toJson checkedFlagged),
       ("declarations_by_kind", Json.arr kindRows),
       ("axiom_usage", Json.arr axiomRows),
       ("axioms_declared_in_scope", Json.arr declaredAxioms),
       ("unexpected_axiom_count", toJson unexpected.size),
       ("unexpected_axioms", Json.arr unexpected),
       ("recorded_recomputed_difference_count", toJson differing.size),
       ("recorded_recomputed_differences", Json.arr differing)]
    IO.FS.writeFile (out / "summary.json") (summary.pretty ++ "\n")
    IO.println (s!"audited {selected.size} declarations in {modules.size} modules; " ++
      s!"unexpected axioms: {unexpected.size}; " ++
      s!"checked with Lean.collectAxioms: {checked}; differences: {differing.size}")
    return (if unexpected.isEmpty && differing.isEmpty then 0 else 3)

unsafe def main (args : List String) : IO UInt32 :=
  match args with
  | outDir :: expectedCsv :: roots@(_ :: _) => audit outDir expectedCsv roots
  | _ => do
    IO.eprintln MathOpsAxiomAudit.usage
    return 2
