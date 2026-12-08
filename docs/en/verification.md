# Lean Verification

Status: tiers A and B ran on 2026-12-07 (run `20261207T214500Z`), and
dependency extraction on the same artifacts (run `20261208T002203Z`).
Tiers C and D are prepared.

The procedure checks the pinned Mathlib snapshot
(`2026-12-07-6ab08a03`, revision `6ab08a03`) with Mathlib's own tooling.
It is separate from the source scan behind the
[Mathlib inventory](explore/mathlib/index.md), which reads Lean as text.

## Results of Run `20261207T214500Z`

Tiers A and B, Windows 11, Windows PowerShell 5.1, 46 minutes in all.

- **Tier B.** `leanchecker --fresh` replayed `Mathlib`, `Archive` and
  `Counterexamples` through Lean's kernel. All three passed.
- **Tier A.**
  - The cache fetch, the Lake status checks (up to date, no warnings,
    no I/O errors), `mk_all --check` and `lake lint` all succeeded.
  - The axiom audit covered 608,072 declarations in 11,393 loaded modules.
  - Axiom usage: `propext` in 507,466 declarations, `Quot.sound` in
    465,549 and `Classical.choice` in 410,066.
  - No declaration uses `sorryAx`, and `Mathlib`, `Archive` and
    `Counterexamples` declare no axioms of their own.
  - 42 definitions, and no theorems, use `lcProof`, an unsafe constant
    of Lean core. Lean's own function confirmed all 42. Forty are
    `unsafe` definitions (`FP` rounding functions and several `Repr`
    instances among them). The other two are compiler-generated names in
    `Mathlib.Util.VersoRoles`. Because `lcProof` is outside the expected
    list, tier A is recorded as completed with findings.
  - 2,475 declarations were checked with `Lean.collectAxioms`: the 42
    flagged ones and every 250th. The audit's walk and Lean's function
    agree on all of them.

`uv run se-math-ops mathlib evidence` summarizes the run and confirms
every recorded checksum.

## Results of Dependency Run `20261208T002203Z`

Run with `-VerificationRunId 20261207T214500Z`, in the workspace that run
checked, about 170 s in all.

- `MathOpsDependencies.lean` recorded 608,072 declarations in 11,393
  loaded modules, the same counts as the axiom audit.
  - 594,257 have a value.
  - 218,856 have Lean-generated (internal) names.
  - Type references: 10,135,259 edges. Value references: 16,655,498.
- `references/dependencies.jsonl` is 706 MB, one line per declaration.
- The runner records the artifacts' provenance as stated, not checked. A
  comparison of its `artifacts-workspace.tsv` with the verification
  run's `artifacts-cached.tsv` found:
  - every `.olean`, `.olean.private` and `.olean.server` file identical;
  - 13 additional `mk_all` files, built by the verification run's
    `mk_all --check` step after its listing was taken;
  - one changed file, `Mathlib/CategoryTheory/Functor/ReflectsIso/Balanced.olean.hash`
    (15 bytes before, 16 after), which Lake rewrote during the
    verification run's status checks.

So the extracted references come from the same compiled library that
tier B replayed through the kernel.

MO-010A uses these records to check Mathlib's deprecated aliases against
their documented replacements.

## Tiers

Each tier is selected on its own. Every log line, step record and
evidence manifest names the tier it belongs to.

| Tier | Name               | What it establishes                                                                                                                                                                                   | What it does not                                                                                                   |
| ---- | ------------------ | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | ------------------------------------------------------------------------------------------------------------------ |
| A    | artifact-check     | Mathlib's cached build artifacts match this source tree; Lake reports the targets up to date without warnings; `mk_all` and the library linters run; the axiom audit lists every declaration's axioms | Proofs are not re-checked by the kernel. The artifacts were built by Mathlib CI and are trusted as built           |
| B    | kernel-replay      | Every declaration loaded from the artifacts is replayed through Lean's kernel in a fresh environment (`leanchecker --fresh`)                                                                          | Not an independent verifier. It trusts Lean's kernel and `.olean` loading; leanchecker's own documentation says so |
| C    | source-rebuild     | The library is rebuilt from source in a separate clone without downloaded artifacts, then checked as in tier A                                                                                        | Trusts the toolchain and the machine. Byte differences from the cached artifacts are recorded, not interpreted     |
| D    | independent-kernel | The environment is exported (`lean4export`) and checked by a separately written kernel (`nanoda`), as Mathlib CI does daily                                                                           | Trusts the exporter and nanoda. Covers the `Mathlib` root only, as in Mathlib CI                                   |

