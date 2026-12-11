"""Build the Ecology Balance site.

Source lives in _src/. Each fragment starts with a front-matter comment:

    <!--
    title: Page title
    description: Meta description
    layout: page | guide
    topic: secondhand | care | home | atlanta      (guides)
    dek: One-line summary shown under the title    (guides)
    art: img/art/name.svg                          (guides, optional)
    updated: 2026-12-11                            (guides)
    keywords: extra, search, words                 (guides, optional)
    -->

The rest of the file is the page body. The home page, guide library, topic hubs,
sitemap and search index are generated from the guide list.

Run: python3 -I _build.py   (from any directory)
"""
import datetime, html, json, pathlib, re

root = pathlib.Path(__file__).resolve().parent
SRC = root / "_src"
DOMAIN = "https://ecologybalance.com"
EBAY = "https://www.ebay.com/usr/eoth_sda"
TRACKING = '<script src="https://link.turinpro.com/js/external-tracking.js" data-tracking-id="tk_0e6a15473bba4191812924ead92b2eb5"></script>'

TOPICS = {
    "secondhand": dict(name="Secondhand fashion", short="Secondhand",
        blurb="Where to shop used, online and in person, and how to spot quality before you buy.",
        icon='<path d="M12 3a2 2 0 0 0-2 2h1.5a.5.5 0 1 1 .9.3L12 6v2M12 8 3 13h18z"/><path d="M5 13v7h14v-7"/>'),
    "care": dict(name="Clothing care", short="Care",
        blurb="Stains, smells, pilling and storage, from people who clean secondhand clothes every week.",
        icon='<path d="M4 4h16v16H4z"/><circle cx="12" cy="13" r="4.5"/><path d="M7 7h1M10 7h1"/>'),
    "home": dict(name="Low-waste home", short="Low-waste home",
        blurb="Plastic-light laundry and cleaning swaps, compared honestly. Use what you have first.",
        icon='<path d="M4 20c0-9 6-15 16-16-1 10-7 16-16 16z"/><path d="M4 20 14 10"/>'),
    "atlanta": dict(name="Atlanta", short="Atlanta",
        blurb="Thrift stores, vendor markets, swaps and textile recycling around the city.",
        icon='<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>'),
}

def esc(s): return html.escape(s, quote=True)

def icon(paths, cls="ico"):
    return f'<svg class="{cls}" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="square">{paths}</svg>'

ICONS = dict(
    search='<circle cx="11" cy="11" r="6.5"/><path d="m16 16 4.5 4.5"/>',
    menu='<path d="M4 7h16M4 12h16M4 17h16"/>',
    close='<path d="m6 6 12 12M18 6 6 18"/>',
    arrow='<path d="M5 12h14M13 6l6 6-6 6"/>',
    link='<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
    mail='<path d="M3 5h18v14H3z"/><path d="m3 5 9 8 9-8"/>',
    pin='<circle cx="12" cy="12" r="9"/><path d="M11 8c2-1 5 0 5 3s-2 4-4 4l-2 5M11 13l1-5"/>',
    check='<path d="m5 12 5 5 9-10"/>',
    clock='<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3 2"/>',
    bag='<path d="M5 8h14l-1 12H6z"/><path d="M9 8a3 3 0 0 1 6 0"/>',
    spark='<path d="M12 3v4M12 17v4M3 12h4M17 12h4M6 6l2.5 2.5M15.5 15.5 18 18M6 18l2.5-2.5M15.5 8.5 18 6"/>',
)

# ---------------------------------------------------------------- parsing

def parse(path):
    text = path.read_text()
    m = re.match(r"<!--\n(.*?)\n-->\n", text, re.S)
    meta = {}
    for line in m[1].splitlines():
        k, _, v = line.partition(":")
        meta[k.strip()] = v.strip()
    meta["body"] = text[m.end():]
    rel = path.relative_to(SRC)
    meta["path"] = str(rel).replace("\\", "/")
    meta.setdefault("layout", "page")
    return meta

def slugify(s):
    s = re.sub(r"<.*?>", "", s).lower()
    return re.sub(r"[^a-z0-9]+", "-", s).strip("-")

def add_heading_ids(body):
    toc = []
    def rep(m):
        txt = re.sub(r"<.*?>", "", m[2])
        sid = slugify(txt)
        toc.append((sid, txt))
        return f'<h2{m[1]} id="{sid}">{m[2]}</h2>'
    body = re.sub(r"<h2([^>]*)>(.*?)</h2>", rep, body)
    return body, toc

