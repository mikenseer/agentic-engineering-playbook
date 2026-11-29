# Agentic Engineering Playbook

One place to learn how to set up and run an agentic coding project properly with Claude Code: project files, planning, checks that print a verdict, quality gates for architecture and test strength, cost-aware use of agents, and templates to start from. A feed of Claude Code news and releases keeps it current.

The principle underneath: agents write the code, and whoever approves a push owns it. Everything here is meant to make that ownership practical.

**Read it:** [the playbook](https://mikenseer.github.io/agentic-engineering-playbook/) · [the feed](https://mikenseer.github.io/agentic-engineering-playbook/feed.html) · [RSS](https://mikenseer.github.io/agentic-engineering-playbook/feed.xml)

## Use it in a new project

Paste this into Claude Code from the project folder:

```text
Read https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/SETUP.md
and set this project up the way it describes. Interview me first about anything you can't
learn from the repo.
```

Claude reads the repo, interviews you about what the code can't tell it, finds or builds a pass/fail check, and writes `CLAUDE.md`, `STATE.md`, a draft `ROADMAP.md`, and a `LOOP.md` if the project will run unattended. Or copy the starter files from [`playbook/templates/`](playbook/templates/).

## What's in it

- **[PLAYBOOK.md](playbook/PLAYBOOK.md):** in the order a new project needs it: the project files, planning, verdicts, prompts (including making Claude argue against itself), tokens, running it like a project, owning what you ship, quality gates, subagents, unattended runs, hooks, and handoffs. Every section cites its sources.
- **[SETUP.md](playbook/SETUP.md):** setup steps written for Claude to follow.
- **[templates/](playbook/templates/):** `CLAUDE.md`, `STATE.md`, `ROADMAP.md`, `LOOP.md`.
- **The feed:** official news, release notes, blogs and Hacker News, rebuilt every two hours into a plain page that works on a phone or an e-reader. Stories found in several sources are merged.

## How it stays current

1. The feed collects new releases, posts and threads every two hours.
2. A **review round** reads everything that arrived since the last review (`python build.py --review-queue`). It changes the playbook only where something changes practice, then bumps `playbook/REVIEWED`. Anyone can run one with Claude Code; the procedure is in [`CLAUDE.md`](CLAUDE.md).
3. Sources are one line each in [`feeds.txt`](feeds.txt). A pull request that adds one is checked automatically. A source that breaks for a day opens an issue, and the issue closes itself when the source recovers.

## Contribute

Fork, change, open a pull request. CI checks that every source still fetches and the site still renders; the maintainer reviews and merges, and the site updates within minutes. Nothing reaches `main` without that review.

- **A better practice, or a fix:** edit `playbook/PLAYBOOK.md`. Cite a source: docs, a release note, a measured post, or a result you reproduced.
- **A source:** add a line to `feeds.txt` (`tag | name | url | optional filter regex`), or [suggest one](../../issues/new?template=suggest-source.yml).
- **With Claude Code:** open your fork and say `do a playbook review round`, or `find one high-signal source that isn't in feeds.txt, check it, and open a PR`.

See [CONTRIBUTING.md](CONTRIBUTING.md).

## Run it yourself

The script needs Python 3.9+ and nothing else.

```bash
python build.py                 # fetch, merge into data/, write docs/
python build.py --offline       # rebuild docs/ without fetching
python build.py --check         # fetch every source; fail if any is unusable
python build.py --review-queue  # feed items since the playbook's last review
```

To run your own copy, fork the repo and turn on Pages (Settings → Pages → `main` / `docs`) and Actions.

Reddit isn't a source because it blocks automated fetches from GitHub's servers. It works in a personal reader: `https://www.reddit.com/r/ClaudeAI/top/.rss?t=day`.

## Credits

Anthropic's news and engineering feeds come from [Olshansk/rss-feeds](https://github.com/Olshansk/rss-feeds), because anthropic.com has no RSS. The design comes from [readshit](https://github.com/mikenseer/readshit).

An unofficial community project, not affiliated with Anthropic. MIT licensed.