Policy:

- Default: tiers A and B.
- Alternative: tier A only.
- Tier C: optional source reproduction.
- Tier D: optional independent kernel verification.

A tier A result is never described as kernel-checked. The manifest field
`kernel_replayed` is true only when tier B ran and succeeded, and
`se-math-ops mathlib evidence` reports an inconsistency otherwise.

## Step Kinds

Lake's build status for cached artifacts comes from stored build logs, so
it says what was recorded when Mathlib CI built them. The procedure
therefore distinguishes step kinds and does not rely on build status
alone:

| Kind                           | Meaning                                                     | Steps                                                                                                                               |
| ------------------------------ | ----------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------- |
| `download`                     | Fetches files                                               | `lake exe cache get Mathlib Archive Counterexamples`                                                                                |
| `cached-status`                | Lake reports up-to-date targets and replays stored warnings | `lake build --no-build --wfail Archive`, `... Counterexamples`, `lake build --no-build -q --iofail Mathlib Archive Counterexamples` |
| `executed-check`               | Runs a check now                                            | `lake exe mk_all --check`, `lake lint -- --trace`, axiom audit                                                                      |
| `kernel-replay`                | Lean's kernel re-checks declarations now                    | `lake env leanchecker -v --fresh <root>`                                                                                            |
| `source-build`                 | Elaborates and compiles from source now                     | `lake build -q --iofail ...`                                                                                                        |
| `export`, `independent-kernel` | Export and second-kernel check                              | `lean4export`, `nanoda_bin`                                                                                                         |
| `record`                       | The runner records facts (checksums, checkouts)             | artifact listings, package revisions                                                                                                |

The commands are those of Mathlib CI at the pinned revision:
`.github/workflows/build_template.yml` (build status, `mk_all`, `lake lint`)
and `.github/workflows/daily.yml` (`check-leanchecker`, `check-nanoda`).

## Axioms and `sorry`

`lean/MathOpsAxiomAudit.lean` loads the built library and records, for
every declaration under `Mathlib`, `Archive` and `Counterexamples`, the
axioms it depends on:

- **every declaration**: a walk over the loaded declaration bodies,
  memoized across declarations;
- **checked by Lean**: `Lean.collectAxioms`, the function behind
  `#print axioms`, for every declaration the walk flags and for every
  250th declaration in the audit's sorted order.

`Lean.collectAxioms` starts afresh on each call: 0.07 to 0.6 s per Mathlib
declaration was measured, which is more than a day for the whole library.
The memoized walk covers every declaration in minutes, and Lean's function
confirms each flagged declaration and a uniform sample.
`summary.json` records how many declarations were checked.

As a positive control, an audit of `Counterexamples` that omitted
`Classical.choice` from the expected list flagged all 1,043 declarations
that use it. Lean's function confirmed every one, with no differences
in 1,045 checks.

Expected axioms: `propext`, `Classical.choice`, `Quot.sound`. Any other
axiom (for example `sorryAx`, `Lean.ofReduceBool`, `Lean.trustCompiler`)
is listed by declaration, as is any checked declaration where the two
computations differ. An elaborated `sorry` appears as `sorryAx`, so this check
finds `sorry` from the built terms rather than from warnings. Mathlib's
own nanoda configuration also permits `Lean.trustCompiler`; ours lists it
as unexpected so that it is reported explicitly.

## Dependencies

Declaration-level references are extracted separately and do not depend
on a verification run: `lean/MathOpsDependencies.lean` records, for every
declaration, the constants its elaborated type and value refer to. The
references include what automation inserted (instances, `simp` lemmas,
auxiliary `_proof_` declarations). They record what the kernel term uses,
not what an author relied on.

Module-level imports are already available from the source scan; the
`import-graph` tool that Mathlib depends on (`lake exe graph`) offers
Lake's own view if needed.

## Procedure

### Prerequisites

Done by a person:

