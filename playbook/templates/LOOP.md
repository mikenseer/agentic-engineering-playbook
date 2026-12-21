# LOOP

How to work when nobody is watching. Start with: `/loop do one round per LOOP.md` in a fresh session.

## One round

1. **Read** `STATE.md`. If it says to stop, stop.
2. **Pick** one item: the first unblocked row in `<docs/roadmap.md or the issue label>`. Small enough to finish and verify in this round.
3. **Do** it on `<branch / worktree>`. Touch only the files the item needs.
4. **Verify**: run `<full check>`. Green or it doesn't count. If it's red and you can't fix it in this round, revert your change.
5. **Record**: commit with a message saying what changed and the verdict line. Rewrite `STATE.md`.
6. **Continue or stop** (below).

## Done means

`<full check>` prints PASS, and the item's own verdict (named in the row) prints PASS. Show both outputs in the commit message or `STATE.md`.

## You may

- Edit code and tests under `<paths>`.
- Commit and push to `<branch>`.
- Add rows to the roadmap for problems you find (don't fix them in the same round).
- Add a row to script any steps you repeat every round.

## You may not

- Decide anything on the open-questions list in `CLAUDE.md`. Write it under "Waits on you" with a recommendation and pick another item.
- Weaken a test, a threshold, or a check.
- Add dependencies, change CI, or touch `<protected paths>`.
- Push to `<main / protected branches>`, deploy, publish, or delete data.

## Stop when

- The queue has no unblocked items.
- The same check still fails after three rounds of fixes: write what you tried to "Waits on you".
- The verdict got worse two rounds in a row: revert to the last passing commit and write what happened to "Waits on you".
- `<N>` rounds have run since the owner last wrote in `STATE.md`.
- Anything would need a decision on the "may not" list.

## When blocked

Write the question under "Waits on you" in `STATE.md` (options + your recommendation), mark the item blocked, move on. Never guess on a blocked item.