def label_table(m):
    """Wrap a table for scrolling and label each cell so phones can show rows as cards."""
    t = m[0]
    heads = [re.sub(r"<.*?>", "", h) for h in re.findall(r"<th[^>]*>(.*?)</th>", t, re.S)]
    def row(r):
        i = [0]
        def cell(c):
            lab = heads[i[0]] if i[0] < len(heads) else ""
            i[0] += 1
            return f'<td data-l="{esc(lab)}">'
        return re.sub(r"<td>", cell, r[0])
    t = re.sub(r"<tr>.*?</tr>", row, t, flags=re.S)
    return '<div class="table-wrap">' + t.replace("<table>", '<table class="stack">') + "</div>"

def read_minutes(body):
    words = len(re.sub(r"<.*?>", " ", body).split())
    return max(2, round(words / 220))

def nice_date(iso):
    d = datetime.date.fromisoformat(iso)
    return d.strftime("%B %-d, %Y")

# ---------------------------------------------------------------- shared chrome

def letter_form(where, dark=False, compact=False):
    """Custom newsletter form. GHL External Tracking captures any <form name="eb-letter">
    submission, creates the contact and fires the 'Newsletter welcome' workflow."""
    cls = "letter" + (" letter--dark" if dark else "") + (" letter--compact" if compact else "")
    return f'''<form class="{cls}" name="eb-letter" data-eb-form="letter" data-where="{where}" autocomplete="on">
  <div class="field"><label for="fn-{where}">First name</label><input id="fn-{where}" name="first_name" type="text" autocomplete="given-name" required maxlength="60" placeholder="Your first name"></div>
  <div class="field"><label for="em-{where}">Email</label><input id="em-{where}" name="email" type="email" autocomplete="email" required maxlength="120" placeholder="you@example.com"></div>
  <input type="hidden" name="signup_location" value="{where}">
  <button class="btn" type="submit"><span class="btn-label">Join the letter</span><span class="btn-busy" aria-hidden="true"></span></button>
  <p class="fine">One email a week. Unsubscribe anytime. <a href="/privacy.html">Privacy</a></p>
  <div class="done" role="status" aria-live="polite" hidden>{icon(ICONS["check"], "ico done-ico")}<div><strong>You are on the list<span data-name></span>.</strong><span>Your welcome email is on its way. Check your promotions tab if you do not see it in a few minutes.</span></div></div>
</form>'''

def head(title, desc, canonical, og_image="img/og-default.png", extra=""):
    return f'''<!DOCTYPE html>
<html lang="en" data-root="/">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{DOMAIN}/{canonical}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ecology Balance">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{DOMAIN}/{canonical}">
<meta property="og:image" content="{DOMAIN}/{og_image}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#102A17">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700;800&display=swap">
<link rel="stylesheet" href="/style.css">
<link rel="icon" href="/img/eb-mark-two-tone.png">
{extra}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<div class="announce">Buy less. Buy secondhand. Make it last.</div>
<header class="nav" id="top">
  <div class="in nav-in">
    <a class="brand" href="/" aria-label="Ecology Balance home"><img class="brand-mark" src="/img/eb-mark-two-tone.png" alt="" width="44" height="39"><span class="word" aria-hidden="true"></span></a>
    <nav class="menu" id="menu" aria-label="Main">
      <a href="/guides/">Guides</a>
      <a href="/topics/secondhand.html">Secondhand</a>
      <a href="/topics/care.html">Care</a>
      <a href="/topics/home.html">Low-waste home</a>
      <a href="/tools/">Tools</a>
      <a href="/about.html">About</a>
      <a class="menu-shop" href="{EBAY}" rel="noopener" target="_blank">Shop the closet</a>
    </nav>
    <div class="nav-actions">
      <button class="icon-btn" type="button" data-search-open aria-label="Search guides">{icon(ICONS["search"])}<kbd>/</kbd></button>
      <a class="btn btn-sm nav-shop" href="{EBAY}" rel="noopener" target="_blank">Shop the closet</a>
      <button class="icon-btn menu-toggle" type="button" aria-controls="menu" aria-expanded="false" aria-label="Open menu">{icon(ICONS["menu"])}</button>
    </div>
  </div>
</header>
<main id="main">
'''

