# Contributing

## Sources

A good source:

- **Has a working RSS or Atom feed.** We don't scrape pages; if a site has no feed, a generated one (like [Olshansk/rss-feeds](https://github.com/Olshansk/rss-feeds)) is fine.
- **Is mostly signal.** Expect people to read every item. A general AI or dev feed belongs here only with a filter (the fourth field) that keeps just its Claude items.
- **Adds something.** New information or a first-hand workflow, not a rewrite of the changelog.
- **Allows automated fetching.** No login, no paywall, no anti-bot wall.

One line per source in `feeds.txt`: `tag | name | url | optional filter`. Use an existing tag unless none fits; a new tag gets its own page automatically.

Run `python build.py --check` before you open the PR. CI runs it too.

## Code

`build.py` is the whole program. Keep it that way:

- **Standard library only.** No `requirements.txt`.
- **The page has to work with JavaScript off and on old browsers** (e-readers, old phones). No CSS variables, flexbox-only layouts, or modern JS. The theme toggle is ES5 and optional.
- **Output must not change unless the content did.** No "3h ago" or "Today" labels, no build timestamps. The Action commits whenever `docs/` changes.

For design changes, `python build.py --offline` rebuilds the page from `data/` without fetching anything.
