#!/usr/bin/env python3
"""Nest & Paws guide builder.

Reads tools/guides/*.json and writes:
  guides/{slug}.html      one page per guide
  guides/index.html       guides listing
  images/guides/{id}.jpg  small copies of product images (original PNGs untouched)

Idempotent. Run from the repo root:  python3 tools/build_guides.py
Links on guides are plain Amazon /dp/ASIN links (no tag). When a program approves
the site, set AFFILIATE_QUERY below and add the disclosure line (DISCLOSURE).
"""
import html, json, os, glob

SITE = "https://nestandpaws.github.io"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
AFFILIATE_QUERY = ""      # e.g. "?tag=NEWTAG-20" once a program approves. Empty = plain links.
DISCLOSURE = ""           # e.g. "This page has affiliate links. I earn a commission if you buy through them."

FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com">\n'
         '  <link href="https://fonts.googleapis.com/css2?family=Playfair+Display:ital,wght@0,400;0,600;1,400&family=DM+Sans:wght@300;400;500&display=swap" rel="stylesheet">')


def esc(s):
    return html.escape(s, quote=True)


def nav():
    return ('<nav>\n  <a href="/" class="nav-brand">Nest &amp; Paws</a>\n'
            '  <span class="nav-links"><a href="/guides/">Guides</a><a href="/start-here.html">Start here</a>'
            '<a href="/renter.html">Renter finds</a></span>\n</nav>')


def footer():
    return ('<footer>\n  <p>Nest &amp; Paws · <a href="/start-here.html">Start here</a> · <a href="/about.html">About</a> · '
            '<a href="/privacy.html">Privacy</a> · <a href="https://pinterest.com/NestandPaws" target="_blank" rel="noopener">@NestandPaws on Pinterest</a></p>\n'
            '  <p class="foot-note">Independent. Prices change, so check the listing.</p>\n'
            '  <script data-goatcounter="https://nestandpaws.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>\n</footer>')


def thumb(img_id):
    """Guide pick image: the already-cropped web jpg, resized. Existing guide images are left alone."""
    from PIL import Image
    out = os.path.join(ROOT, "images", "guides", img_id + ".jpg")
    if not os.path.exists(out):
        im = Image.open(os.path.join(ROOT, "images", "web", img_id + ".jpg")).convert("RGB"); im.thumbnail((900, 900))
        os.makedirs(os.path.dirname(out), exist_ok=True)
        im.save(out, "JPEG", quality=82, optimize=True)
    return f"/images/guides/{img_id}.jpg"


def link(p):
    """Retailer link: where_to_buy[0].url when present (Target etc.), else a plain Amazon /dp/ link."""
    w = p.get("where_to_buy")
    if w:
        return w[0]["url"]
    return f"https://www.amazon.com/dp/{p['asin']}{AFFILIATE_QUERY}"


def buttons(p, g):
    """One button per retailer when where_to_buy has several entries, else the single CTA."""
    w = p.get("where_to_buy") or []
    if len(w) > 1 or (len(w) == 1 and (str(g.get("slug", "")).startswith("gift") or g.get("name_retailer"))):  # Nov 2: gift guides name a single retailer
        b = "".join(f'<a class="btn" href="{x["url"]}" target="_blank" rel="noopener noreferrer">Find it on {esc(x["retailer"])} →</a> ' for x in w)
        return f'<div class="btn-row" style="display:flex;flex-wrap:wrap;gap:8px">{b}</div>'
    return f'<a class="btn" href="{link(p)}" target="_blank" rel="noopener noreferrer">{esc(g.get("cta_text", "Find it on Amazon →"))}</a>'


def rating_chip(p):
    return f'<span class="chip">{p["stars"]} stars, {p["ratings"]} ratings</span>' if p.get("stars") else ""


def safe_line(p):
    if not p.get("safe"):
        return ""
    return (f'<p class="safe" title="Deposit-safe score, research-based"><span class="dots" aria-hidden="true">{stars_row(p["safe"])}</span> '
            f'Deposit-safe {p["safe"]} of 5. {esc(p["safe_note"])}</p>')


def check_line(p, g):
    if p.get("stars"):
        return f'Check the current price on the listing. Rating and count as of {esc(g["last_checked"])}.'
    return "Check the current price, size and details on the listing."


def stars_row(n):
    return "●" * n + "○" * (5 - n)


