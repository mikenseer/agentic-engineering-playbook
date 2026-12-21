# Review instructions

Read by `/code-review` and Code Review from the default branch (or a protected base branch), never from the pull request. Protect the default branch: without protection, Code Review ignores the nit cap, the exclusions and any folder files. Project context lives in `CLAUDE.md`; keep this file to what changes a review.

This is the root file. A folder that needs stricter rules (payments, auth, migrations) can have its own `REVIEW.md`; reviews of changes under that folder follow both.

## What Important means here

Important: the change breaks behavior, loses or leaks data, weakens a check, or blocks a rollback. Examples for this project: `<incorrect results in X, unscoped queries, secrets or personal data in logs, migrations that aren't backward compatible>`.

Style, naming and refactoring suggestions are Nit at most.

## Cap the nits

Report at most five Nits per review.

## Evidence

- Every finding names a `file:line` and a concrete way it fails: an input, a state, a result.
- Behavior claims cite the code, not an inference from a name.
- If you can't describe how it fails, don't report it.

## Do not report

- Anything CI already enforces: `<lint, formatting, type errors>`.
- Generated files: `<paths>`, lockfiles.
- `<vendored or third-party paths>`.

## Always check

- Tests, thresholds or CI changed in the same commit as the code they check.
- A test was weakened, skipped or deleted to get green.
- A fix silences a symptom (capped log, swallowed exception, added retry) instead of fixing the cause.
- `<project rule, e.g. new API routes have an integration test>`
- `<what must never happen, from CLAUDE.md or SPEC.md>`
