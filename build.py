#!/usr/bin/env python3
"""Fetch every source in feeds.txt, merge them into data/, and write the static site in docs/.

Standard library only. Runs in GitHub Actions every two hours; also runs locally.

  python build.py            fetch, merge, write data/ and docs/
  python build.py --offline  rebuild docs/ from data/ without fetching (for design work)
  python build.py --check    fetch every source and fail if any is unusable (CI for PRs)
"""

import concurrent.futures
import datetime as dt
import email.utils
import html
import html.parser
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.abspath(__file__))
FEEDS_FILE = os.path.join(ROOT, "feeds.txt")
DATA_DIR = os.path.join(ROOT, "data")
SITE_DIR = os.path.join(ROOT, "docs")
ITEMS_FILE = os.path.join(DATA_DIR, "items.json")
HEALTH_FILE = os.path.join(DATA_DIR, "health.json")
BROKEN_FILE = os.path.join(DATA_DIR, "broken.md")  # read by the workflow to open an issue

SITE_TITLE = "Claude Code Feed"
REPO_URL = os.environ.get("REPO_URL", "https://github.com/OWNER/claude-code-feed")
SITE_URL = os.environ.get("SITE_URL", "https://OWNER.github.io/claude-code-feed/")
USER_AGENT = "claude-code-feed/1.0 (+%s)" % REPO_URL

SHOW_DAYS = 30        # items on the page
KEEP_DAYS = 45        # items kept in data/items.json
BROKEN_AFTER_H = 24   # a source failing this long gets reported in an issue
SUMMARY_CHARS = 280
RSS_ITEMS = 100
MAX_BYTES = 5 * 1024 * 1024
TIMEOUT_S = 25

NOW = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)


# ---------------------------------------------------------------- sources