1. Install [elan](https://github.com/leanprover/elan). It manages Lean
   toolchains in `~/.elan`, independent of this repository's uv
   environment.
2. Clone Mathlib outside this repository, at the pinned revision, without
   line-ending conversion (the preflight compares Git blob ids):

```powershell
git -c core.autocrlf=false clone https://github.com/leanprover-community/mathlib4 C:\lean\mathlib-6ab08a03
```

```powershell
git -C C:\lean\mathlib-6ab08a03 checkout --detach 6ab08a033f29692d52a38863426c26b85ddbd89e
```

For tier C, make a second clone the same way (for example
`C:\lean\mathlib-6ab08a03-source`). For tier D, build `lean4export` and
`nanoda_lib` as Mathlib's `daily.yml` does and pass their paths.

### Plan

```powershell
.\lean\Invoke-MathlibVerification.ps1 -Workspace C:\lean\mathlib-6ab08a03
```

This checks every one of the 8,885 pinned files in the clone by size and
Git blob id, confirms the revision from `.git/HEAD` without running Git,
looks for unpinned `.lean` files, checks free disk space against the
estimates, and prints each step. It runs nothing and writes nothing.

### Execution

```powershell
.\lean\Invoke-MathlibVerification.ps1 -Workspace C:\lean\mathlib-6ab08a03 -Execute
```

Other selections:

```powershell
.\lean\Invoke-MathlibVerification.ps1 -Workspace C:\lean\mathlib-6ab08a03 -Tiers A -Execute
```

```powershell
.\lean\Invoke-MathlibVerification.ps1 -SourceWorkspace C:\lean\mathlib-6ab08a03-source -Tiers C,B -Execute
```

An interrupted run resumes with the same run id; steps that already
succeeded are kept, and a run id cannot be reused with different inputs:

```powershell
.\lean\Invoke-MathlibVerification.ps1 -Workspace C:\lean\mathlib-6ab08a03 -RunId 20261208T090000Z -Execute
```

Dependencies, independently:

```powershell
.\lean\Invoke-MathlibDependencies.ps1 -Workspace C:\lean\mathlib-6ab08a03 -Execute
```

Read the evidence (runs no Lean):

```powershell
uv run se-math-ops mathlib evidence
```

### Linux and macOS

Run the same scripts with PowerShell 7 (`pwsh ./lean/Invoke-MathlibVerification.ps1 ...`),
or run the commands directly from the clone. Tiers A and B:

```bash
curl https://elan.lean-lang.org/elan-init.sh -sSf | sh
git -c core.autocrlf=false clone https://github.com/leanprover-community/mathlib4 ~/lean/mathlib-6ab08a03
cd ~/lean/mathlib-6ab08a03 && git checkout --detach 6ab08a033f29692d52a38863426c26b85ddbd89e
export MATHLIB_CACHE_DIR=~/lean/mathlib-6ab08a03-mathlib-cache
lake --version && lake env lean --version
lake exe cache get Mathlib Archive Counterexamples                    # A
lake build --no-build --wfail Archive                                 # A
lake build --no-build --wfail Counterexamples                         # A
lake build --no-build -q --iofail Mathlib Archive Counterexamples     # A
lake exe mk_all --check                                               # A
LEAN_ABORT_ON_PANIC=1 lake lint -- --trace                            # A
lake env lean --run /path/to/se-math-ops/lean/MathOpsAxiomAudit.lean out/axioms \
  propext,Classical.choice,Quot.sound Mathlib Archive Counterexamples # A
lake env leanchecker -v --fresh Mathlib                               # B
lake env leanchecker -v --fresh Archive                               # B
lake env leanchecker -v --fresh Counterexamples                       # B
```

Record command lines, exit codes, timings and SHA-256 of every log by
hand, or use the script under `pwsh`, which does so. `/usr/bin/time -v`
reports peak memory on Linux.

## Evidence

Each run writes
`corpus/derived/mathlib/<version>/verification/<run-id>/` (not tracked by
Git; register a run under `results/` to preserve it):

| File                                 | Content                                                                                                                                                                     |
| ------------------------------------ | --------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `verification.json`                  | Manifest: tiers with status, what each establishes and does not, statement, `kernel_replayed`, axiom summary, every step record, SHA-256 of every other file                |
| `run.json`                           | The inputs the run is bound to (pins, revision, tiers, workspaces, audit script checksum)                                                                                   |
| `run-amendments.jsonl`               | Script corrections accepted when resuming (key, old and new SHA-256, time); `run.json` itself is never rewritten                                                            |
| `preflight.json`                     | Workspace checks against the pins, tools, disk plan                                                                                                                         |
| `steps/<id>.json`                    | Command, executable, SHA-256 of the scripts it ran, working directory, environment, start and end, seconds, exit code, status, sampled peak memory, disk use, log checksums |
| `logs/`                              | Standard output and error of every step, verbatim                                                                                                                           |
| `cache-files.tsv`, `artifacts-*.tsv` | Downloaded cache files and build artifacts with sizes and SHA-256                                                                                                           |
| `axioms-*/`                          | Axiom audit: `axioms.jsonl` (one line per declaration), `summary.json`                                                                                                      |
| `export/`                            | Tier D export, its checksum and the nanoda configuration                                                                                                                    |

Paths under the home folder are written as `~` so the evidence carries no
user names.

## Resource Estimates

Measured in run `20261207T214500Z` (Windows 11, tiers A and B). Each
step's JSON record holds its time, disk change and sampled peak memory.

| Step                                                 | Time          | Peak memory |
| ---------------------------------------------------- | ------------- | ----------- |
| `lake exe cache get Mathlib Archive Counterexamples` | 89 s          | 0.4 GiB     |
| Hashing the downloaded cache files                   | 9 s           |             |
| Hashing the build artifacts                          | 378 s         |             |
| Lake status checks (three)                           | 4 to 7 s each | 0.4 GiB     |
| `mk_all --check`                                     | 15 s          | 1.3 GiB     |
| `lake lint -- --trace`                               | 125 s         | 9.1 GiB     |
| Axiom audit                                          | 264 s         | 8.4 GiB     |
| `leanchecker --fresh Mathlib`                        | 1,020 s       | 6.9 GiB     |
| `leanchecker --fresh Archive`                        | 396 s         | 3.8 GiB     |
| `leanchecker --fresh Counterexamples`                | 420 s         | 3.8 GiB     |
| All steps of tiers A and B                           | 2,731 s       | 9.1 GiB     |

The toolchain install took about 190 s in an earlier setup step.

Measured in dependency run `20261208T002203Z`: hashing the build
artifacts 119 s; extraction 50 s at 7.9 GiB peak memory.

Estimates for what has not yet run, and for disk:

| Item                                          | Estimate                                                             | Basis                               |
| --------------------------------------------- | -------------------------------------------------------------------- | ----------------------------------- |
| Toolchain download                            | 0.7 GB (Windows `.tar.zst` 687,858,042 bytes)                        | Release asset size                  |
| Toolchain installed                           | about 3 GB                                                           | Estimate                            |
| Clone at the pinned revision                  | 0.2 to 1 GB (more with full history)                                 | Estimate; pinned files total 103 MB |
| Tier A: cache download and unpacked artifacts | about 12 GB                                                          | Estimate                            |
| Tier C                                        | 2 to 6 hours on 8 or more cores; 16 GB RAM advised; about 12 GB disk | Estimate                            |
| Tier D export                                 | several GB of text                                                   | Estimate                            |

The preflight refuses to start when free space is below the estimate plus
a 20% margin (`-DiskMarginPercent`, `-AllowLowDisk`).

## Independence from the Python Instrument

- Lean, Lake and the toolchain are managed by elan, outside uv. No Python
  dependency involves Lean.
- Workspaces and the Mathlib cache live outside this repository; the
  preflight refuses a workspace inside it.
- The PowerShell runners start Lean and Lake; Python only reads the
  evidence they write (`se-math-ops mathlib evidence`).

## Limitations and Open Items

- Tiers A and B have run on Windows PowerShell 5.1. The runners' plan,
  resume and refusal paths were also exercised with stub commands on
  Windows PowerShell 5.1 and PowerShell 7. The dependency runner
  ran once (`20261208T002203Z`). Tiers C and D are prepared; their first
  runs will add measured figures.
- `v4.37.0-rc2` is a prerelease toolchain, as pinned by Mathlib.
- Mathlib's cache does not verify downloaded bytes against a published
  digest; it identifies inputs, not bytes. The run records SHA-256 of
  what was downloaded, which makes later comparison possible but does
  not authenticate it.
- Lean core now includes an NDJSON exporter (`LeanExport`); Mathlib CI
  still uses the standalone `lean4export`. Tier D follows Mathlib CI.
- Tier D checks the `Mathlib` root only, as Mathlib CI does.
- Windows may need long paths enabled for deep `.lake` trees.
- `lake exe cache get` without arguments fetched Mathlib's artifacts but
  not Archive's or Counterexamples' (first run, 2026-12-07, stopped and
  kept as `20261207T211000Z`). The runner now names every root.
- In the second run (`20261207T214500Z`) the axiom audit first failed to
  compile (`scoped` is a Lean keyword). The corrected script is recorded
  as an amendment when the run is resumed.
- Two resumed audits were stopped for speed. The first kept its memo
  table in a loop variable, so each insert copied the table. The second
  called `Lean.collectAxioms` for every declaration. The audit now threads
  its memo through one pass and checks a sample with Lean's function.
  Each script version is recorded in `run-amendments.jsonl`.
