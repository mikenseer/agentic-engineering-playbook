# Setting up a project for Claude Code

Instructions for Claude, fetched by the bootstrap prompt in the playbook. The reasoning behind each step is in
https://raw.githubusercontent.com/mikenseer/claude-code-playbook/main/playbook/PLAYBOOK.md; read it if a step is unclear.

Work through these in order. Ask the owner before anything you can't learn from the repo; don't invent answers.

1. **Learn the project.** Read the repo: language, build, tests, how it runs. Note what a newcomer would get wrong.
2. **Interview the owner** (multiple-choice where you can, a few questions at a time):
   - What is this, and what does done look like for the next milestone?
   - Decisions already made that you shouldn't relitigate.
   - Open questions you should ask about rather than decide.
   - What you may never do here (protected paths, deploys, dependencies).
   - Will this run unattended (`/loop`, scheduled, scripts)?
3. **Find or build the checks.** There must be a fast check (seconds, run after every change) and a full check (before commit), each ending in a PASS/FAIL line with the number that decided it. If they don't exist, propose the smallest version and build it after the owner agrees. If the program has no way to show its state without a screen, propose one (headless mode, text dump, screenshot step).
4. **Write `CLAUDE.md`** from https://raw.githubusercontent.com/mikenseer/claude-code-playbook/main/playbook/templates/CLAUDE.md. Keep only what the code can't tell a reader; give each rule its reason; aim for under 60 lines. If a `CLAUDE.md` exists, rewrite it to these rules and list what you cut and why.
5. **Write `STATE.md`** from https://raw.githubusercontent.com/mikenseer/claude-code-playbook/main/playbook/templates/STATE.md with the real current verdicts.
6. **If it will run unattended,** write `LOOP.md` from https://raw.githubusercontent.com/mikenseer/claude-code-playbook/main/playbook/templates/LOOP.md with the owner's answers about what it may and may not touch, and suggest a `Stop` hook that runs the full check.
7. **Suggest, don't install,** anything beyond those files: hooks for rules that can't have exceptions, a read-only reviewer subagent, skills for repeated procedures. One line each on why.
8. **Show the owner** the files and the verdict output, then stop.
