# <Project name>

<One sentence: what this is and who it's for.>

<Owner> approves every push and owns the code. Give evidence (the command and its output), not claims.
Read `STATE.md` first; rewrite it whole before you finish (see "STATE.md" below).

## Commands

- Fast check (run after every change): `<one test file / changed module, e.g. pytest tests/test_x.py>`
- Full check (before commit): `<whole suite + lint + typecheck>`
- Run: `<how to start it headless or with a text view>`
- Scripts: `<scripts/ and what each one does>`. Check here before writing a helper. Fix or extend an existing script instead of writing another, and script any steps you repeat.

Checks print PASS/FAIL with the number that decided it. Show the command and its output when you say something works.
Final reports list every change, every failure, and anything assumed, skipped or not tested.

## Rules

<Only what the code can't tell you. Each rule has its reason. Delete any rule that never fires.>

- <Decision not in the code, e.g. "SQLite, not Postgres: single-user desktop app. Don't relitigate.">
- <Misleading code, e.g. "src/legacy/ is live but don't copy its patterns.">
- No new dependencies without asking (each one is code we maintain).
- Never weaken, skip, or delete a test to get green. If a check is wrong, say so and ask.
- Changes to tests, thresholds, or CI config go in their own commit, with the reason, for the owner to review.
- <Architecture rule enforced by a check, e.g. "core/ never imports ui/ (checked by `make arch`).">

## Ask before

- Public interfaces and data models, auth and secrets, migrations or deletes, anything touching money or personal data.

## Docs

- Before touching <area>, read `docs/<area>.md`.

## Open questions (ask, don't decide)

- <Question>: <options, your current lean>

## STATE.md

One screen, rewritten whole (not appended) at the end of each session: what passes and fails with numbers, what changed, what waits on the owner (each with a recommendation), what's next.

## Compact instructions

Keep the verdict output, the files changed, and any open question.