def foot():
    topics = "".join(f'<li><a href="/topics/{k}.html">{t["name"]}</a></li>' for k, t in TOPICS.items())
    return f'''</main>
<section class="join" id="letter">
  <div class="in join-in">
    <div>
      <p class="label label--light">The Ecology Balance letter</p>
      <h2>One useful email a week. No fluff.</h2>
      <p>Thrift finds, care tricks that save clothes, and the few products we think are worth buying. Written by people who clean and resell secondhand clothing in Atlanta.</p>
    </div>
    {letter_form("footer", dark=True)}
  </div>
</section>
<footer class="foot">
  <div class="in foot-grid">
    <div class="foot-brand">
      <img src="/img/eb-mark-two-tone.png" alt="" width="52" height="46">
      <p>Honest guides to secondhand fashion, clothing care and low-waste living, from an Atlanta clothing reseller.</p>
      <a class="btn btn-line btn-sm" href="{EBAY}" rel="noopener" target="_blank">Shop the closet on eBay</a>
    </div>
    <div><p class="label">Topics</p><ul>{topics}</ul></div>
    <div><p class="label">Tools</p><ul><li><a href="/tools/care-fixer.html">Care fixer</a></li><li><a href="/tools/buy-check.html">Before you buy check</a></li><li><a href="/guides/">Guide library</a></li></ul></div>
    <div><p class="label">Ecology Balance</p><ul><li><a href="/about.html">About</a></li><li><a href="/ask.html">Ask a question</a></li><li><a href="/disclosure.html">Affiliate disclosure</a></li><li><a href="/privacy.html">Privacy</a></li></ul></div>
  </div>
  <div class="in foot-base"><span>&copy; {datetime.date.today().year} Ecology Balance LLC, Atlanta, Georgia.</span><span>Buy less. Buy secondhand. Make it last.</span></div>
</footer>
<div class="search" id="search" role="dialog" aria-modal="true" aria-label="Search guides" hidden>
  <div class="search-box">
    <div class="search-row">{icon(ICONS["search"])}<input id="search-input" type="search" placeholder="Search guides: smell, wool, detergent..." autocomplete="off" aria-controls="search-results"><button class="icon-btn" type="button" data-search-close aria-label="Close search">{icon(ICONS["close"])}</button></div>
    <ul class="search-results" id="search-results" role="listbox"></ul>
    <p class="search-hint"><kbd>&uarr;</kbd><kbd>&darr;</kbd> to move, <kbd>Enter</kbd> to open, <kbd>Esc</kbd> to close</p>
  </div>
</div>
<script src="/js/search-index.js" defer></script>
<script src="/js/main.js" defer></script>
{TRACKING}
</body>
</html>
'''

def guide_card(g, size=""):
    t = TOPICS[g["topic"]]
    art = f'<div class="card-art"><img src="/{g["art"]}" alt="" loading="lazy"></div>' if g.get("art") else ""
    return f'''<a class="card {size}" href="/{g["path"]}" data-topic="{g["topic"]}" data-search="{esc((g["title"] + " " + g["dek"] + " " + g.get("keywords", "") + " " + t["name"]).lower())}">
  {art}<div class="card-body"><span class="tag tag--{g["topic"]}">{t["short"]}</span><h3>{esc(g["short_title"])}</h3><p>{esc(g["dek"])}</p><span class="card-meta">{icon(ICONS["clock"])}{g["minutes"]} min read</span></div>
</a>'''