def read_sources():
    sources, errors = [], []
    with open(FEEDS_FILE, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            # Fields are split on " | " (spaces required), so a filter regex may use a bare "|".
            parts = [p.strip() for p in re.split(r"\s+\|\s+", line, maxsplit=3)]
            if len(parts) not in (3, 4) or not all(parts[:3]):
                errors.append("feeds.txt:%d: expected 'tag | name | url | optional filter'" % n)
                continue
            tag, name, url = parts[:3]
            flt = parts[3] if len(parts) == 4 and parts[3] else None
            if not re.fullmatch(r"[a-z0-9-]+", tag):
                errors.append("feeds.txt:%d: tag %r must be lowercase letters, digits or '-'" % (n, tag))
            if not url.startswith("https://"):
                errors.append("feeds.txt:%d: url must start with https://" % n)
            if flt:
                try:
                    re.compile(flt)
                except re.error as e:
                    errors.append("feeds.txt:%d: bad filter regex: %s" % (n, e))
            sources.append({"tag": tag, "name": name, "url": url, "filter": flt})
    urls = [s["url"] for s in sources]
    for u in set(urls):
        if urls.count(u) > 1:
            errors.append("feeds.txt: %s is listed more than once" % u)
    return sources, errors


# ---------------------------------------------------------------- fetch + parse

def fetch(url):
    req = urllib.request.Request(url, headers={
        "User-Agent": USER_AGENT,
        "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml, */*",
    })
    last = None
    for _ in range(2):
        try:
            with urllib.request.urlopen(req, timeout=TIMEOUT_S) as r:
                body = r.read(MAX_BYTES + 1)
                if len(body) > MAX_BYTES:
                    raise ValueError("feed larger than %d bytes" % MAX_BYTES)
                return body
        except Exception as e:  # noqa: BLE001 - every failure is reported per source
            last = e
    raise last


class _Text(html.parser.HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out = []

    def handle_data(self, d):
        self.out.append(d)

    def handle_starttag(self, tag, attrs):
        if tag in ("p", "br", "li", "div", "h1", "h2", "h3", "h4", "tr"):
            self.out.append(" ")


def plain(s, limit=None):
    if not s:
        return ""
    p = _Text()
    try:
        p.feed(s)
        p.close()
        s = "".join(p.out)
    except Exception:  # noqa: BLE001
        s = re.sub(r"<[^>]+>", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    if limit and len(s) > limit:
        s = s[:limit].rsplit(" ", 1)[0].rstrip(".,;:") + "…"
    return s


def local(tag):
    return tag.rsplit("}", 1)[-1]


def child(el, *names):
    for c in el:
        if local(c.tag) in names:
            return c
    return None


def text_of(el, *names):
    c = child(el, *names)
    return (c.text or "").strip() if c is not None and c.text else ""


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = email.utils.parsedate_to_datetime(s)
    except (TypeError, ValueError):
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except ValueError:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc).replace(microsecond=0)


def parse_feed(body):
    """Return a list of {title, url, summary, published, comments} from RSS 2.0, RSS 1.0 or Atom."""
    root = ET.fromstring(body)
    items = []
    for el in root.iter():
        kind = local(el.tag)
        if kind == "item":  # RSS 2.0 and RSS 1.0
            link = text_of(el, "link") or (el.get("{http://www.w3.org/1999/02/22-rdf-syntax-ns#}about") or "")
            summary = text_of(el, "description") or text_of(el, "encoded")
            date = text_of(el, "pubDate") or text_of(el, "date") or text_of(el, "published")
            comments = text_of(el, "comments")
        elif kind == "entry":  # Atom
            link = ""
            for c in el:
                if local(c.tag) == "link" and c.get("rel", "alternate") == "alternate":
                    link = c.get("href", "")
                    break
            summary = text_of(el, "summary") or text_of(el, "content")
            date = text_of(el, "published") or text_of(el, "updated")
            comments = ""
        else:
            continue
        title = plain(text_of(el, "title"))
        if not title or not link.startswith(("http://", "https://")):
            continue
        items.append({
            "title": title,
            "url": link.strip(),
            "summary": plain(summary, SUMMARY_CHARS),
            "published": parse_date(date),
            "comments": comments if comments.startswith("https://") and comments != link else "",
        })
    return items


TRACKING = re.compile(r"^(utm_|ref$|ref_src$|source$|fbclid$|gclid$)")


def item_key(url):
    """Normalise a link so the same story from two sources merges into one item."""
    u = urllib.parse.urlsplit(url.strip())
    host = u.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    query = urllib.parse.urlencode(
        [(k, v) for k, v in urllib.parse.parse_qsl(u.query) if not TRACKING.match(k)])
    path = u.path.rstrip("/") or "/"
    return urllib.parse.urlunsplit(("https", host, path, query, ""))


def fetch_source(src):
    try:
        items = parse_feed(fetch(src["url"]))
    except Exception as e:  # noqa: BLE001
        return src, None, "%s: %s" % (type(e).__name__, e)
    if src["filter"]:
        rx = re.compile(src["filter"], re.I)
        items = [i for i in items if rx.search(i["title"]) or rx.search(i["summary"])]
    for i in items:
        if i["summary"].startswith("Article URL:"):  # hnrss boilerplate; the discussion link covers it
            i["summary"] = ""
        # "v2.1.3" alone says nothing on a mixed page
        if re.match(r"v?\d+(\.\d+)+\b", i["title"]):
            i["title"] = "%s %s" % (src["name"], i["title"])
    return src, items, None


def fetch_all(sources):
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as pool:
        return list(pool.map(fetch_source, sources))


# ---------------------------------------------------------------- data

def load_json(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except FileNotFoundError:
        return default


def save_json(path, obj):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8", newline="\n") as f:
        json.dump(obj, f, indent=1, sort_keys=True, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def iso(d):
    return d.strftime("%Y-%m-%dT%H:%M:%SZ")


def from_iso(s):
    return dt.datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=dt.timezone.utc)


def merge(store, results):
    """Fold fresh feed items into the archive. Returns the number of new items."""
    added = 0
    oldest = NOW - dt.timedelta(days=KEEP_DAYS)
    for src, items, err in results:
        if err:
            continue
        for it in items:
            when = it["published"] or NOW
            if when < oldest:
                continue
            key = item_key(it["url"])
            entry = store.get(key)
            if entry is None:
                entry = store[key] = {
                    "title": it["title"],
                    "url": it["url"],
                    "summary": it["summary"],
                    "published": iso(min(when, NOW)),
                    "first_seen": iso(NOW),
                    "tag": src["tag"],
                    "sources": [],
                }
                added += 1
            if not any(s["name"] == src["name"] for s in entry["sources"]):
                entry["sources"].append({"name": src["name"], "comments": it["comments"]})
            if not entry["summary"] and it["summary"]:
                entry["summary"] = it["summary"]
    for key in [k for k, v in store.items() if from_iso(v["published"]) < oldest]:
        del store[key]
    return added


def update_health(health, sources, results):
    """Track when each source started failing. Stable while nothing changes, so it rarely commits."""
    live = {s["url"] for s in sources}
    for url in [u for u in health if u not in live]:
        del health[url]
    for src, items, err in results:
        h = health.setdefault(src["url"], {})
        h["name"] = src["name"]
        if err:
            h.setdefault("failing_since", iso(NOW))
            h["error"] = err[:300]
        else:
            h.pop("failing_since", None)
            h.pop("error", None)
            h["last_ok_day"] = NOW.strftime("%Y-%m-%d")
    broken = []
    for url, h in sorted(health.items()):
        since = h.get("failing_since")
        if since and NOW - from_iso(since) >= dt.timedelta(hours=BROKEN_AFTER_H):
            broken.append("- **%s** (%s): failing since %s. `%s`" % (h["name"], url, since, h["error"]))
    return broken


# ---------------------------------------------------------------- site

CSS = """
* { margin: 0; padding: 0; }
body { font-family: Georgia, 'Times New Roman', serif; max-width: 900px; margin: 0 auto;
  padding: 1rem; line-height: 1.6; background: #1a1a1a; color: #d4d4d4; }
a { color: #7db8e8; }
header { border-bottom: 3px solid #d4d4d4; padding-bottom: 0.5rem; margin-bottom: 0.5rem; }
h1 { font-size: 1.8rem; font-weight: 600; }
h1 a { color: inherit; text-decoration: none; }
.meta, .src, .note { font-size: 0.8rem; color: #888; }
nav { font-family: Verdana, Arial, sans-serif; font-size: 0.8rem; padding: 0.4rem 0; }
nav a, nav b { margin-right: 0.9rem; white-space: nowrap; }
nav b { color: #d4d4d4; }
h2 { font-size: 0.85rem; font-family: Verdana, Arial, sans-serif; text-transform: uppercase;
  letter-spacing: 0.05em; color: #888; margin: 1.2rem 0 0.2rem; border-bottom: 1px solid #444; }
.item { padding: 0.55rem 0; border-bottom: 1px solid #333; }
.title { font-weight: 600; text-decoration: none; }
.title:hover { text-decoration: underline; }
.tag { font-family: Verdana, Arial, sans-serif; font-size: 0.65rem; font-weight: bold;
  text-transform: uppercase; margin-right: 0.4rem; }
.t-official { color: #e0a060; } .t-releases { color: #6dbf6e; } .t-blogs { color: #c49be8; }
.t-community { color: #e87d7d; } .t-other { color: #7dc8c8; }
.sum { font-size: 0.9rem; color: #bbb; margin-top: 0.15rem; }
.hot { color: #e0a060; font-weight: bold; }
table { border-collapse: collapse; font-size: 0.8rem; width: 100%; margin-top: 0.4rem; }
td { border-bottom: 1px solid #333; padding: 0.25rem 0.4rem 0.25rem 0; vertical-align: top; }
.ok { color: #6dbf6e; } .bad { color: #c75d5d; }
footer { margin-top: 2rem; border-top: 3px solid #d4d4d4; padding-top: 0.5rem; }
footer p { margin-top: 0.5rem; }
#theme { font: inherit; font-size: 0.8rem; background: none; color: inherit; border: 1px solid #888;
  padding: 0 0.4rem; cursor: pointer; }
body.light { background: #f5f3f0; color: #2c2c2c; }
body.light a { color: #1a6fb5; }
body.light header, body.light footer { border-color: #2c2c2c; }
body.light nav b { color: #2c2c2c; }
body.light .meta, body.light .src, body.light .note, body.light h2 { color: #666; }
body.light h2 { border-color: #ccc; }
body.light .item, body.light td { border-color: #ddd; }
body.light .sum { color: #444; }
body.light .t-official, body.light .hot { color: #a65c00; } body.light .t-releases { color: #2e7d32; }
body.light .t-blogs { color: #7b3fb5; } body.light .t-community { color: #b71c1c; }
body.light .t-other { color: #00796b; }
@media (max-width: 600px) { body { padding: 0.6rem; } h1 { font-size: 1.4rem; } }
"""

# ES5 so it runs on old e-reader browsers. The page works fully without it.
THEME_JS = """
(function () {
  var b = document.body, k = 'ccfeed-theme', btn = document.getElementById('theme');
  function get() { try { return window.localStorage.getItem(k); } catch (e) { return null; } }
  function set(v) { try { window.localStorage.setItem(k, v); } catch (e) {} }
  function apply(v) { b.className = v === 'light' ? 'light' : ''; }
  apply(get());
  if (btn) {
    btn.style.display = 'inline';
    btn.onclick = function () { var v = b.className === 'light' ? 'dark' : 'light'; set(v); apply(v); };
  }
})();
"""

KNOWN_TAGS = ("official", "releases", "blogs", "community")


def e(s):
    return html.escape(s or "", quote=True)


# Absolute dates only: the page is static, so "3h ago" would go stale, and output that
# changes every run would commit every run.
def day_label(d):
    return d.strftime("%A, %B %d, %Y").replace(" 0", " ")


def clock(d):
    return d.strftime("%H:%M UTC")


def render_item(it):
    pub = from_iso(it["published"])
    tag = it["tag"]
    cls = "t-" + (tag if tag in KNOWN_TAGS else "other")
    srcs = []
    for s in it["sources"]:
        if s["comments"]:
            srcs.append('%s (<a href="%s">discussion</a>)' % (e(s["name"]), e(s["comments"])))
        else:
            srcs.append(e(s["name"]))
    hot = ' <span class="hot">&middot; in %d sources</span>' % len(srcs) if len(srcs) > 1 else ""
    out = ['<div class="item">',
           '<span class="tag %s">%s</span><a class="title" href="%s">%s</a>' % (cls, e(tag), e(it["url"]), e(it["title"])),
           '<div class="src">%s &middot; %s%s</div>' % (", ".join(srcs), clock(pub), hot)]
    if it["summary"]:
        out.append('<div class="sum">%s</div>' % e(it["summary"]))
    out.append("</div>")
    return "\n".join(out)


def page(title_suffix, current, tags, items, health, sources, updated):
    nav = ['<b>all</b>' if current is None else '<a href="index.html">all</a>']
    for t in tags:
        nav.append('<b>%s</b>' % e(t) if t == current else '<a href="%s.html">%s</a>' % (e(t), e(t)))
    nav.append('<a href="feed.xml">rss</a>')
    nav.append('<a href="%s">contribute</a>' % e(REPO_URL))

    body, last_day = [], None
    for it in items:
        label = day_label(from_iso(it["published"]))
        if label != last_day:
            body.append("<h2>%s</h2>" % e(label))
            last_day = label
        body.append(render_item(it))
    if not items:
        body.append('<p class="note">Nothing in the last %d days.</p>' % SHOW_DAYS)

    rows = []
    for s in sources:
        h = health.get(s["url"], {})
        if h.get("failing_since"):
            status = '<span class="bad">failing since %s</span>' % e(h["failing_since"][:10])
        elif h.get("last_ok_day"):
            status = '<span class="ok">ok</span>'
        else:
            status = "not fetched yet"
        flt = ' <span class="note">(filtered: %s)</span>' % e(s["filter"]) if s["filter"] else ""
        rows.append('<tr><td>%s</td><td><a href="%s">%s</a>%s</td><td>%s</td></tr>'
                    % (e(s["tag"]), e(s["url"]), e(s["name"]), flt, status))

    title = SITE_TITLE + (" — " + title_suffix if title_suffix else "")
    return """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>%(title)s</title>
<meta name="description" content="Claude Code news, release notes and workflow tips from several sources, on one plain page.">
<link rel="alternate" type="application/rss+xml" title="%(site)s" href="feed.xml">
<style>%(css)s</style>
</head>
<body>
<header>
<h1><a href="index.html">%(site)s</a></h1>
<div class="meta">Claude Code news, releases and tips from %(nsrc)d sources. Checked every 2 hours; last change %(updated)s UTC.
<button id="theme" style="display:none">light/dark</button></div>
<nav>%(nav)s</nav>
</header>
<main>
%(body)s
</main>
<footer>
<h2 id="sources">Sources</h2>
<table>%(rows)s</table>
<p class="note">Know a good source? Add one line to <a href="%(repo)s/blob/main/feeds.txt">feeds.txt</a> in a pull request;
CI checks that it works. Broken sources open an issue automatically.
An unofficial community project, not affiliated with Anthropic.</p>
</footer>
<script>%(js)s</script>
</body>
</html>
""" % {
        "title": e(title), "site": e(SITE_TITLE), "css": CSS, "nsrc": len(sources),
        "updated": e(updated), "nav": "\n".join(nav), "body": "\n".join(body),
        "rows": "\n".join(rows), "repo": e(REPO_URL), "js": THEME_JS,
    }


def rss(items, updated):
    out = ['<?xml version="1.0" encoding="utf-8"?>',
           '<rss version="2.0"><channel>',
           "<title>%s</title><link>%s</link>" % (e(SITE_TITLE), e(SITE_URL)),
           "<description>Claude Code news, releases and tips from several sources.</description>",
           "<lastBuildDate>%s</lastBuildDate>" % email.utils.format_datetime(updated)]
    for it in items[:RSS_ITEMS]:
        srcs = ", ".join(s["name"] for s in it["sources"])
        desc = "[%s] %s. %s" % (it["tag"], srcs, it["summary"])
        out.append("<item><title>%s</title><link>%s</link><guid isPermaLink=\"false\">%s</guid>"
                   "<pubDate>%s</pubDate><category>%s</category><description>%s</description></item>"
                   % (e(it["title"]), e(it["url"]), e(item_key(it["url"])),
                      email.utils.format_datetime(from_iso(it["published"])), e(it["tag"]), e(desc)))
    out.append("</channel></rss>\n")
    return "\n".join(out)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def render_site(store, health, sources, updated):
    cutoff = NOW - dt.timedelta(days=SHOW_DAYS)
    items = sorted((v for v in store.values() if from_iso(v["published"]) >= cutoff),
                   key=lambda v: (v["published"], v["title"]), reverse=True)
    tags = []
    for s in sources:
        if s["tag"] not in tags:
            tags.append(s["tag"])
    label = updated.strftime("%Y-%m-%d %H:%M")
    write(os.path.join(SITE_DIR, "index.html"), page("", None, tags, items, health, sources, label))
    for t in tags:
        write(os.path.join(SITE_DIR, t + ".html"),
              page(t, t, tags, [i for i in items if i["tag"] == t], health, sources, label))
    write(os.path.join(SITE_DIR, "feed.xml"), rss(items, updated))
    write(os.path.join(SITE_DIR, ".nojekyll"), "")
    for name in os.listdir(SITE_DIR):  # drop pages of tags that no longer exist
        if name.endswith(".html") and name != "index.html" and name[:-5] not in tags:
            os.remove(os.path.join(SITE_DIR, name))


# ---------------------------------------------------------------- main

def report(results):
    width = max(len(s["name"]) for s, _, _ in results)
    for src, items, err in results:
        status = "FAIL " + err if err else ("ok   %d items" % len(items))
        print("  %-*s  %s" % (width, src["name"], status))


def main(argv):
    sources, errors = read_sources()
    if errors:
        print("\n".join(errors))
        return 1
    if "--offline" in argv:
        store = load_json(ITEMS_FILE, {})
        meta = load_json(os.path.join(DATA_DIR, "meta.json"), {})
        updated = from_iso(meta["updated"]) if "updated" in meta else NOW
        render_site(store, load_json(HEALTH_FILE, {}), sources, updated)
        print("rebuilt docs/ from data/ (%d items)" % len(store))
        return 0

    results = fetch_all(sources)
    report(results)

    if "--check" in argv:
        bad = [s["name"] for s, items, err in results if err or not items]
        if bad:
            print("\nCHECK FAIL: no usable items from: %s" % ", ".join(bad))
            print("A source must parse as RSS or Atom and have at least one item (after its filter).")
            return 1
        print("\nCHECK PASS: %d sources" % len(results))
        return 0

    store = load_json(ITEMS_FILE, {})
    before = json.dumps(store, sort_keys=True)
    added = merge(store, results)
    changed = json.dumps(store, sort_keys=True) != before

    health = load_json(HEALTH_FILE, {})
    broken = update_health(health, sources, results)
    save_json(HEALTH_FILE, health)
    if broken:
        write(BROKEN_FILE, "These sources have failed for over %d hours:\n\n%s\n\n"
              "Fix the URL in feeds.txt or remove the line.\n" % (BROKEN_AFTER_H, "\n".join(broken)))
    elif os.path.exists(BROKEN_FILE):
        os.remove(BROKEN_FILE)

    meta_path = os.path.join(DATA_DIR, "meta.json")
    meta = load_json(meta_path, {})
    if changed or "updated" not in meta:
        meta["updated"] = iso(NOW)
        save_json(meta_path, meta)
        save_json(ITEMS_FILE, store)
    render_site(store, health, sources, from_iso(meta["updated"]))
    print("\n%d new items, %d in the archive, %d broken sources" % (added, len(store), len(broken)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