def render_gallery(g):
    """Look-book gallery (optional). g["gallery"] is a list of looks; images live in
    images/guides/looks/{slug}/{file}. Text-only fallback is never shown: a look without
    its image file is skipped so a half-built gallery cannot ship broken tiles."""
    looks = g.get("gallery") or []
    items, ld = [], []
    n = 0
    for lk in looks:
        f = os.path.join(ROOT, "images", "guides", "looks", g["slug"], lk["file"])
        if not os.path.exists(f):
            continue
        n += 1
        src = f"/images/guides/looks/{g['slug']}/{lk['file']}"
        chips = "".join(f'<span class="look-sw" style="background:{esc(c)}" aria-hidden="true"></span>' for c in lk.get("colors", []))
        pieces = ", ".join(esc(x) for x in lk.get("pieces", []))
        items.append(f'''    <figure class="look">
      <img src="{src}" alt="{esc(lk["alt"])}" width="800" height="1200" loading="{"eager" if n <= 2 else "lazy"}">
      <figcaption><span class="look-num">Look {n}</span><span class="look-name">{esc(lk["title"])}</span>
        <span class="look-sws">{chips}</span>
        <span class="look-pieces">{pieces}</span></figcaption>
    </figure>''')
        ld.append({"@type": "ImageObject", "contentUrl": SITE + src, "name": lk["title"], "description": lk["alt"]})
    if not items:
        return "", None
    intro = esc(g.get("gallery_intro", ""))
    note = esc(g.get("gallery_note", "AI-generated concept images. They show the idea of each look, not photos of real outfits or of the exact items in the picks below."))
    html_ = (f'''  <section class="g-section" id="looks">
    <h2>{esc(g.get("gallery_title", "The looks"))}</h2>
    {"<p>" + intro + "</p>" if intro else ""}
    <div class="look-grid">
{chr(10).join(items)}
    </div>
    <p class="g-note">{note}</p>
  </section>''')
    schema = {"@context": "https://schema.org", "@type": "ImageGallery", "name": g["title"] + ": the looks",
              "url": f"{SITE}/guides/{g['slug']}.html", "image": ld}
    return html_, schema