def guide_page(g, guides):
    t = TOPICS[g["topic"]]
    body, toc = add_heading_ids(g["body"])
    body = re.sub(r"<table>.*?</table>", label_table, body, flags=re.S)
    toc_html = "".join(f'<li><a href="#{sid}">{esc(txt)}</a></li>' for sid, txt in toc)
    related = [x for x in guides if x is not g]
    related.sort(key=lambda x: (x["topic"] != g["topic"], x["title"]))
    rel_html = "".join(guide_card(x) for x in related[:3])
    url = f'{DOMAIN}/{g["path"]}'
    art = f'<figure class="guide-art"><img src="/{g["art"]}" alt="{esc(g.get("art_alt", ""))}"></figure>' if g.get("art") else ""
    ld = json.dumps({"@context": "https://schema.org", "@type": "Article", "headline": g["short_title"],
                     "description": g["description"], "dateModified": g["updated"], "datePublished": g.get("published", g["updated"]),
                     "author": {"@type": "Organization", "name": "Ecology Balance"},
                     "publisher": {"@type": "Organization", "name": "Ecology Balance LLC"}, "mainEntityOfPage": url})
    pin = f'https://www.pinterest.com/pin/create/button/?url={url}&media={DOMAIN}/{g.get("og", "img/og-default.png")}&description={html.escape(g["short_title"])}'
    return f'''<div class="progress" aria-hidden="true"><span></span></div>
<header class="guide-head">
  <div class="in">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/guides/">Guides</a><span>/</span><a href="/topics/{g["topic"]}.html">{t["name"]}</a></nav>
    <span class="tag tag--{g["topic"]}">{t["short"]}</span>
    <h1>{esc(g["short_title"])}</h1>
    <p class="dek">{esc(g["dek"])}</p>
    <div class="meta"><span>By Ecology Balance</span><span>Updated {nice_date(g["updated"])}</span><span>{icon(ICONS["clock"])}{g["minutes"]} min read</span></div>
  </div>
</header>
<div class="in">{art}</div>
<div class="in guide-grid">
  <aside class="toc" aria-label="On this page">
    <p class="label">On this page</p>
    <ol>{toc_html}</ol>
    <div class="share">
      <p class="label">Share</p>
      <button class="icon-btn" type="button" data-copy="{url}" aria-label="Copy link">{icon(ICONS["link"])}</button>
      <a class="icon-btn" href="{esc(pin)}" target="_blank" rel="noopener" aria-label="Save to Pinterest">{icon(ICONS["pin"])}</a>
      <a class="icon-btn" href="mailto:?subject={esc(g["short_title"])}&amp;body={url}" aria-label="Email this guide">{icon(ICONS["mail"])}</a>
    </div>
  </aside>
  <article class="prose">
    <p class="disclose">Some links below are affiliate links, so we may earn a commission at no cost to you. It never decides what we recommend. <a href="/disclosure.html">How we choose products</a></p>
{body}
    <div class="inline-letter">
      <div><p class="label">Liked this guide?</p><h2>Get one like it every week.</h2><p>Short, practical and free. No spam, ever.</p></div>
      {letter_form("guide-" + slugify(g["short_title"])[:30], compact=True)}
    </div>
  </article>
</div>
<section class="related"><div class="in"><div class="section-head"><h2>Keep reading</h2><a class="more" href="/guides/">All guides {icon(ICONS["arrow"])}</a></div><div class="cards">{rel_html}</div></div></section>
<script type="application/ld+json">{ld}</script>
'''

# ---------------------------------------------------------------- generated pages

