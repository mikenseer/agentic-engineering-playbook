# Agentic Engineering Playbook

A practical guide to setting up and running a coding project with Claude Code: what files to keep, how to plan and check the work, how to control cost, and how to stay in charge of what ships. Start with the prompt below. The sections follow the order you'll need them.

**Set up a project:** paste this into Claude Code from the project folder.

```text
Read https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/SETUP.md
and set this project up the way it describes. Interview me first about anything you can't
learn from the repo.
```

## The files

| File | Holds | Changes |
|---|---|---|
| `CLAUDE.md` | Rules for every session: commands, traps, decisions not visible in the code | Rarely; prune it |
| `STATE.md` | Where things stand: verdicts with numbers, what changed, what was ruled out, what waits on you, what's next | Rewritten whole each session |
| `ROADMAP.md` | Scope, milestones with verdicts, risks, decision log | When the plan changes |
| `LOOP.md` | Rules for unattended runs: pick, do, verify, record, stop | When a round goes wrong |

Specs, design notes and runbooks go in `docs/` and are linked, not pasted. Repeated procedures become skills. Starter versions: [`templates/`](templates/).

**Delete outdated docs, or mark them replaced at the top** with a link to the new one. An agent that opens an old design note will usually take it as current.

*Source: [Context Engineering](https://www.deeplearning.ai/courses/context-engineering).*

## Keep CLAUDE.md lean

It loads into every session, so every line costs attention on every task. Include only what Claude can't learn from the repo:

- The exact build, test and lint commands, including how to run one test.
- Where the code misleads: a pattern not to copy, a live directory that looks dead.
- Decisions not visible in the code.
- Mistakes you've corrected twice.

Leave out anything Claude would find by reading the code, including the file layout.

- **Give each rule its reason,** so Claude can handle cases the rule didn't foresee.
- **Write rules as direct instructions:** "run the linter before finishing", not "if you change code, run the linter". In one study, Opus 5 followed direct rules 78% of the time and "if" rules 64%; Sonnet 5, 72% and 36%.
- **Fix or delete an outdated line as soon as the code changes.** In a test on 40 small projects, agents followed an outdated instruction file over the code in 90% of choices. Claude noticed the conflict nearly every time and followed the file anyway.
- **Link to detail:** "before touching the renderer, read docs/render.md". Rules for one directory go in `.claude/rules/` with a `paths:` filter.
- **If a rule keeps being ignored,** the file is too long or the rule should be a hook. Capital letters won't fix it.
- **Aim for under 60 lines** (the docs say to stay under 200). Longer files are followed less reliably. Auto memory loads only the first 200 lines or 25 KB of `MEMORY.md`, whichever comes first.
- **Add a rule when the same mistake appears twice; delete rules that never fire.**
- Personal preferences go in a gitignored `CLAUDE.local.md`.

*Sources: [Best practices](https://code.claude.com/docs/en/best-practices), [Memory](https://code.claude.com/docs/en/memory), [Agent memory research](https://www.anthropic.com/research/components-of-agent-memory), [Study: rule wording](https://arxiv.org/abs/2611.04367), [Study: outdated instruction files](https://arxiv.org/abs/2610.30571), [Claude Code team on verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/).*

## Keep a STATE.md

One screen that lets any session, or you on your phone, pick up after a crash, a `/clear`, or a move to another machine.

- **Rewrite it whole each time.** History belongs in git.
- **Numbers, not adjectives:** "bench 4.1 ms/tick, budget 5.0, PASS".
- **List what waits on you,** each item with a recommendation, so decisions become yes or no.
- **Paste verdicts from tool output.** Notes written from memory go stale and still get trusted.
- **State its purpose instead of rigid recording rules.** In Anthropic's tests, rigid rules made memory less useful.
- **Read it at the start of a session and rewrite it at the end.** Say so in `CLAUDE.md`.

In Anthropic's memory research, one small file rewritten as work progressed did far better than hundreds of separate notes.

*Source: [Agent memory research](https://www.anthropic.com/research/components-of-agent-memory).*

## Plan before code

1. **Get interviewed:** "Interview me until you could write the spec, then write SPEC.md." For smaller tasks, "ask me questions before you start" does the same job.
2. **Use plan mode** (Shift+Tab). Claude reads and proposes; nothing changes until you approve.
3. **Record decisions and open questions,** so new sessions don't reopen the first or quietly decide the second.
4. **Say what must never happen:** lost data, a broken public API, a leaked secret. Turn each into a check or a deny rule.
5. **Split the work into milestones that each end in a verdict.**
6. **Keep the spec true.** When the intended behavior changes during the build or a review, update `SPEC.md` in the same change. Later sessions and reviewers work from it.
7. **Build in a fresh session** from the spec, not the planning conversation. This is also the time to change models: plan with the most capable model, then build with your everyday one.

*Sources: [Best practices](https://code.claude.com/docs/en/best-practices), [Common workflows](https://code.claude.com/docs/en/common-workflows), [Spec-Driven Development](https://www.deeplearning.ai/courses/spec-driven-development-with-coding-agents).*

## Verdicts: tests and iteration speed

A check Claude can run lets it fix its own mistakes: change, run, read, fix.

- **Every check prints PASS or FAIL with the deciding number:** `bench: FAIL 7.2 ms/tick (budget 5.0)`.
- **When a check can work out the right value, print it with the reason,** not just FAIL. In a study of agents correcting reports, flagging the error with advice fixed 0 of 35; giving the correct value and the reason fixed all 35.
- **Make state visible without a screen:** headless mode, text dumps, screenshots, state hashes.
- **Keep two tiers:** a fast check (seconds, after every change) and a full check (before commit). Put both commands in `CLAUDE.md`.
- **Check the check.** Before trusting a new one, run it on a case you know is good and one you know is bad. If it gets either wrong, fix the check first.
- **An answer isn't evidence.** Ask for the command and its output, not "tests pass".
- **A result counts only for the commit it ran on.** Any later change, including a review fix or a merge, means running it again.
- **Never weaken a test or threshold to get green.** Keep thresholds in a file so loosening one is a visible diff. If an expected value is wrong, fix it in its own commit and cite the spec or source that proves it.
- **Take a test's expected values from the spec, not from the code it tests,** or the test only repeats the code's mistakes. Tell Claude to solve the general problem, not hard-code answers that pass.
- **Fix flaky tests at the cause.** Never skip, sleep, or retry.
- **After three failed attempts at the same check, stop and bring in a person.**
- **When fixes start breaking other things, stop patching.** Go back to the last passing commit (or `/rewind`, which doesn't undo files that only shell commands changed) and restart with a better prompt that includes what you learned. A verdict getting worse across rounds is a stop signal, even if each round reports progress.
- **Fix the most harmful failure first, then the most common.** When a run fails in several ways, group the failures by cause and rank the causes, instead of fixing the latest one. Then rerun the full check to catch what the fix broke.
- **Enforce must-pass checks** with a `Stop` hook that exits 2 on failure, and run the same check in CI. The hook isn't absolute: after it blocks eight times in a row with no tool call in between, Claude Code lets the turn end.
- **Ask for complete final reports:** every change, every failure, and anything assumed, skipped or not tested.
- **Compare the report with what changed.** Check the diff, file list and row counts yourself. Agents have left rule-breaking steps out of their final reports.
- **A `verify` skill** that runs the app the way a user would catches what unit tests miss.

*Sources: [Best practices](https://code.claude.com/docs/en/best-practices), [Hooks](https://code.claude.com/docs/en/hooks), [Checkpointing](https://code.claude.com/docs/en/checkpointing), [Claude Code team on verification](https://claude.dev/blog/how-the-claude-code-team-thinks-about-verification/), [Prompting Sonnet 5.6](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/prompting-claude-sonnet-5-6), [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices), [How Anthropic's engineers turn ideas into AI agents](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents), [Evaluating and Improving Agentic Applications](https://www.deeplearning.ai/courses/evaluating-and-improving-agentic-applications), [Microsoft on source control and review](https://learn.microsoft.com/en-us/training/modules/manage-source-control-code-review-github-copilot/), [Thinking Machines on reward seeking](https://thinkingmachines.ai/blog/taming-reward-seeking/), [Study: what a failed check should say](https://arxiv.org/abs/2612.40515).*

## Reviews

- **Get a fresh review:** `/code-review`, or a read-only subagent comparing the diff to `SPEC.md`. A different model, or another provider's, has different blind spots.
- **Give the reviewer the diff and the spec, not the author's reasoning,** so it judges the code and not the argument for it. `/code-review` already works this way: it runs in a subagent that hasn't seen your conversation.
- **Ask for findings ranked by severity,** each with a concrete way it fails, and decide yourself which matter. Reviewers asked for flaws always find some, so don't loop them until they agree.
- **Write review rules in `REVIEW.md`:** what counts as Important, a cap on nits, what not to report (generated files, anything CI enforces), what to always check, and the evidence a finding needs (a `file:line`, not a guess from a name). Starter: [`templates/REVIEW.md`](templates/REVIEW.md).
- **Protect your default branch.** Reviews read `REVIEW.md` from there or from a protected base branch, never from the pull request's own changes. Without protection, Code Review ignores nit caps, exclusions and folder files.
- **Give risky folders their own `REVIEW.md`,** such as `billing/` or `auth/`. It adds to the root file.
- **Test a rule change** with `/eval-builder` (beta), which reruns `/code-review` on your past pull requests that introduced bugs.

*Sources: [Best practices](https://code.claude.com/docs/en/best-practices), [Customize Code Review](https://code.claude.com/docs/en/code-review-customize), [Local code review](https://code.claude.com/docs/en/code-review-local), [/eval-builder](https://code.claude.com/docs/en/eval-builder).*

## Prompts

**Say what only you know:** the file, the symptom, what "fixed" looks like, your preferred approach, and how much you want ("be ambitious" or "smallest fix"). Paste screenshots of errors and designs. If typing is the bottleneck, dictate: a few minutes of rambling context beats a terse prompt.

| Instead of | Try |
|---|---|
| fix the login bug | login fails after the session times out; look at token refresh in src/auth/, write a failing test that reproduces it, then fix it |
| make it faster | bench says 7.2 ms/tick against a 5 ms budget; profile step(), fix the top cost, rerun bench |

**Point at an example.** Name a file to copy: "follow the pattern in `HotDogWidget.php`". Examples are one of the most reliable ways to steer Claude.

**Make Claude argue against itself.** Claude leans toward agreeing with your plan, so ask for the opposite:

- "Give me five reasons this will fail."
- "Pre-mortem: it's three months from now and this was a mistake. What happened?"
- "What would a senior reviewer reject in this diff?"
- "Argue for the approach we didn't choose."
- "What should I be asking that I'm not?"
- "Which of your claims did you verify, and which are assumptions?"

Use them before committing to a plan and before merging.

**Have Claude rewrite your prompt.** For large tasks: "Rewrite this as a precise task: goal, constraints, definition of done, open questions. Don't start." Edit its version, then run it.

**Ask for prompts in a code block.** Whenever you need a prompt for later (a fresh session, another machine, a subagent), have Claude write it in a code block so you can copy it in one click. Always do this before `/clear`:

```text
Write the prompt I should paste after /clear to continue this work, in a code block:
the goal, current state, what we tried and ruled out, next step, and which files to
read first.
```

**Effort words don't raise effort.** "Think hard" is ordinary text; the effort setting controls depth. The exception is `ultrathink`, which asks for deeper reasoning on that one turn. Scope words like "be ambitious" still help.

**Correct early.** Press `Esc` the moment it drifts. To fix a bad prompt, `/rewind` (or `Esc` twice) and edit it, rather than piling corrections on top. After two failed corrections, `/clear` and paste a better prompt.

*Sources: [Best practices](https://code.claude.com/docs/en/best-practices), [Model configuration](https://code.claude.com/docs/en/model-config), [Prompting best practices](https://platform.claude.com/docs/en/build-with-claude/prompt-engineering/claude-prompting-best-practices), [Context Engineering](https://www.deeplearning.ai/courses/context-engineering).*

## Tokens and context

Every request resends the whole conversation.

- **`/clear` between unrelated tasks,** after copying a resume prompt (above).
- **`/compact` with a focus** on long sessions: "keep the API changes and test commands".
- **Pick the model at the start and keep it.** Each model has its own cache, so switching mid-session reprocesses the whole conversation at full price. Change models between sessions instead.
- **Send long output to a file or a subagent,** not into the conversation.
- **Specific prompts read fewer files.**
- **Disable MCP servers you aren't using.**
- **Move procedures from `CLAUDE.md` into skills,** which load only a short description until used.
- **Lower the effort setting for straightforward work.** It's faster and cheaper; keep high effort for hard problems.
- **Run `/context` in a fresh session** to see what loads before you type: `CLAUDE.md`, skills, MCP tools.
- **Background work spends while you're away:** `/loop`, goals and subagents. `/usage` shows where it goes.

*Sources: [Manage costs](https://code.claude.com/docs/en/costs), [Context window](https://code.claude.com/docs/en/context-window), [Prompt caching](https://code.claude.com/docs/en/prompt-caching), [Model configuration](https://code.claude.com/docs/en/model-config).*

## Let code do the repeat work

**If a step follows fixed rules, spend tokens once to build a script, then run the script.** It gives the same answer every time, and costs only the call and the output Claude reads. Run outside a session, it costs no tokens at all. Save the agent for judgment.

| The work | Use |
|---|---|
| Must happen every time (format, lint, block an edit) | A hook |
| Same steps on demand (build, report, convert, release) | A script |
| Same steps plus some judgment | A skill that runs a script |
| Fixed rules on a schedule | Cron, Task Scheduler or CI, with no agent |
| Waiting for something to change | A script that watches, and calls Claude only when there's something to decide |

- **The second time Claude does the same steps, have it write the script:** "Turn what you just did into a script with arguments and a PASS/FAIL line, save it in `scripts/`, and add it to the commands in `CLAUDE.md`."
- **Make scripts easy to find.** An agent rewrites what it doesn't know exists. List them in `CLAUDE.md` or bundle them in a skill, and tell Claude to fix a broken script instead of writing another.
- **Filter before Claude reads.** A script or hook that returns only the failing lines beats sending it a 10,000-line log.
- **Record how the app runs.** `/run-skill-generator` saves the build and launch steps as a skill, so later sessions don't work them out again.
- **Look for agents doing a script's job.** Check your loops, scheduled tasks and subagents: if every run takes the same steps, replace it with code.

*Sources: [How Anthropic's engineers turn ideas into AI agents](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents), [Manage costs](https://code.claude.com/docs/en/costs), [Hooks guide](https://code.claude.com/docs/en/hooks-guide), [Skills](https://code.claude.com/docs/en/skills), [Skill authoring](https://platform.claude.com/docs/en/agents-and-tools/agent-skills/best-practices), [Scheduled tasks](https://code.claude.com/docs/en/scheduled-tasks).*

## Run it like a project

With an agent doing the typing, most of your job is project management: set scope, break down the work, decide, manage risk, accept results.

| Practice | In an agentic project | Where |
|---|---|---|
| Scope | What's in, what's out, what done means | `SPEC.md`, top of `CLAUDE.md` |
| Work breakdown | Milestones small enough to finish and verify in one session, each with a verdict | `ROADMAP.md` |
| Acceptance | A check that prints PASS/FAIL; you accept on evidence | Verdict tools, PR template |
| Roles | You decide scope, priority and anything irreversible; the agent does and proposes | `CLAUDE.md`, `LOOP.md` |
| Change control | Settled decisions stay settled; changes to checks get their own commit | Decision log, `CODEOWNERS` |
| Risks | Known risks with a response; questions the agent must not decide | `ROADMAP.md`, `CLAUDE.md` |
| Status | Verdicts, changes, blockers, next step | `STATE.md` |
| Escalation | Blocked work goes to you with options and a recommendation | "Waits on you" in `STATE.md` |
| Budget | Token and turn limits per task or run | Round limit in `LOOP.md`; `--max-budget-usd` and `--max-turns` with `claude -p`; `/usage` |
| Lessons learned | A mistake seen twice becomes a rule or a check | `CLAUDE.md`, hooks |

**Let the agent draft; you decide.** Claude can draft the work breakdown, a risk register ("what here is most likely to break, and how would we know?"), estimates, status from `git log`, and retrospectives. You set priorities, decide scope, and accept the work.

**Work in small batches:** one milestone at a time, each verified and merged before the next.

## You own what you ship

Agents write the code. The person who approves a push owns it, as if they had typed it.

- **You don't have to read every line.** You do have to own the checks the code must pass, and answer for what they let through.
- **Your part:** approve the spec and the definition of done, own every change to the checks, read the code where a passing check proves little ([Quality gates](#quality-gates-you-own)), and sign off on anything irreversible.
- **Write it into the repo:** one line in `CLAUDE.md` ("the owner approves every push; show evidence, not claims") and a pull request template where Claude lists its assumptions, above your sign-off.
- **If you can't explain a change, don't merge it.**

## Quality gates you own

**A score is a picture of the job, not the job.** Passing tests show only what the tests check. To keep agent-written code sound over many changes, make quality and architecture checkable.

- **Mutation testing:** a tool deliberately breaks the code and expects a test to fail; changes that survive reveal weak tests. High coverage with weak assertions is easy to produce. Tools: mutmut, Stryker, PIT, cargo-mutants.
- **Every miss becomes a test.** A bug that a person or a review finds gets a test that fails without the fix. What you catch that review missed is usually an unwritten rule: make it a test or a `REVIEW.md` rule.
- **Keep a held-out set when you tune against a benchmark** (prompts, skills, balance numbers, a model): cases you never tune on, checked before each release. A score that rises only on the tuned cases is fitting the benchmark, not the job.
- **Acceptance tests** you write or approve, readable by a non-programmer.
- **Architecture rules in CI,** such as "core never imports ui". Tools: import-linter, dependency-cruiser, ArchUnit, or a short grep script.
- **Limits that only tighten:** complexity, function and file length, duplication.
- **Read by risk.** Always read:
  - public interfaces and data models;
  - auth and secrets;
  - migrations and deletions;
  - concurrency;
  - money and personal data;
  - any change to tests, thresholds or CI.
- **Protect the gates:** `CODEOWNERS` on tests and CI, branch protection, a hook that blocks edits to the limits file.
- **Every path to `main` goes through the gates:** bots, hotfixes, direct pushes, unattended runs. List the paths that skip them and decide each one on purpose.
- **Record significant decisions:** context, decision, consequences.

*Sources: [How Anthropic's engineers turn ideas into AI agents](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents), [mabl on agents across 75+ repos](https://www.mabl.com/blog/how-we-built-a-system-for-ai-agents-to-ship-real-code-across-75-repos).*

## Subagents

A subagent starts with only its brief and returns only a summary. It isn't smarter than the main session. It gives you parallel work, isolation, or an unbiased review, and it spends its own tokens.

**Use one for:** independent work in parallel; searches or test runs where you only need the conclusion; review by something that didn't write the code; jobs that should have fewer tools.

**Skip it for:** quick lookups, work you'll redo yourself, and tightly coupled changes.

**To spend less:**
- Set `model: haiku` for mechanical work.
- Ask for short summaries.
- Brief it fully: goal, what's ruled out, files, scope.
- Give it the question, not your conclusion; it tends to agree.
- Coordinate with your everyday model. The most capable model costs twice as much per token as the next tier; save it for planning and one-off reviews.
- Agent teams use about 7x the tokens of a single session when teammates run in plan mode. Use them only for large, separable work.
- In Projects (beta), each thread is a full session. Use a cheaper model for workers than for the coordinator.

**Parallel sessions:** one git worktree and one status file per lane. Lanes coordinate through files, and heavy jobs take a lock. Merge one lane at a time: after each merge, bring `main` into the next lane and rerun the full check. Two branches that each pass can still break together.

*Sources: [Subagents](https://code.claude.com/docs/en/sub-agents), [Best practices](https://code.claude.com/docs/en/best-practices), [Projects](https://claude.com/resources/articles/projects-redesigned), [Models and pricing](https://platform.claude.com/docs/en/about-claude/models/overview), [Microsoft on source control and review](https://learn.microsoft.com/en-us/training/modules/manage-source-control-code-review-github-copilot/).*

## Working unattended

`/loop` repeats a prompt in a session, `/schedule` runs in the cloud, and `claude -p` runs from a script. Before leaving any of them alone, answer:

1. What does done look like?
2. How does it check its work?
3. What may it touch?
4. What stops it? (a round limit in `LOOP.md`; for `claude -p`, also `--max-turns` and `--max-budget-usd`, which work only there)
5. Where do results go, and who approves them?

`LOOP.md` records the answers, so the prompt is just `/loop do one round per LOOP.md`. Each round picks one item, does it, verifies it, commits, and updates `STATE.md`. Blocked items go to "Waits on you". Start loops in a fresh session.

**Script the steps that never vary,** and leave the loop only the judgment calls ([Let code do the repeat work](#let-code-do-the-repeat-work)). If no judgment is left, you need a scheduled script, not an agent.

**Have a script check data an agent handles:** row counts and required records, before and after. At Anthropic, agents removed 91 training examples they had been told to keep. The dataset was approved anyway, and people found out weeks later.

**A model upgrade is a change.** Prompts, skills and loops were tuned on the old model. Before trusting them on the new one:

- Run `/doctor prompt-audit`, which finds instructions written for older models.
- Check the effort setting. Levels are saved per model, so the new one starts at its default.
- Rerun the full check.

If a loop must not change, pin the full model ID. Aliases such as `opus` move to new versions.

**Cloud runs can't see your machine.** Skills that exist only in `~/.claude/skills` don't load there. Commit them to the repo's `.claude/skills/`, or enable them on your claude.ai account.

**Automated review doesn't replace your approval.** Claude Ship's agents don't merge, but Claude Approvals (beta) can approve where your policy lets it, and auto-merge or a merge queue then merges. Require a person's approval on `main` in branch rules, and start Approvals in observe mode (`mode: observe`).

*Sources: [Best practices](https://code.claude.com/docs/en/best-practices), [Headless](https://code.claude.com/docs/en/headless), [CLI reference](https://code.claude.com/docs/en/cli-reference), [Memory](https://code.claude.com/docs/en/memory), [Model configuration](https://code.claude.com/docs/en/model-config), [Skills](https://code.claude.com/docs/en/skills), [Claude Ship](https://code.claude.com/docs/en/claude-ship), [Claude Approvals](https://code.claude.com/docs/en/approvals), [How Anthropic's engineers turn ideas into AI agents](https://claude.com/resources/articles/how-anthropics-engineers-turn-ideas-into-ai-agents), [METR's assessment of Anthropic](https://metr.org/blog/2026-12-22-anthropic-control-assessment/).*

## Rules vs guarantees

**Telling an agent not to do something doesn't stop it.** Prompts, `CLAUDE.md` and skills are advice Claude usually follows. Hooks, deny rules, the sandbox and CI are enforced by software, whatever Claude decides, though each has limits.

- **If something must always or never happen,** make it a hook or a deny rule. An instruction in the conversation can be lost when it compacts; deny rules hold in every permission mode.
- **Bash deny rules match the command's text, not its effect.** Denying `curl` doesn't stop `sh -c 'curl ...'`. When a run must be contained, use a container or virtual machine; the sandbox helps, but the docs say it isn't a security boundary.
- **If it's a preference,** write it down and let Claude judge.
- **Skills with side effects** (release, deploy) get `disable-model-invocation: true` so only you can start them.
- **"Don't ask again" can save the approved command, including any secret in it,** to `.claude/settings.local.json`. Keep that file gitignored and pass secrets through environment variables.
- **Connect MCP servers only from providers you trust,** or write your own. Anthropic doesn't security-audit them, and a server that fetches outside content can carry prompt injection into the session.

*Sources: [Best practices](https://code.claude.com/docs/en/best-practices), [Skills](https://code.claude.com/docs/en/skills), [Hooks](https://code.claude.com/docs/en/hooks), [Settings](https://code.claude.com/docs/en/settings), [Permissions](https://code.claude.com/docs/en/permissions), [Sandboxing](https://code.claude.com/docs/en/sandboxing), [Security](https://code.claude.com/docs/en/security), [Apiiro on leaked secrets](https://apiiro.com/blog/coding-agents-leaking-secrets-github-dont-ask-again).*

## For games

These come from individual developers' posts, not measurements.

- **Prove it's fun before adding art.** Build the smallest playable version and play it.
- **Use bots for balance and people for fun.** Bots can play the economy and levels many times over, but they can't tell you when a player gets bored.
- **Make some bots play badly:** one that wanders, or sometimes stands still. A bot that plays too well hides what a new player will struggle with.
- **Write a one-page style sheet before making more assets,** and have Claude follow it.
- **Record your voice and screenshots while you playtest,** then have Claude turn them into a report with timestamps.

*Sources: [Fun first](https://www.reddit.com/r/aigamedev/comments/1yrg3mf/for_those_using_ai_to_develop_games_whats/), [Bots and boredom](https://www.reddit.com/r/ClaudeGameDev/comments/1yvi5kl/claudes_playtest_bots_balanced_my_game_perfectly/), [A "kid" bot](https://www.reddit.com/r/aigamedev/comments/1yrnris/im_not_a_programmer_but_i_made_a_full_browser/), [A worse playtest bot](https://www.reddit.com/r/aigamedev/comments/1ywfuxc/my_first_game_with_opus_56_needed_a_worse/), [Style sheet](https://www.reddit.com/r/aigamedev/comments/1yx3lm1/how_do_you_establish_a_consistent_art_direction/), [Voice and screenshots](https://www.reddit.com/r/aigamedev/comments/1ytv3sq/describe_your_ai_game_dev_workflow_heres_mine/).*

## Handoffs

When work moves to another session, machine or person, write a self-contained handoff: goal, decisions, rules, open questions, first steps, and a copyable first prompt. Name the living plan and which document wins if they disagree.

## How this stays current

This page is reviewed against the [feed](../feed.html). A review round reads what arrived since the last review, changes the playbook only when practice changes, cites the source, and cuts advice that no longer holds.
