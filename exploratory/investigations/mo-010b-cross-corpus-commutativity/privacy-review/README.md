# Privacy and portability review

Current-file review requested by the maintainer, 2026-12-07. No Git commands
were executed. Privacy is a construction requirement for future artifacts.

## Scope and corrections

Reviewed the MO-009, MO-009A/B/C and MO-010B research directories, all retained
run JSON and HTML, their analysis/view modules and tests, the browser harness,
and CHANGELOG.md. The standalone cross-corpus HTML delivered outside the
repository was also checked. Scholarly attribution, source quotations, corpus
revisions and mathematical evidence are preserved.

- The browser harness now derives the project root from its own script location,
  defaults scratch to system temp with a unique subdirectory, discovers an
  installed browser dynamically and accepts external paths as parameters.
  Process arguments are passed separately so paths containing spaces work.
- Raw browser DOM, stderr, profiles and screenshots remain private local scratch
  evidence. Public results contain only investigation/run identifiers, pass status
  and assertion counts. Browser error stacks are never copied to public results.
- The original MO-009 execution record's cache example is normalized to a
  caller-supplied location and explicitly marked as a public correction.
  Its entry in `file-hashes.json` is updated; the previous recorded checksum
  and the actual pre-edit checksum remain in `sanitization.json`.
- MO-009A's execution record now describes the portable public harness and
  distinguishes it from the original execution. CHANGELOG workspace examples
  request a caller-supplied workspace instead of assuming a machine location.

Pre-edit bytes of changed files are retained outside the public repository in
private local storage. Public records contain relative filenames, hashes and
categories of correction, never the removed values or private storage location.
Existing research run evidence, metrics and browser-validation results were not
rewritten. New validation is separately identified in this directory.

## Reusable checks and operation

The public harness requires PowerShell 7 and an installed Chromium-based browser.
From the repository root:

```powershell
./exploratory/investigations/mo-009a-recurring-constructions/browser-check.ps1
```

Optional parameters are `-ProjectRoot`, `-ScratchRoot`, `-BrowserPath` and
`-PublicResultPath`. The last refuses to overwrite existing results. Keep raw
scratch outside the repository. Only deliberately selected structured results
belong in public research records.

Run `audit.py` through the existing Python environment from any working directory.
It resolves the repository from its location, scans the declared scope and emits
only filenames, categories, counts and hashes. It checks the current account and
machine identifiers dynamically, filesystem-path patterns and common secret
formats. It is a screening tool, not a guarantee against every possible secret.
The University of Texas source bibliography URL is explicitly classified
as public scholarly evidence and retained; it is not a local environment path.

## Validation and remaining limits

The revised harness is tested on Windows with PowerShell 7 and Edge, including
a scratch directory containing spaces. Other operating systems have not been
executed; an explicit browser path may be needed there. No browser installation,
download or new proof verification is performed.

The initial revised-harness run completed assertions but failed to save its
public result because the destination directory was absent. Parent creation was
added before the successful recorded rerun. Old execution evidence is preserved
separately; new public result hashes are listed in `sanitization.json`.

This review covers this agent's files, not an exhaustive audit of independently
maintained corpus acquisition/verification records or the entire repository.
Private scratch and raw browser logs must not be published wholesale. Future
exports should select safe fields at creation time and keep environment-dependent
diagnostics private rather than relying on later string replacement.

Model: `Codex (GPT-6 family; exact runtime identifier not exposed):OpenAI:privacy review and portable implementation`.
Tools: `functions.exec:orchestration`; `exec_command/PowerShell:local inspection and checks`;
`apply_patch:scoped edits`; `request_permissions:write scope`;
`mcp__codex_app__update_running_summary:progress labeling`; `uv/Python:existing-environment scan and hashes`;
`Microsoft Edge:local headless validation`. No Git operation or historical review.
