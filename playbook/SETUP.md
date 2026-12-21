# Setting up a project for Claude Code

Instructions for Claude, fetched by the bootstrap prompt in the playbook. The reasoning behind each step is in
https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/PLAYBOOK.md; read it if a step is unclear.

The person you're working with approves every push and owns the result. Your job is to make that ownership easy to exercise: clear checks, visible evidence, and their sign-off on anything that matters.

Work through these in order. Ask the owner before anything you can't learn from the repo; don't invent answers.

1. **Learn the project.** Read the repo: language, build, tests, how it runs. Note what a newcomer would get wrong.
2. **Interview the owner** (multiple-choice where you can, a few questions at a time):
   - What is this, what's in and out of scope, and what does done look like for the next milestone?
   - What are the biggest risks (technical, schedule, cost)?
   - Decisions already made that you shouldn't relitigate.
   - Open questions you should ask about rather than decide.
   - What you may never do here (protected paths, deploys, dependencies).
   - Which code do they want to read in every change (interfaces, auth, migrations, money, data)?
   - Will this run unattended (`/loop`, scheduled, scripts)?
3. **Find or build the checks.** There must be a fast check (seconds, run after every change) and a full check (before commit), each ending in a PASS/FAIL line with the number that decided it. If they don't exist, propose the smallest version and build it after the owner agrees. List the repo's existing scripts in `CLAUDE.md` so later sessions use them instead of rewriting them. If the program has no way to show its state without a screen, propose one (headless mode, text dump, screenshot step).
4. **Write `CLAUDE.md`** from https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/templates/CLAUDE.md. Keep only what the code can't tell a reader; give each rule its reason; aim for under 60 lines. If a `CLAUDE.md` exists, rewrite it to these rules and list what you cut and why.
5. **Write `STATE.md`** from https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/templates/STATE.md with the real current verdicts.
6. **Draft `ROADMAP.md`** from https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/templates/ROADMAP.md: scope, milestones that each end in a verdict, a risk register from what you learned in steps 1 and 2. It's a draft; the owner sets the order and scope. Skip it if the project already tracks this somewhere (issues, a board), and point to that instead.
7. **If it will run unattended,** write `LOOP.md` from https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/templates/LOOP.md with the owner's answers about what it may and may not touch, and suggest a `Stop` hook that runs the full check.
8. **Suggest, don't install,** anything beyond those files, one line each on why:
   - quality gates the project lacks (mutation testing, an architecture/dependency check, complexity limits);
   - `CODEOWNERS` and branch protection on tests and CI;
   - a pull request template where Claude lists its assumptions, above the owner's sign-off;
   - hooks for rules that can't have exceptions;
   - a `REVIEW.md` from https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/templates/REVIEW.md, filled in with what this project must never ship;
   - a read-only reviewer subagent;
   - skills for repeated procedures.
9. **Show the owner** the files and the verdict output, then stop.
