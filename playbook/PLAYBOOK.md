# Agentic Engineering Playbook

How to build software with Claude Code like an engineer: fast, verified, and owned by a person. Short on purpose; each section gives the rule, why it holds, and where it came from.

**Use it in a new project:** paste this into Claude Code from the project folder.

```text
Read https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/SETUP.md
and set this project up the way it describes. Interview me first about anything you can't
learn from the repo.
```

## You own what you ship

This isn't vibe coding. Agents write the code, but the person who approves a merge or a push owns it, as if they'd typed it themselves. Everything below exists to make that ownership real, not nominal.

- **Owning doesn't mean reading every line.** Robert C. Martin has said he no longer reads his agents' code. Instead he hems it in with tests, mutation testing, coverage, and complexity and dependency checks. The usual objection is the right one: who checks the constraints? You do. You own the gates, and you answer for what they let through.
- **Your part:**
  - approve the spec and the definition of done;
  - own the checks and every change to them;
  - read the parts where a passing check proves little ([Quality gates](#quality-gates-you-own));
  - sign off on anything irreversible.

  Claude does the rest, fast.
- **Write it into the repo:** one line in `CLAUDE.md` ("the owner approves every push; show evidence, not claims") and a pull request template the approver fills in.
- **If you can't explain a change to a reviewer, don't merge it.** "The AI wrote it" isn't an answer in a postmortem.

*Sources: [Coverage of Martin's no-review approach and the debate](https://startupfortune.com/uncle-bob-martin-says-he-no-longer-reads-ai-generated-code-and-the-developer-world-is-split/) (secondhand; the original post wasn't found).*

## The three files

| File | Holds | Changes |
|---|---|---|
| `CLAUDE.md` | Rules that hold every session: commands, traps, decisions not in the code | Rarely; prune it |
| `STATE.md` | Where things stand right now: what passes, what fails (with numbers), what waits on you | Every session, rewritten whole |
| `LOOP.md` | How to work unattended: pick, do, verify, record, stop | When a round goes wrong |

The plan (scope, milestones, risks, decisions) goes in `ROADMAP.md` (see [Run it like a project](#run-it-like-a-project)). Everything else (specs, design notes, runbooks) lives in `docs/` and is pointed to, not pasted in. Procedures you repeat become skills. Starter versions: [`templates/`](templates/).

## Keep CLAUDE.md lean

`CLAUDE.md` is loaded into every session, so every line costs a little attention on every task, relevant or not. It should hold only what Claude can't learn by reading the repo:

- **How to check work:** the exact build, test, and lint commands, and how to run one test.
- **Where the code misleads:** an old pattern that must not be copied, a directory that looks dead but isn't.
- **Decisions that aren't in the code:** "we chose X over Y, don't relitigate".
- **Anything you've corrected twice.** Anthropic's own team adds a review rule only once the same miss shows up in two PRs, and prunes rules regularly.

Length matters: Anthropic's agent-memory research found longer instruction files lower adherence. Auto memory loads only the first 200 lines or 25 KB of `MEMORY.md`, so keep indexes short and link to detail.

The test before adding a line: could Claude find this by reading the code, and would it actually look? If both are yes, leave it out. Don't describe the file layout; Claude reads it faster than you can write it.

- **Point, don't paste.** "Before touching the renderer, read docs/render.md" costs one line. Rules for one part of the tree go in `.claude/rules/` with a `paths:` filter, so they load only there.
- **Give each rule its reason.** "No floats in sim/ (determinism across machines)" lets Claude handle the edge case the rule didn't foresee.
- **If a line keeps being ignored, IMPORTANT won't fix it.** Either the file is too long or the rule can't have exceptions, which makes it a hook (below).
- **Personal preferences** go in `CLAUDE.local.md`, gitignored.

`/init` writes a first draft; most of the work after that is deleting lines. The official guidance is under 200 lines; under 60 is better.

*Sources: [Best practices](https://code.claude.com/docs/en/best-practices), [Memory](https://code.claude.com/docs/en/memory), [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory), [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/).*

## Keep a STATE.md

Sessions end, get compacted, crash, or move to another machine. `STATE.md` is the one screen that lets any session (or you, on your phone) pick up cold.

- **Rewrite it whole, don't append.** A log grows until nobody reads it. State is "what's true now"; history lives in git.
- **Numbers, not adjectives.** "bench: 4.1 ms/tick, budget 5 ms, PASS" beats "performance is good".
- **Separate what waits on a person.** A short "Waits on you" list with a recommendation for each item turns a pile of questions into yes/no answers.
- **Read at the start, rewrite at the end.** Put that one line in `CLAUDE.md`.
- **Not the backlog.** Open work goes in a roadmap or issues; `STATE.md` says which item is next and why.
- **Say what it's for, not a rigid recording rule.** In Anthropic's tests, a fixed rule ("record only failures") cut the benefit of memory; stating its purpose and letting the model judge did better.
- **Check it against reality.** Wrong notes persist and get trusted. The verdict lines should be pasted from tool output, not remembered.

Anthropic's agent-memory research backs the one-small-file approach. In its longest-running test, a model that wrote about ten notes, kept a small goal/plan/next-steps file and rewrote it as it went, did far better than one that wrote 413 files.

*Source: [The components of agent memory](https://www.anthropic.com/research/components-of-agent-memory).*

## Plan before code

Most token waste is building the wrong thing well. For anything that touches several files:

1. **Get interviewed.** "Interview me until you could write the spec, then write it to SPEC.md." Claude asks multiple-choice questions about the parts you haven't pinned down.
2. **Plan in plan mode** (Shift+Tab). Claude reads and proposes; nothing is edited until you approve.
3. **Write decisions down with their owner.** A "Decisions (don't relitigate)" table stops every new session from reopening settled questions. An "Open questions (ask, don't decide)" list keeps Claude from deciding them silently.
4. **Cut the work into milestones that each end in a printed verdict** (next section). "Done" is a command's output, not a feeling.
5. **Build from a fresh session.** The spec is the context; the planning conversation isn't needed and costs tokens on every turn.

*Sources: [Best practices: brainstorm first](https://code.claude.com/docs/en/best-practices), [Common workflows](https://code.claude.com/docs/en/common-workflows).*

## Run it like a project

With an agent doing the typing, your job is closer to a project manager's: set the scope, cut it into deliverables, decide, manage risk, and accept the work. Standard project management practices map almost one to one, and most of them live in files the agent reads every session.

| Practice | In an agentic project | Where |
|---|---|---|
| Scope statement | What this is, what's out of scope, what "done" means for this milestone | `SPEC.md`, top of `CLAUDE.md` |
| Work breakdown | Milestones small enough to finish and verify in a session or a loop round, each with a verdict | `ROADMAP.md` |
| Acceptance criteria | A check that prints PASS/FAIL with a number; the owner accepts on evidence | Verdict tools, PR template |
| Roles (who decides, who does) | Owner decides scope, priorities, and anything irreversible; the agent does and proposes | Ownership line in `CLAUDE.md`, "may not" list in `LOOP.md` |
| Change control | Settled decisions aren't reopened without the owner; changes to checks go in their own commit | Decisions table, `CODEOWNERS` |
| Risk register | Known risks with a planned response; open questions the agent must not decide | `ROADMAP.md` risks, open questions in `CLAUDE.md` |
| Status report | One screen: verdicts with numbers, what changed, what's blocked, what's next | `STATE.md` |
| Escalation | Blocked items go to the owner with options and a recommendation, and work moves on | "Waits on you" in `STATE.md` |
| Budget | Token and time limits per task or run; spend tracked | `--max-budget-usd`, `--max-turns`, `/usage` |
| Lessons learned | A miss seen twice becomes a rule or a check; rules that never fire get cut | `CLAUDE.md`, hooks |
| Handover | A standalone handoff doc and a first prompt | Handoff file |

**Let the agent do the paperwork; you make the calls.** Claude is good at drafting the work breakdown from a spec, a risk register from the code ("what here is most likely to break, and how would we know?"), estimates in sessions or rounds, a status summary from `git log` and the verdicts, and a retrospective of the last milestone. It shouldn't set priorities, accept its own work, or decide what's in scope. Those are the owner's calls, and they're most of what ownership means.

**Small batches.** One milestone at a time, each ending in a verdict, each merged before the next starts. Small changes are cheap to review, cheap to revert, and keep `STATE.md` honest.

## Verdicts: tests and iteration speed

Claude stops when the work looks done. Give it something that comes back pass or fail and it can close the loop itself: change, run, read, fix, run again.

- **Tools print verdicts.** Every check prints `PASS`/`FAIL` with the number that decided it: `bench: FAIL 7.2 ms/tick (budget 5.0)`. One line Claude can read beats a wall of logs it has to interpret.
- **Make the invisible visible.** Claude can't see your screen. A headless mode, a text dump of game state, a screenshot step, or a state hash turns "looks right" into something checkable.
- **Speed is the multiplier.** A check that takes 3 seconds gets run after every edit; one that takes 3 minutes gets skipped. Keep a fast tier (one test file, the changed module) and a full tier (before commit). Put both commands in `CLAUDE.md`.
- **Ask for evidence.** "Show the command and its output" instead of "all tests pass".
- **Guard the guards.** Tell Claude never to weaken a test, mock away the thing under test, or loosen a threshold to get green; if a check is wrong, it says so and asks. Lock thresholds that only ratchet one way in a file.
- **Flaky tests: never skip, sleep, or retry to get green.** Find the cause. If that fails, delete the test and write down why.
- **Three strikes.** If the same check still fails after three rounds of fixes, stop and bring in a person; the fourth try is rarely the one that works.
- **A `verify` skill** that builds, starts, and drives the app the way a user would catches what unit tests miss. Run it, the tests, and the linters before every PR.
- **Enforce the must-pass ones.** A `Stop` hook that runs the check and exits 2 on failure sends Claude back to work; the turn doesn't end until it's green.
- **Review with fresh eyes.** `/code-review`, or a read-only reviewer subagent comparing the diff to `SPEC.md`, isn't anchored on the reasoning that wrote the code.

*Sources: [Best practices: give Claude a check](https://code.claude.com/docs/en/best-practices), [Hooks](https://code.claude.com/docs/en/hooks), [How the Claude Code team thinks about verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/).*

## Quality gates you own

Tests say the code does what the tests check. They don't say the tests check much, or that the design will survive the next fifty agent edits. Agents write code faster than anyone can review it line by line, so architecture and quality have to be checks, too.

- **Test the tests with mutation testing.** It changes the code on purpose (flips a `<`, deletes a line) and expects a test to fail. Surviving mutants show what your suite doesn't really check. Coverage alone can't tell you this: an agent can reach 100% coverage with tests that assert nothing. Tools: mutmut (Python), Stryker (JS/TS, C#), PIT (Java), cargo-mutants (Rust).
- **Acceptance tests in the problem's own language.** Scenarios a non-programmer could read (Gherkin, or a plain table of input and expected output), written or approved by you. This is the spec, in executable form.
- **Architecture as a check.** Layer rules ("core never imports ui", "no floats in sim/", "only db/ talks to the database") enforced in CI, not hoped for. Tools: import-linter (Python), dependency-cruiser (JS/TS), ArchUnit (Java). Or a ten-line grep script that fails the build.
- **Limits that only ratchet down:** cyclomatic complexity, function and file length, duplication. Agents tend to grow files and copy code instead of extracting it. Keep the limits in a file the check reads, so loosening one shows up as a diff you have to approve.
- **Read by risk, not by volume.** Read every line of the code where a passing check proves little:
  - public interfaces and data models (expensive to change later);
  - auth, permissions, and secrets;
  - migrations and anything that deletes;
  - concurrency;
  - money and personal data;
  - **any change to the checks themselves**: tests, thresholds, CI config. An agent stuck on red will "fix" the check if it can.
- **Protect the gates mechanically.** A `CODEOWNERS` entry on tests, thresholds, and CI so changes need your review; branch protection so nothing merges red; a hook that blocks edits to the limits file.
- **Record decisions as you make them.** One short decision record per significant choice (context, decision, consequences). Next month, neither you nor the agent will remember why.

## Prompts

**Be specific about what only you know:** the file, the symptom, what "fixed" looks like, which of two approaches you prefer, and how much you want ("be ambitious: empty states, errors, keyboard nav" vs "smallest fix").

| Instead of | Try |
|---|---|
| fix the login bug | login fails after the session times out; look at token refresh in src/auth/, write a failing test that reproduces it, then fix it |
| make it faster | bench says 7.2 ms/tick against a 5 ms budget; profile step(), fix the top cost, rerun bench |

**Let Claude rewrite your prompt.** For anything big, ask first: "Rewrite this as a precise task: goal, constraints, definition of done, open questions. Don't start." Edit its version, then run it. The same move works for `CLAUDE.md`: "Rewrite this to the lean-CLAUDE.md rules; list what you cut and why."

**Anti-prompts: say what not to do, once, with the reason.** The useful ones are the failure modes you've actually seen:

- No new dependencies without asking (each one is code we maintain).
- Don't refactor outside the task's files.
- Never weaken, skip, or delete a test to make it pass.
- Don't claim done without running the check and showing the output.
- Don't decide anything on the open-questions list.
- Don't change tests, thresholds, or CI config in the same change as the code they check.

Keep this list short and real. Ten speculative don'ts dilute the three that matter. A positive form often works better ("change only files under src/auth/").

**"Think hard" and "be thorough" are just words.** How hard Claude thinks is the effort setting. Scope words ("be ambitious") still help, because scope is information only you have.

**Steer early.** Watch the first minute and press `Esc` the moment it drifts. After two failed corrections, `/clear` and write one better prompt that folds in what you learned; a third correction just adds failed attempts to the context.

*Source: [Best practices](https://code.claude.com/docs/en/best-practices).*

## Tokens and context

Every request resends the whole conversation, so you pay for every old turn on every new one.

- **`/clear` between unrelated tasks.** It's free. `/rename` first if you'll come back.
- **`/compact` with a focus** ("keep the API changes and test commands") on long sessions. Compaction rules can live in `CLAUDE.md` under a "Compact instructions" heading.
- **Keep big output out of the conversation.** Pipe long logs to a file and grep them, or hand them to a subagent that returns a summary.
- **Specific prompts read fewer files.** "Improve this codebase" scans everything.
- **Turn off MCP servers you aren't using.** Their tool lists sit in context anyway.
- **Move procedures from `CLAUDE.md` to skills.** A skill costs its one-line description until it's used.
- **Watch background spend.** A `/loop`, a goal check, and subagents all send requests while you're away. `/usage` breaks spend down by skill, subagent, and MCP server.

*Source: [Manage costs](https://code.claude.com/docs/en/costs).*

## Subagents without the burn

A subagent is a fresh context: it knows only its brief, and you see only its summary. It's the same model (or a smaller one), so you get parallelism or fresh eyes, not a smarter answer. It costs its own tokens, and often time, because it re-gathers context you already had.

**Worth it for:**
- Independent pieces of work running at once.
- Wide searches or long test output you only need the conclusion of.
- A reviewer that didn't write the code.
- A job that should have fewer tools (a read-only reviewer: `tools: Read, Grep, Glob`).

**Not worth it for:** a lookup you could do in two tool calls, a check you'll redo yourself anyway, or splitting one tightly coupled change across agents.

**Spend less:**
- `model: haiku` in the definitions of agents doing mechanical work (finding callers, checking links).
- Ask for short summaries back, so twenty results don't flood your context.
- Brief it like a peer: goal, what's ruled out, which files, explicit scope. A vague brief costs a second run.
- Don't hand it your conclusion to "verify"; it tends to come back confirmed. Give it the code and the question.
- **Agent teams can use about 7x the tokens of a normal session** (each teammate is its own Claude). Use them for big, separable work only.

**Projects with parallel threads (beta):** each thread is a full cloud session on its own branch, so a project hits usage limits faster than one session. Set a cheaper model or lower effort for the workers than for the coordinator.

**Parallel sessions:** give each lane its own git worktree and its own status file (`state/<lane>.md`). Lanes talk through files (`state/handoffs/`), not shared context. Heavy jobs (full test suites, builds) take a lock so two lanes don't fight over the CPU.

*Sources: [Subagents](https://code.claude.com/docs/en/sub-agents), [Best practices: what subagents cost](https://code.claude.com/docs/en/best-practices), [Projects, redesigned](https://claude.com/resources/articles/projects-redesigned).*

## LOOP.md: working unattended

`/loop` repeats a prompt in an open session; `/schedule` runs in the cloud on a timer; `claude -p` runs once from a script. All of them need the same five answers before you walk away:

1. **What does done look like?** A failing test to turn green, a spec, a verdict line.
2. **Can it check its own work?** The verdict tools, a `Stop` hook, a review step.
3. **What may it touch?** Permission rules, a worktree, the one branch it may push.
4. **What stops it?** `--max-turns`, `--max-budget-usd`, a round limit, "stop when the queue is empty".
5. **Where does the result go, and who signs off?** A commit, a PR, `STATE.md`, and a person who approves anything irreversible.

`LOOP.md` writes those answers down once, so the loop prompt stays short: `/loop do one round per LOOP.md`. Each round is small and leaves the repo green: pick one item, do it, run the verdict, record the result (commit + `STATE.md`), and stop or pick the next. When blocked, it writes the question to "Waits on you" and moves to something else instead of guessing.

Don't run a loop in a long conversation; every round re-reads it. Start a fresh session for the loop.

*Sources: [Best practices: let Claude run without you](https://code.claude.com/docs/en/best-practices), [Headless](https://code.claude.com/docs/en/headless).*

## Rules vs guarantees

Everything you write (prompt, `CLAUDE.md`, skill) is advice Claude usually follows. Everything you configure (hooks, permission deny rules, the sandbox, CI) is enforced every time.

- **Must always or never happen? Make it a hook or a deny rule.** "Never edit src/gen/", "always run the formatter after an edit", "typecheck must pass before stopping".
- **A preference? Write it down and let Claude judge.** With the code in front of it, Claude is usually better placed to decide whether a guideline fits than a rule written in advance.
- **Watch what "Don't ask again" saves.** Approving a command permanently can store that command, or its prefix, as an allow rule in `.claude/settings.local.json`, along with any token or password typed into it. Keep that file gitignored, and never approve a command with a secret in it. Pass secrets through environment variables instead. Researchers have found real credentials committed this way in public repos.
- **Repeated procedures become skills** (`.claude/skills/<name>/SKILL.md`). Add `disable-model-invocation: true` to anything with side effects (releases, deploys), so only you can start it.

*Sources: [Best practices: deterministic vs not](https://code.claude.com/docs/en/best-practices), [Skills](https://code.claude.com/docs/en/skills), [Hooks](https://code.claude.com/docs/en/hooks), [Settings](https://code.claude.com/docs/en/settings), [Apiiro on leaked "Don't ask again" secrets](https://apiiro.com/blog/coding-agents-leaking-secrets-github-dont-ask-again).*

## Handoffs

When work moves to another machine, a teammate, or a new session, write a handoff file that stands on its own: the goal, the decisions table, the rules, the first-session checklist, the open questions, and a ready-to-paste first prompt. The receiving session should need nothing else. Point to the living plan, and say which wins if the two disagree.

## Keeping this playbook current

This page is reviewed against the [feed](../index.html) it ships with. New releases, posts, and threads land there every two hours. A review round (see the repo's `CLAUDE.md`) reads what arrived since the last review and changes this page only when something changes practice. Each section names its sources. Advice that goes stale gets cut, not kept for history.