def render_guide(g, all_guides):
    safe_note_html = ("<p class=\"g-note\">Deposit-safe score: how likely the item is to leave no mark if installed and removed the way the maker says (1 to 5). It comes from the mounting method and the maker's removal guidance. Research-based, not tested by us.</p>" if any(p.get("safe") for p in g["picks"]) else "")
    url = f"{SITE}/guides/{g['slug']}.html"
    picks = g["picks"]
    rows = "\n".join(
        f'      <tr><td data-label="Pick"><a href="#pick-{i+1}">{esc(p["name"].split(" (")[0].split(",")[0])}</a></td>'
        f'<td data-label="Best for">{esc(p["best_for"])}</td><td data-label="Watch out">{esc(p["limit"])}</td>'
        f'<td data-label="Price">{esc(p["price_bracket"])}</td></tr>'
        for i, p in enumerate(picks))
    cards = []
    for i, p in enumerate(picks):
        cards.append(f'''  <article class="pick" id="pick-{i+1}">
    <div class="pick-img"><img src="{thumb(p["image"])}" alt="{esc(p["alt"])}" loading="lazy"><span class="img-note">Illustration, not a photo of the item</span></div>
    <div class="pick-body">
      <p class="pick-num">Pick {i+1}</p>
      <h3>{esc(p["name"])}</h3>
      <p class="pick-meta"><span class="chip">{esc(p["price_bracket"])}</span>{rating_chip(p)}</p>
      {safe_line(p)}
      <p>{esc(p["why"])}</p>
      <p class="watch"><strong>Watch out:</strong> {esc(p["con"])}</p>
      {buttons(p, g)}
      <p class="check">{check_line(p, g)}</p>
    </div>
  </article>''')
    related = [x for x in all_guides if x["slug"] in g.get("related", [])]
    rel_html = ""
    if related:
        rel_html = ('<section class="g-section"><h2>Related guides</h2><ul class="rel">' +
                    "".join(f'<li><a href="/guides/{r["slug"]}.html">{esc(r["title"])}</a></li>' for r in related) +
                    "</ul></section>")
    article = {
        "@context": "https://schema.org", "@type": "Article", "headline": g["title"], "description": g["description"],
        "datePublished": g["published"], "dateModified": g["updated"], "mainEntityOfPage": url,
        "author": {"@type": "Organization", "name": "Nest & Paws", "url": SITE + "/"},
        "publisher": {"@type": "Organization", "name": "Nest & Paws", "url": SITE + "/"}}
    crumbs = {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Nest & Paws", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": "Guides", "item": SITE + "/guides/"},
        {"@type": "ListItem", "position": 3, "name": g["title"], "item": url}]}
    hero_file = os.path.join(ROOT, "images", "guides", "hero", g["slug"] + ".jpg")
    hero = ""
    if os.path.exists(hero_file):
        hero = (f'<figure class="g-hero"><img src="/images/guides/hero/{g["slug"]}.jpg" alt="{esc(g.get("hero_alt", g["title"]))}" width="1376" height="768" fetchpriority="high">'
                '</figure>')
    jump = "".join(f'<a href="#pick-{i+1}">{esc(p["name"].split(" (")[0].split(",")[0])}</a>' for i, p in enumerate(picks))
    bar = f'<div class="pick-bar" role="navigation" aria-label="Jump to a pick"><b>Jump to</b>{jump}</div>' if picks else ""
    disc = f'<p class="disclosure-line">{esc(DISCLOSURE)}</p>' if DISCLOSURE else ""
    gallery_html, gallery_schema = render_gallery(g)
    gallery_ld = (f'<script type="application/ld+json">{json.dumps(gallery_schema, ensure_ascii=False)}</script>\n  ' if gallery_schema else "")
    skipped = "".join(f"<li>{esc(s)}</li>" for s in g["skipped"])
    how = "".join(f"<li>{esc(s)}</li>" for s in g["how_picked"])
    hook = "".join(f"<p>{esc(t)}</p>" for t in g["hook"])
    picks_html = ""
    if picks:
        picks_html = f'''  <section class="g-section" id="quick-picks">
    <h2>Quick picks</h2>
    <div class="qp-scroll"><table class="qp">
      <thead><tr><th>Pick</th><th>Best for</th><th>Watch out</th><th>Price</th></tr></thead>
      <tbody>
{rows}
      </tbody>
    </table></div>
    {safe_note_html}
  </section>
  <section class="g-section">
    <h2>The picks</h2>
{chr(10).join(cards)}
  </section>'''
    if g.get("compare"):
        has_lrv = all(c.get("lrv") for c in g["compare"])
        crow = "\n".join(f'      <tr><td data-label="Color">{esc(c["name"])}</td><td data-label="Code">{esc(c["code"])}</td><td data-label="Hex">{esc(c["hex"])}</td>' + (f'<td data-label="Light reflectance">{esc(str(c["lrv"]))}</td>' if has_lrv else '') + f'<td data-label="Watch out">{esc(c["note"])}</td></tr>' for c in g["compare"])
        lrv_th = "<th>LRV</th>" if has_lrv else ""
        picks_html += f'''
  <section class="g-section" id="compare">
    <h2>{esc(g.get("compare_title", "At a glance"))}</h2>
    <div class="qp-scroll"><table class="qp">
      <thead><tr><th>Color</th><th>Code</th><th>Hex</th>{lrv_th}<th>Watch out</th></tr></thead>
      <tbody>
{crow}
      </tbody>
    </table></div>
  </section>'''
    if g.get("tips"):
        tl = "".join(f'<h3>{esc(t["h"])}</h3><p>{esc(t["p"])}</p>' for t in g["tips"])
        picks_html += f'''
  <section class="g-section" id="tips">
    <h2>{esc(g.get("tips_title", "Before you paint"))}</h2>
    {tl}
  </section>'''
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{esc(g["title"])} | Nest &amp; Paws</title>
  <meta name="description" content="{esc(g["description"])}">
  <link rel="canonical" href="{url}">
  {FONTS}
  <link rel="stylesheet" href="/shared.css">
  <meta property="og:site_name" content="Nest &amp; Paws">
  <meta property="og:title" content="{esc(g["title"])}">
  <meta property="og:description" content="{esc(g["description"])}">
  <meta property="og:url" content="{url}">
  <meta property="og:type" content="article">
  <meta name="twitter:card" content="summary_large_image">
  <script type="application/ld+json">{json.dumps(article, ensure_ascii=False)}</script>
  <script type="application/ld+json">{json.dumps(crumbs, ensure_ascii=False)}</script>
  {gallery_ld}</head>
