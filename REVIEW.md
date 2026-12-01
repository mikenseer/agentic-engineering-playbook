# Review instructions

Rules for `/code-review` and Code Review on this repo. Project context is in `CLAUDE.md`.

## What Important means here

Important:

- **An unsourced tip in `playbook/`.** Each section's Sources line must cover any claim about Claude Code behavior, cost or defaults.
- **A claim that contradicts its cited source,** or advice the playbook already says is wrong elsewhere.
- **Framing that treats shipped code as unowned or unreviewed,** or slang for it. The person who approves a push owns it.
- **Pages that break on old e-reader browsers:** CSS custom properties, grid- or flex-only layout, ES2015+ JavaScript, or a page that needs JavaScript to read.
- **Non-deterministic output in `docs/`:** relative times, "today" labels, build timestamps, unstable ordering.
- **A dependency outside the Python standard library, or `build.py` split into several files.**
- **A feed in `feeds.txt` that needs a login or bot check** (Reddit, for one), or a general feed without a filter regex.

Wording, style and structure suggestions are Nit at most.

## Cap the nits

Report at most five Nits per review. For prose, only flag wording that is wrong, unclear or padded; this playbook prefers short and plain.

## Evidence

Every finding names a `file:line` and says concretely what goes wrong: the claim the source doesn't support, the browser feature used, the output that changes between runs.

## Do not report

- `docs/` and `data/`. The Action generates them; review `build.py` and `playbook/` instead.
- The Markdown renderer's limits, unless the change uses something it doesn't support. Check `docs/index.html` after `--offline`.

## Always check

- Relative links in `playbook/PLAYBOOK.md` resolve (to `templates/`, `../feed.html`, or a heading anchor).
- A new template is listed in `README.md` and, if setup should use it, in `playbook/SETUP.md`.
- A new rule in `PLAYBOOK.md` doesn't repeat one already there. Prefer one line in an existing section.