def home(guides):
    latest = sorted(guides, key=lambda g: g["updated"], reverse=True)
    feature, rest = latest[0], latest[1:4]
    def count_label(k):
        n = sum(1 for g in guides if g["topic"] == k)
        return "Coming soon" if n == 0 else f"{n} guide" + ("s" if n != 1 else "")
    topic_tiles = "".join(f'''<a class="topic" href="/topics/{k}.html">{icon(t["icon"], "ico topic-ico")}<h3>{t["name"]}</h3><p>{t["blurb"]}</p><span class="count">{count_label(k)}</span></a>''' for k, t in TOPICS.items())
    chips = "".join(f'<button type="button" class="chip" data-search-query="{q}">{q}</button>' for q in ["musty smell", "detergent", "quality fabric", "wool", "pilling"])
    return f'''<section class="hero">
  <div class="in hero-in">
    <div class="hero-copy">
      <p class="label">Guides from an Atlanta clothing reseller</p>
      <h1>Buy less. Buy secondhand. <em>Make it last.</em></h1>
      <p class="lede">We clean, grade and resell used clothing every week. Here is everything that work has taught us about finding good secondhand pieces, keeping clothes wearable for years, and cutting waste at home.</p>
      <form class="hero-search" role="search" data-hero-search>
        <label class="sr" for="hero-q">Search the guides</label>
        {icon(ICONS["search"])}<input id="hero-q" type="search" placeholder="Search the guides" autocomplete="off">
        <button class="btn" type="submit">Search</button>
      </form>
      <div class="chips"><span>Popular:</span>{chips}</div>
    </div>
    <div class="hero-art"><img src="/img/art/hero.svg" alt="Folded secondhand clothes under a hanger, with a leaf" width="560" height="520"></div>
  </div>
</section>
<section class="pillars-strip"><div class="in strip">
  <div>{icon(ICONS["check"])}<span><strong>Hands-on.</strong> Written from real cleaning and resale work.</span></div>
  <div>{icon(ICONS["spark"])}<span><strong>Secondhand first.</strong> If used works, we say so.</span></div>
  <div>{icon(ICONS["bag"])}<span><strong>Honest links.</strong> We say what we used and what we researched.</span></div>
</div></section>
<section class="block"><div class="in">
  <div class="section-head"><div><p class="label">Start here</p><h2>Pick a topic</h2></div></div>
  <div class="topics">{topic_tiles}</div>
</div></section>
<section class="block block--soft"><div class="in">
  <div class="section-head"><div><p class="label">Newest guides</p><h2>Fresh from the workroom</h2></div><a class="more" href="/guides/">Browse all {icon(ICONS["arrow"])}</a></div>
  <div class="feature-grid">{guide_card(feature, "card--feature")}<div class="stack">{"".join(guide_card(g, "card--row") for g in rest)}</div></div>
</div></section>
<section class="block"><div class="in tools-teaser">
  <div class="tool-card tool-card--green">
    <p class="label label--light">Free tool</p>
    <h2>Care fixer</h2>
    <p>Pick the problem: a smell, a stain, pilling or shrinking. Get the exact steps we use on secondhand pieces.</p>
    <div class="fixer-mini">{"".join(f'<a class="chip chip--light" href="/tools/care-fixer.html#{k}">{v}</a>' for k, v in [("smell", "Musty smell"), ("oil", "Oil stain"), ("pilling", "Pilling"), ("shrunk", "Shrunk sweater"), ("yellow", "Yellow underarms")])}</div>
    <a class="btn btn-light" href="/tools/care-fixer.html">Open the care fixer {icon(ICONS["arrow"])}</a>
  </div>
  <div class="tool-card">
    <p class="label">Free tool</p>
    <h2>The 30-second before you buy check</h2>
    <p>Five honest questions to ask before anything new comes home. Most people save money on the first try.</p>
    <a class="btn" href="/tools/buy-check.html">Take the check {icon(ICONS["arrow"])}</a>
  </div>
</div></section>
<section class="closet"><div class="in closet-in">
  <div class="closet-art"><img src="/img/art/rack.svg" alt="A clothing rack of cleaned and graded secondhand pieces" loading="lazy"></div>
  <div>
    <p class="label">Shop our secondhand finds</p>
    <h2>Cleaned, checked and graded in Atlanta.</h2>
    <p>Every piece in our closet is washed, inspected and given an honest condition grade before it is listed. When something is too worn to sell, it goes to upcycling, not the landfill.</p>
    <a class="btn" href="{EBAY}" rel="noopener" target="_blank">Browse the closet on eBay {icon(ICONS["arrow"])}</a>
  </div>
</div></section>
'''

def library(guides):
    chips = '<button type="button" class="chip is-on" data-filter="all">All</button>' + "".join(
        f'<button type="button" class="chip" data-filter="{k}">{t["short"]}</button>' for k, t in TOPICS.items())
    cards = "".join(guide_card(g) for g in sorted(guides, key=lambda g: g["updated"], reverse=True))
    return f'''<header class="page-head"><div class="in">
  <p class="label">The library</p><h1>Every guide, in one place</h1>
  <p class="dek">Practical answers on secondhand shopping, clothing care and low-waste living. New guides every week.</p>
  <div class="lib-tools">
    <div class="lib-search">{icon(ICONS["search"])}<label class="sr" for="lib-q">Filter guides</label><input id="lib-q" type="search" placeholder="Filter by keyword" autocomplete="off"></div>
    <div class="chips" role="group" aria-label="Filter by topic">{chips}</div>
  </div>
</div></header>
<section class="block"><div class="in">
  <div class="cards" id="lib-cards">{cards}</div>
  <p class="empty" id="lib-empty" hidden>No guides match that yet. <a href="/ask.html">Ask us and we may write it.</a></p>
</div></section>
'''

def topic_page(key, guides):
    t = TOPICS[key]
    mine = [g for g in guides if g["topic"] == key]
    cards = "".join(guide_card(g) for g in mine)
    if not cards:
        cards = ""
    empty = "" if mine else f'''<div class="soon"><h2>Guides for this topic are being written now.</h2><p>Join the letter and we will send them the week they go up. Have a question you want answered? <a href="/ask.html">Ask us.</a></p></div>'''
    others = "".join(f'<a class="chip" href="/topics/{k}.html">{o["name"]}</a>' for k, o in TOPICS.items() if k != key)
    return f'''<header class="page-head page-head--topic"><div class="in">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="/">Home</a><span>/</span><a href="/guides/">Guides</a><span>/</span><span>{t["name"]}</span></nav>
  {icon(t["icon"], "ico topic-ico topic-ico--lg")}
  <h1>{t["name"]}</h1><p class="dek">{t["blurb"]}</p>
</div></header>
<section class="block"><div class="in">
  {"<div class='cards'>" + cards + "</div>" if mine else empty}
  <div class="other-topics"><p class="label">Other topics</p><div class="chips">{others}</div></div>
</div></section>
'''

