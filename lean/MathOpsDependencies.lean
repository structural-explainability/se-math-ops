/-
MathOpsDependencies.lean (se-math-ops) - Declaration-level references

WHAT: Loads the built library (the .olean files of the given root modules)
      and records, for every declaration whose module lies under a root,
      the constants its elaborated type and its elaborated value refer to.
      These are direct references only, read from the kernel terms.

      References include what automation inserted (instances, simp
      lemmas, auxiliary `_proof_` and `match_` declarations). They show
      what the kernel term uses, not what an author consciously relied on.
      Nothing here is transitive and nothing is filtered or classified.

RUN: From the Mathlib workspace (the dependency runner does this):

        lake env lean --run <path>/MathOpsDependencies.lean <out-dir> \
          Mathlib Archive Counterexamples

OUT: <out-dir>/dependencies.jsonl  one line per declaration:
       name, module, kind, internal (Lean-generated name),
       type_refs, value_refs, constructors (inductive types)
     <out-dir>/summary.json        counts

EXIT: 0 success, 2 usage error, anything else a failure.

NOTE: This file is not a `module`, so imports load every part of each
      .olean, including proof bodies.
NOTE: Independent of verification: it reads whatever artifacts the
      workspace holds; the runner records where they came from.
NOTE: Not part of Mathlib. Not yet run (prepared for review).
-/
import Lean

open Lean

namespace MathOpsDependencies

def kindOf : ConstantInfo → String
  | .axiomInfo _ => "axiom"
  | .defnInfo _ => "def"
  | .thmInfo _ => "theorem"
  | .opaqueInfo _ => "opaque"
  | .quotInfo _ => "quot"
  | .inductInfo _ => "inductive"
  | .ctorInfo _ => "constructor"
  | .recInfo _ => "recursor"

def value? : ConstantInfo → Option Expr
  | .defnInfo v => some v.value
  | .thmInfo v => some v.value
  | .opaqueInfo v => some v.value
  | _ => none

def sorted (xs : Array Name) : Array Name :=
  (xs.foldl (fun s n => s.insert n) ({} : NameSet)).toArray.qsort Name.lt

def names (xs : Array Name) : Json :=
  Json.arr (xs.map fun n => Json.str n.toString)

def usage : String :=
  "usage: lean --run MathOpsDependencies.lean <out-dir> <root-module>..."

end MathOpsDependencies

open MathOpsDependencies in
unsafe def extract (outDir : String) (roots : List String) : IO UInt32 := do
  let rootNames := roots.toArray.map String.toName
  initSearchPath (← findSysroot)
  let out : System.FilePath := outDir
  IO.FS.createDirAll out
  let imports := rootNames.map fun m => ({ module := m } : Import)
  Lean.withImportModules imports {} fun env => do
    let modules := env.allImportedModuleNames
    let inScope (mod : Name) : Bool := rootNames.any (·.isPrefixOf mod)
    let mut selected : Array (Name × Name × ConstantInfo) := #[]
    for (n, ci) in env.constants.map₁ do
      if let some idx := env.getModuleIdxFor? n then
        let mod := modules[idx.toNat]!
        if inScope mod then
          selected := selected.push (n, mod, ci)
    selected := selected.qsort fun a b => Name.lt a.1 b.1

    let mut typeEdges := 0
    let mut valueEdges := 0
    let mut internal := 0
    let mut withValue := 0
    let h ← IO.FS.Handle.mk (out / "dependencies.jsonl") .write
    for (n, mod, ci) in selected do
      let typeRefs := sorted ci.type.getUsedConstants
      let valueRefs := match value? ci with
        | some v => sorted v.getUsedConstants
        | none => #[]
      typeEdges := typeEdges + typeRefs.size
      valueEdges := valueEdges + valueRefs.size
      if n.isInternal then internal := internal + 1
      if (value? ci).isSome then withValue := withValue + 1
      let ctors : List (String × Json) := match ci with
        | .inductInfo v => [("constructors", names v.ctors.toArray)]
        | _ => []
      let row := Json.mkObj <|
        [("name", Json.str n.toString), ("module", Json.str mod.toString),
         ("kind", Json.str (kindOf ci)), ("internal", Json.bool n.isInternal),
         ("type_refs", names typeRefs), ("value_refs", names valueRefs)] ++ ctors
      h.putStrLn row.compress
    h.flush
    let summary := Json.mkObj
      [("schema", Json.str "se-math-ops/lean-dependencies/0.1.0"),
       ("lean_version", Json.str Lean.versionString),
       ("lean_githash", Json.str Lean.githash),
       ("roots", names rootNames),
       ("modules_loaded", toJson modules.size),
       ("declarations", toJson selected.size),
       ("declarations_with_value", toJson withValue),
       ("internal_names", toJson internal),
       ("type_reference_edges", toJson typeEdges),
       ("value_reference_edges", toJson valueEdges)]
    IO.FS.writeFile (out / "summary.json") (summary.pretty ++ "\n")
    IO.println s!"recorded {selected.size} declarations, \
      {typeEdges} type and {valueEdges} value references"
    return 0

unsafe def main (args : List String) : IO UInt32 :=
  match args with
  | outDir :: roots@(_ :: _) => extract outDir roots
  | _ => do
    IO.eprintln MathOpsDependencies.usage
    return 2