<body>
{nav()}
<main class="guide">
  <header class="g-head">
    <p class="g-kicker">{esc(g["problem_tag"])} guide · {esc(g["constraint"])}</p>
    <h1>{esc(g["title"])}</h1>
    <p class="g-dek">{esc(g["dek"])}</p>
    <p class="g-by">By Nest &amp; Paws · Checked {esc(g["last_checked"])} · <a href="/start-here.html">How we research</a></p>
    {disc}
  </header>
  {hero}
  {bar}
  <section class="g-section">
    {hook}
  </section>
{gallery_html}
{picks_html}
  <section class="g-section">
    <h2>{esc(g.get("final_title", "If you buy one"))}</h2>
    <p>{esc(g["final"])}</p>
  </section>
  <section class="g-section">
    <h2>{esc(g.get("skipped_title", "What was skipped"))}</h2>
    <ul>{skipped}</ul>
  </section>
  <section class="g-section">
    <h2>{esc(g.get("how_title", "How these were picked"))}</h2>
    <ul>{how}</ul>
    <p class="g-note">Not tested by us. {esc(g["how_note"]) if g.get("how_note") else "Ratings and review notes come from the Amazon listing on " + esc(g["last_checked"]) + "; review summaries on Amazon are generated from customer reviews. Prices are brackets because Amazon prices change. Product images on this page are illustrations."}</p>
  </section>
  {rel_html}
</main>
{footer()}
</body>
</html>
'''


def hero_src(g):
    f = os.path.join(ROOT, "images", "guides", "hero", g["slug"] + ".jpg")
    return f"/images/guides/hero/{g['slug']}.jpg" if os.path.exists(f) else ""


def render_index(all_guides):
    items = []
    for n, g in enumerate(all_guides):
        src = hero_src(g)
        img = f'<span class="gx-img"><img src="{src}" alt="" width="1376" height="768" loading="{"eager" if n < 2 else "lazy"}"></span>' if src else ""
        items.append(f'''    <a class="gx{" gx-lead" if n == 0 else ""} reveal" href="/guides/{g["slug"]}.html">
      {img}
      <span class="gx-body">
        <span class="gx-tag">{esc(g["problem_tag"])} guide</span>
        <span class="gx-title">{esc(g["title"])}</span>
        <span class="gx-dek">{esc(g["dek"])}</span>
        <span class="gx-meta">{esc(g["meta_count"]) if g.get("meta_count") else str(len(g["picks"])) + " picks"} · {esc(g["constraint"])}</span>
        <span class="g-more">Read the guide →</span>
      </span>
    </a>''')
    url = SITE + "/guides/"
    lst = {"@context": "https://schema.org", "@type": "ItemList", "name": "Nest & Paws guides", "itemListElement": [
        {"@type": "ListItem", "position": i + 1, "url": f"{SITE}/guides/{g['slug']}.html", "name": g["title"]} for i, g in enumerate(all_guides)]}
    return f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Guides | Nest &amp; Paws</title>
  <meta name="description" content="Compare paint colors, floors and room styles in the same room, or fix one small-space problem. Researched guides for renters and small homes.">
  <link rel="canonical" href="{url}">
  {FONTS}
  <link rel="stylesheet" href="/shared.css">
  <meta property="og:site_name" content="Nest &amp; Paws">
  <meta property="og:title" content="Guides | Nest &amp; Paws">
  <meta property="og:url" content="{url}">
  <meta property="og:type" content="website">
  <script type="application/ld+json">{json.dumps(lst, ensure_ascii=False)}</script>
</head>
<body>
{nav()}
<main class="guide guide-wide">
  <header class="g-head">
    <p class="g-kicker">Guides</p>
    <h1>Guides for renters and small homes</h1>
    <p class="g-dek">Compare paint, floors and room styles side by side, or fix one small-space problem. Each guide says what to watch for.</p>
  </header>
  <section class="gx-grid">
{chr(10).join(items)}
  </section>
</main>
{footer()}
</body>
</html>
'''


def main():
    guides = []
    for f in glob.glob(os.path.join(ROOT, "tools", "guides", "*.json")):
        guides.append(json.load(open(f, encoding="utf-8")))
    guides.sort(key=lambda g: (g["published"], g["slug"]), reverse=True)
    os.makedirs(os.path.join(ROOT, "guides"), exist_ok=True)
    for g in guides:
        with open(os.path.join(ROOT, "guides", f"{g['slug']}.html"), "w", encoding="utf-8") as fh:
            fh.write(render_guide(g, guides))
    with open(os.path.join(ROOT, "guides", "index.html"), "w", encoding="utf-8") as fh:
        fh.write(render_index(guides))
    print(f"built {len(guides)} guides + index")


if __name__ == "__main__":
    main()
