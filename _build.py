"""Build Ecology Balance guide pages: wraps each _src/**/*.html fragment in the shared header and footer.
Fragment format: first line '<!-- title: ... | description: ... -->', rest is the <main> body.
Run: python3 -I _build.py  (from any directory)"""
import pathlib, re
root = pathlib.Path(__file__).resolve().parent
HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="claude:search" content="{desc} An Ecology Balance guide page with a green and white brand look.">
<meta name="description" content="{desc}">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap">
<link rel="stylesheet" href="/style.css">
<link rel="icon" href="/img/eb-mark-two-tone.png">
</head>
<body>
<div class="announce">Buy less. Buy secondhand. Make it last.</div>
<header class="nav"><div class="in">
  <a class="brand" href="/" aria-label="Ecology Balance home"><img class="mark2" src="/img/eb-mark-two-tone.png" alt=""><span class="word"></span></a>
  <nav><ul>
    <li><a href="/#secondhand">Secondhand</a></li>
    <li><a href="/#care">Clothing care</a></li>
    <li><a href="/#home">Low-waste home</a></li>
    <li><a href="/about.html">About</a></li>
    <li><a href="https://www.ebay.com/usr/eoth_sda" rel="noopener">Shop the closet</a></li>
  </ul></nav>
</div></header>
<main>
"""
FOOT = """</main>
<section class="join"><div class="in">
  <p class="label" style="color:var(--leaf)">The Ecology Balance letter</p>
  <h2>One useful email a week. No fluff.</h2>
  <p>Thrift finds, care tricks that save clothes, and the few products we think are worth buying.</p>
  <!-- MailerLite embed goes here once the account is connected -->
  <form onsubmit="return false"><input type="email" placeholder="Your email" aria-label="Your email"><button class="btn">Join</button></form>
</div></section>
<footer><div class="in">
  <span>&copy; 2026 Ecology Balance LLC, Atlanta, GA. Balancing the planet, one choice at a time.</span>
  <span><a href="/disclosure.html">Affiliate disclosure</a> &middot; <a href="/privacy.html">Privacy</a> &middot; <a href="/about.html">About</a></span>
</div></footer>
</body>
</html>
"""
for src in (root / "_src").rglob("*.html"):
    text = src.read_text()
    first, body = text.split("\n", 1)
    m = re.match(r"<!-- title: (.*?) \| description: (.*?) -->", first)
    out = root / src.relative_to(root / "_src")
    out.parent.mkdir(parents=True, exist_ok=True)
    depth = len(src.relative_to(root / "_src").parts) - 1
    pre = "../" * depth
    html = HEAD.format(title=m[1], desc=m[2]) + body + FOOT
    # make site-root links relative so pages work on any host or preview
    html = re.sub(r'(href|src)="/(?!/)', lambda g: g[1] + '="' + pre, html)
    html = html.replace('href="' + pre + '"', 'href="' + pre + 'index.html"').replace('href="' + pre + '#', 'href="' + pre + 'index.html#')
    if depth == 0: html = html.replace('href=""', 'href="index.html"').replace('href="#', 'href="index.html#')
    out.write_text(html)
    print("built", out.relative_to(root))
