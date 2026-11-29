# Claude Code Feed

A static aggregator of Claude Code news. `build.py` (stdlib Python, one file) reads `feeds.txt`, fetches every feed, merges items into `data/items.json` (keyed by normalised URL, so one story from two sources becomes one item), and writes `docs/` (index, one page per tag, `feed.xml`). A GitHub Action runs it every 2 hours and commits what changed; Pages serves `docs/`.

## Commands

```bash
python build.py --check    # fetch all sources; exit 1 if any fails or has no items. Run before any PR.
python build.py --offline  # rebuild docs/ from data/ (no network). Use for design changes.
python build.py            # full run (the Action does this; you rarely need to)
```

## Rules

- **Standard library only**, one file. Don't add dependencies or split the script without a strong reason.
- **The page works with JavaScript off and on old e-reader browsers.** No CSS custom properties, grid/flex-only layouts, or ES2015+ JS. The one script (theme toggle) is ES5 and optional.
- **Deterministic output.** No relative times ("3h ago"), "Today" labels, or build timestamps in `docs/`; output may change only when items or source health change, otherwise every scheduled run commits.
- **Don't commit `data/` or `docs/` by hand in a PR**; the Action regenerates them. A PR touches `feeds.txt` and/or `build.py` (and docs).

## Adding a source

1. Find the feed URL (RSS or Atom). It must fetch without login or anti-bot walls. Reddit is excluded for that reason.
2. Fetch it once and read a few items. Is it mostly signal about Claude Code? A general feed needs a filter regex (4th field). Does it add something the current sources don't?
3. Add one line in the right section of `feeds.txt`, run `python build.py --check`, and open a PR saying what the source covers and why.

Don't add feeds that duplicate an existing one (e.g. a mirror of the changelog), aggregators of aggregators, or SEO content farms.
