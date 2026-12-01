# Agentic Engineering Playbook

A playbook for Claude Code workflows (`playbook/`) kept current by a feed. `build.py` (stdlib Python, one file) reads `feeds.txt`, fetches every feed, merges items into `data/items.json` (keyed by normalised URL, so one story from two sources is one item), and writes `docs/`: `index.html` (the playbook, rendered from `playbook/PLAYBOOK.md`), `feed.html` plus one filtered page per tag, and `feed.xml`. A GitHub Action runs it every 2 hours and commits what changed; Pages serves `docs/`.

This repo should follow its own playbook. If a rule here contradicts `PLAYBOOK.md`, fix one of them.

## Commands

```bash
python build.py --check         # fetch all sources; exit 1 if any fails or has no items. Run before a feeds PR.
python build.py --offline       # rebuild docs/ from data/, no network. Run after editing the playbook or the design.
python build.py --review-queue  # feed items that arrived since playbook/REVIEWED
```

## Rules

- **Standard library only, one file.** Don't add dependencies or split `build.py` without a strong reason (anyone should be able to fork and run it).
- **Pages work with JavaScript off on old e-reader browsers.** No CSS custom properties, grid- or flex-only layouts, or ES2015+ JS. The theme toggle is ES5 and optional.
- **Deterministic output.** No relative times, "Today" labels, or build timestamps in `docs/`; otherwise every scheduled run commits.
- **Don't hand-edit `data/` or `docs/` in a PR.** The Action regenerates them.
- **The Action commits to `main` every 2 hours, so pull before pushing.** If a rebase conflicts in `docs/`, keep the remote `data/`, run `--offline`, and add the regenerated `docs/`.
- **The feed Action pushes to `main` without CI or review.** That's deliberate: it only writes `data/` and `docs/`, which are generated. Other changes come from the owner or a reviewed pull request; run `--offline` and check the page before pushing.
- **The Markdown renderer supports only what the playbook uses:** headings, paragraphs, lists (one nesting level), tables, code blocks, inline code, bold, italic, links. Check `docs/index.html` after `--offline` when you use anything new.

## Playbook review round

1. `python build.py --review-queue`. Skim titles; open only items that might change practice (new features, changed defaults, cost changes, deprecations, well-argued workflow posts with evidence).
2. For each one that matters, edit the relevant section of `playbook/PLAYBOOK.md` (and `templates/` or `SETUP.md` if affected). Add the link to that section's sources. Cut advice that's now wrong instead of adding caveats.
3. Keep the playbook short. A new section has to earn its place; prefer one line in an existing section.
4. Write today's date (`YYYY-MM-DD`) to `playbook/REVIEWED`, run `--offline`, and open a PR listing each change with its source and, for items you skipped, one line on why as a group ("12 release notes with bug fixes only").

Don't add hearsay. A tip needs a source: docs, a release note, a post from someone who measured it, or a result you reproduced.

## Adding a source

The feed must fetch without login or anti-bot walls (so no Reddit), be mostly signal about Claude Code (a general feed needs a filter regex), and add something the current sources don't. One line in `feeds.txt`, run `--check`, open a PR saying what it covers.