# ---------------------------------------------------------------- build

def relativize(html_text, depth):
    pre = "../" * depth
    def rep(m):
        attr, path = m[1], m[2]
        if path == "":
            path = "index.html"
        elif path.startswith("#"):
            path = "index.html" + path
        elif path.endswith("/"):
            path += "index.html"
        elif "/#" in path:
            path = path.replace("/#", "/index.html#")
        return f'{attr}="{pre}{path}"'
    html_text = re.sub(r'(href|src)="/(?!/)([^"]*)"', rep, html_text)
    return html_text.replace('data-root="/"', f'data-root="{pre or "./"}"')

def write(rel, content):
    out = root / rel
    out.parent.mkdir(parents=True, exist_ok=True)
    depth = rel.count("/")
    # 404.html is served for any missing path, so it keeps root-absolute links
    out.write_text(content if rel == "404.html" else relativize(content, depth))
    print("built", rel)

pages = [parse(p) for p in sorted(SRC.rglob("*.html"))]
guides = [p for p in pages if p["layout"] == "guide"]
for g in guides:
    g["short_title"] = g["title"].split(" | ")[0]
    g["minutes"] = read_minutes(g["body"])
    og = f'img/og/{pathlib.Path(g["path"]).stem}.png'
    if (root / og).exists():
        g["og"] = og

for p in pages:
    canonical = p["path"].replace("index.html", "")
    if p["layout"] == "guide":
        content = head(p["title"], p["description"], canonical, p.get("og", "img/og-default.png")) + guide_page(p, guides) + foot()
    else:
        content = head(p["title"], p["description"], canonical) + p["body"] + foot()
    write(p["path"], content)

write("index.html", head("Ecology Balance: buy less, buy secondhand, make it last",
      "Honest guides to secondhand fashion, clothing care and low-waste living from an Atlanta clothing reseller.", "") + home(guides) + foot())
write("guides/index.html", head("All guides | Ecology Balance", "Every Ecology Balance guide on secondhand fashion, clothing care and low-waste home, searchable by topic.", "guides/") + library(guides) + foot())
for k, t in TOPICS.items():
    write(f"topics/{k}.html", head(f'{t["name"]} guides | Ecology Balance', t["blurb"], f"topics/{k}.html") + topic_page(k, guides) + foot())

# search index (relative paths resolved in JS with data-root)
index = [dict(t=g["short_title"], d=g["dek"], k=g.get("keywords", ""), topic=TOPICS[g["topic"]]["short"], u=g["path"]) for g in guides]
index += [dict(t=t["name"], d=t["blurb"], k="topic", topic="Topic", u=f"topics/{k}.html") for k, t in TOPICS.items()]
index += [dict(t="Care fixer", d="Step-by-step fixes for smells, stains, pilling and shrinking.", k="tool stain smell pilling shrink yellow", topic="Tool", u="tools/care-fixer.html"),
          dict(t="Before you buy check", d="Five questions to ask before buying anything new.", k="tool shopping buy", topic="Tool", u="tools/buy-check.html"),
          dict(t="Ask a question", d="Send us a clothing care or secondhand question.", k="contact ask help", topic="Page", u="ask.html")]
(root / "js").mkdir(exist_ok=True)
(root / "js/search-index.js").write_text("window.EB_INDEX=" + json.dumps(index) + ";\n")
print("built js/search-index.js")

urls = [""] + [p["path"].replace("index.html", "") for p in pages] + ["guides/"] + [f"topics/{k}.html" for k in TOPICS]
today = datetime.date.today().isoformat()
(root / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
    "".join(f"  <url><loc>{DOMAIN}/{u}</loc><lastmod>{today}</lastmod></url>\n" for u in sorted(set(urls)) if u != "404.html") + "</urlset>\n")
(root / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {DOMAIN}/sitemap.xml\n")
print("built sitemap.xml, robots.txt")
