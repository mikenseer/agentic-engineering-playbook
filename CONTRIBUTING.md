# Contributing

## The playbook

`playbook/PLAYBOOK.md` is meant to stay short and correct, so it changes in a few ways:

- **Cite a source.** Docs, a release note, a post from someone who measured it, or a result you reproduced (say how). No hearsay.
- **Replace, don't append.** If a practice changed, rewrite the line. Wrong advice gets cut, not kept with caveats.
- **Earn the space.** A new section needs to cover something many projects hit. Prefer one line in an existing section.
- **Rule, reason, source.** Write the practice, why it works, and where it came from.

Templates in `playbook/templates/` follow the same rules. Run `python build.py --offline` to see the rendered page in `docs/playbook.html`.

## Sources

A good feed:

- **Has a working RSS or Atom feed.** If a site has no feed, a generated one (like [Olshansk/rss-feeds](https://github.com/Olshansk/rss-feeds)) is fine.
- **Is mostly signal.** A general AI or dev feed needs a filter regex (the fourth field) that keeps only its Claude items.
- **Adds something.** New information or first-hand workflows, not a rewrite of the changelog.
- **Allows automated fetching.** No login, paywall, or anti-bot wall.

Add one line to `feeds.txt` (`tag | name | url | optional filter`) and run `python build.py --check`. CI runs it too.

## Code

`build.py` is the whole program: standard library only, deterministic output, pages that work with JavaScript off on old browsers. See `CLAUDE.md` for details.
