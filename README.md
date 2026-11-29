# Agentic Engineering Playbook

How to build software with Claude Code like an engineer: fast, verified, and owned by a person.

**This isn't vibe coding.** Agents write the code, but whoever approves a push owns it. This repo gathers the practices and tools that make that ownership real: specs and plans before code, checks that print a verdict, quality gates for architecture and test strength, lean project instructions, and token-aware use of agents. A feed of Claude Code news, releases and tips keeps it current, and that feed is published here too.

**Read it:** [the playbook](https://mikenseer.github.io/agentic-engineering-playbook/playbook.html) · [the feed](https://mikenseer.github.io/agentic-engineering-playbook/) · [RSS](https://mikenseer.github.io/agentic-engineering-playbook/feed.xml)

## Use it in a new project

Paste this into Claude Code from the project folder:

```text
Read https://raw.githubusercontent.com/mikenseer/agentic-engineering-playbook/main/playbook/SETUP.md
and set this project up the way it describes. Interview me first about anything you can't
learn from the repo.
```

Claude reads the repo, asks you what it can't learn from the code, finds or builds a pass/fail check, and writes a lean `CLAUDE.md`, a `STATE.md`, and (if the project will run unattended) a `LOOP.md`. It then suggests hooks, a reviewer subagent, or skills where they'd help.

You can also copy the starter files directly from [`playbook/templates/`](playbook/templates/).

## What's in it

- **[PLAYBOOK.md](playbook/PLAYBOOK.md)** covers:
  - owning what you ship;
  - the three files (CLAUDE.md, STATE.md, LOOP.md) and keeping CLAUDE.md lean;
  - running it like a project (scope, milestones, risks, change control, status; the agent drafts, you decide);
  - planning before code;
  - verdict-printing checks and iteration speed;
  - quality gates you own (mutation testing, architecture checks, ratcheting limits, reading by risk);
  - prompts: Claude rewriting them, anti-prompts;
  - tokens and context, and subagents without the burn;
  - working unattended, rules vs hooks, and handoffs.

  Every section cites its sources.
- **[SETUP.md](playbook/SETUP.md):** step-by-step instructions written for Claude to follow.
- **[templates/](playbook/templates/):** starter `CLAUDE.md`, `STATE.md`, `LOOP.md`, `ROADMAP.md`.
- **The feed:** official news, release notes, blogs and Hacker News, fetched every 2 hours by a GitHub Action into one plain page that works on a phone or an e-reader with JavaScript off. Stories found in more than one source are merged and marked.

## How it stays current

1. The feed collects new releases, posts and threads every two hours.
2. A **review round** reads everything that arrived since the last review (`python build.py --review-queue`). It changes the playbook only where something changes practice, then bumps `playbook/REVIEWED`. Anyone can run one with Claude Code; the procedure is in [`CLAUDE.md`](CLAUDE.md).
3. Sources are one line each in [`feeds.txt`](feeds.txt). A pull request that adds one is checked automatically. A source that breaks for a day opens an issue, and the issue closes itself when the source recovers.

## Contribute

- **A better practice, or a fix:** edit `playbook/PLAYBOOK.md` and open a pull request. Say what changes and cite a source (docs, a release note, a post, or your own measured result).
- **A source:** add a line to `feeds.txt` (`tag | name | url | optional filter regex`), or [suggest one](../../issues/new?template=suggest-source.yml).
- **With Claude Code:** open the repo and say `do a playbook review round`, or `find one high-signal source that isn't in feeds.txt, check it, and open a PR`.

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
