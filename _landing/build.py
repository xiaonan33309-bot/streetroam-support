"""Build the promo page (index.html) of every language, the sitemap, and the search tags on the help pages.

usage: python3 _landing/build.py        (from the repository root; only the standard library is needed)
Text is in content.py. Pictures and fonts are ready-made files in /promo. GitHub Pages does not publish folders
that start with an underscore, so nothing in here is public on the site.
"""
import html, json, re, sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
from content import C, ORDER

BASE = "https://xiaonan33309-bot.github.io/streetroam-support/"
STORE = "https://apps.apple.com/app/id6837998741"
MAIL = "info@mbtix-g.com"
# The first is the large picture at the top. Same order as "scenes" in content.py.
SCENES = ["canal", "avenue", "waterfront", "harbor", "bridge", "oldtown", "station"]
NAMES = {"": "English", "ja": "日本語", "zh-hans": "简体中文", "zh-hant": "繁體中文", "ko": "한국어", "fr": "Français",
         "de": "Deutsch", "es": "Español (España)", "es-419": "Español (Latinoamérica)", "it": "Italiano",
         "pt-br": "Português (Brasil)", "pt-pt": "Português (Portugal)"}
OG_LOCALE = {"": "en_US", "ja": "ja_JP", "zh-hans": "zh_CN", "zh-hant": "zh_TW", "ko": "ko_KR", "fr": "fr_FR", "de": "de_DE",
             "es": "es_ES", "es-419": "es_LA", "it": "it_IT", "pt-br": "pt_BR", "pt-pt": "pt_PT"}
E = html.escape


def url(folder, page=""):
    return BASE + (folder + "/" if folder else "") + (page + "/" if page else "")


def alternates(page=""):
    links = [f'<link rel="alternate" hreflang="{C[f]["lang"]}" href="{url(f, page)}">' for f in ORDER]
    return "".join(links) + f'<link rel="alternate" hreflang="x-default" href="{url("", page)}">'


def compare(c, up, i, eager=False):
    name, caption = SCENES[i], c["scenes"][i]
    sizes = "(min-width:900px) 58vw, 100vw" if eager else "(min-width:900px) 44vw, 100vw"
    def img(kind, label):
        load = 'fetchpriority="high"' if eager else 'loading="lazy"'
        return (f'<img class="{kind}" src="{up}promo/{name}-{kind}-1200.webp" srcset="{up}promo/{name}-{kind}-720.webp 720w, '
                f'{up}promo/{name}-{kind}-1200.webp 1200w" sizes="{sizes}" width="1200" height="800" '
                f'alt="{E(caption)} ({E(label)})" {load}>')
    return (f'<figure><div class="cmp">{img("anime", c["after"])}{img("photo", c["before"])}<i class="bar"></i>'
            f'<span class="tag l">{E(c["before"])}</span><span class="tag r">{E(c["after"])}</span>'
            f'<input type="range" min="0" max="100" value="50" aria-label="{E(c["drag"])}: {E(caption)}"></div>'
            + ("" if eager else f'<figcaption>{E(caption)}</figcaption>') + '</figure>')


def data(folder, c):
    app = {"@type": "MobileApplication", "@id": BASE + "#app", "name": c["brand"], "alternateName": ["Corner Postcard", "街角明信片", "StreetRoam"],
           "description": c["desc"], "operatingSystem": "iOS 17.0 or later", "applicationCategory": "PhotographyApplication",
           "applicationSuite": "iPhone", "url": url(folder), "installUrl": STORE, "sameAs": STORE,
           "image": BASE + "promo/icon-512.png", "screenshot": [f"{BASE}promo/{s}-anime-1200.webp" for s in SCENES],
           "inLanguage": [C[f]["lang"] for f in ORDER], "featureList": [h for h, _ in c["f"]],
           "offers": {"@type": "Offer", "price": "2.99", "priceCurrency": "USD", "url": STORE, "availability": "https://schema.org/InStock"}}
    app.pop("applicationSuite")
    faq = {"@type": "FAQPage", "@id": url(folder) + "#faq", "inLanguage": c["lang"],
           "mainEntity": [{"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in c["faq"]]}
    page = {"@type": "WebPage", "@id": url(folder), "url": url(folder), "name": c["title"], "description": c["desc"],
            "inLanguage": c["lang"], "about": {"@id": BASE + "#app"}}
    text = json.dumps({"@context": "https://schema.org", "@graph": [page, app, faq]}, ensure_ascii=False, separators=(",", ":"))
    return text.replace("</", "<\\/")


# First visit to the main address: go to the page in the browser's language. A language picked by hand is kept.
PICK = """<script>(function(){try{var k="lang",s=localStorage.getItem(k),b=document.referrer.indexOf(location.origin+location.pathname)===0;
if(s!==null||b)return;var m=%s,l=navigator.languages||[navigator.language],i,x,t;
for(i=0;i<l.length;i++){x=l[i].toLowerCase();if(x.indexOf("en")===0)return;
if(x.indexOf("zh")===0)t=/hant|tw|hk|mo/.test(x)?"zh-hant":"zh-hans";
else if(x.indexOf("es")===0)t=(x==="es"||x==="es-es")?"es":"es-419";
else if(x.indexOf("pt")===0)t=x==="pt-pt"?"pt-pt":"pt-br";
else t=m[x.split("-")[0]];
if(t){location.replace(t+"/"+location.search+location.hash);return}}}catch(e){}})()</script>""" % json.dumps(
    {f: f for f in ("ja", "ko", "fr", "de", "it")}, separators=(",", ":"))


def landing(folder):
    c = C[folder]
    up = "../" if folder else "./"
    langs = "".join(f'<a href="{up}{f + "/" if f else ""}" lang="{C[f]["lang"]}" hreflang="{C[f]["lang"]}" data-l="{f}"'
                    + (' aria-current="page"' if f == folder else "") + f'>{E(NAMES[f])}</a>' for f in ORDER)
    h1 = E(c["h1"]).replace("\n", "<br>")
    shot = lambda n: f'{up}promo/{n}.webp'
    msg = folder if folder else "en"
    f = c["f"]
    card = lambda n: f'<div><h3>{E(f[n][0])}</h3><p>{E(f[n][1])}</p></div>'
    font = {"latin": "latin", "ko": "ko"}.get(c["font"], msg)
    return f"""<!doctype html>
<html lang="{c['lang']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(c['title'])}</title><meta name="description" content="{E(c['desc'])}">
{PICK if not folder else ""}<link rel="canonical" href="{url(folder)}">{alternates()}
<meta name="apple-itunes-app" content="app-id=6837998741"><meta name="robots" content="max-image-preview:large">
<meta property="og:type" content="website"><meta property="og:site_name" content="{E(c['brand'])}"><meta property="og:title" content="{E(c['title'])}"><meta property="og:description" content="{E(c['desc'])}"><meta property="og:url" content="{url(folder)}"><meta property="og:locale" content="{OG_LOCALE[folder]}"><meta property="og:image" content="{BASE}promo/share.jpg"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" href="{up}promo/icon-64.png"><link rel="apple-touch-icon" href="{up}promo/icon-180.png"><meta name="theme-color" content="#0d3b46">
<link rel="preload" href="{up}promo/title-{font}.woff2" as="font" type="font/woff2" crossorigin>
<style>@font-face{{font-family:Title;src:url({up}promo/title-{font}.woff2) format("woff2");font-display:swap}}</style><link rel="stylesheet" href="{up}promo/promo.css">
<script type="application/ld+json">{data(folder, c)}</script></head>
<body class="{c['font']}">
<div class="top band"><header><a class="brand" href="{up}{folder + '/' if folder else ''}"><img src="{up}promo/icon-180.png" width="40" height="40" alt="">{E(c['brand'])}</a>
<details class="langs"><summary>{E(NAMES[folder])}</summary><nav aria-label="{E(c['langs'])}">{langs}</nav></details></header>
<main><div class="hero"><div class="say"><h1>{h1}</h1><p>{E(c['lead'])}</p>
<div class="get"><a class="cta" href="{STORE}">{E(c['cta'])}</a><div class="qr"><img src="{up}promo/qr.svg" width="92" height="92" alt=""><span>{E(c['scan'])}</span></div></div><p class="buy">{E(c['buy'])}</p></div>
{compare(c, up, 0, True)}</div></div>
<section class="band look"><h2>{E(c['cmp_h'])}</h2><p class="sub">{E(c['cmp_p'])}</p><div class="grid">{''.join(compare(c, up, i) for i in range(1, len(SCENES)))}</div><p class="note">{E(c['note'])}</p></section>
<section class="band do"><h2>{E(c['feat_h'])}</h2>
<div class="row"><img src="{shot('cards-' + msg)}" width="1200" height="900" loading="lazy" alt="{E(f[0][0])}">{card(0)}</div>
<div class="row flip"><img src="{shot('map')}" width="1200" height="900" loading="lazy" alt="{E(f[2][0])}">{card(2)}</div>
<div class="four">{card(1)}{card(3)}{card(4)}{card(5)}</div></section>
<section class="band how"><h2>{E(c['how_h'])}</h2><ol>{''.join(f'<li>{E(s)}</li>' for s in c['how'])}</ol></section>
<section class="band faq" id="faq"><h2>{E(c['faq_h'])}</h2><div class="qa">{''.join(f'<div><h3>{E(q)}</h3><p>{E(a)}</p></div>' for q, a in c['faq'])}</div></section>
<section class="band end"><h2>{E(c['end'])}</h2><a class="cta" href="{STORE}">{E(c['cta'])}</a></section></main>
<footer class="band"><p><a href="./support/">{E(c['support'])}</a><a href="./privacy/">{E(c['privacy'])}</a><a href="mailto:{MAIL}">{E(c['email'])}</a></p><nav aria-label="{E(c['langs'])}">{langs}</nav></footer>
<script src="{up}promo/promo.js"></script></body></html>
"""


def help_page(folder, page):
    """Add description, canonical and language links to a help or privacy page; its text stays as it is."""
    path = ROOT / folder / page / "index.html"
    s = path.read_text(encoding="utf-8")
    s = re.sub(r"<!--seo-->.*?<!--/seo-->", "", s, flags=re.S)
    lead = html.unescape(re.sub(r"<[^>]+>", "", re.search(r'<p class="lead">(.*?)</p>', s, re.S).group(1)))
    h1 = html.unescape(re.sub(r"<[^>]+>", "", re.search(r"<h1>(.*?)</h1>", s, re.S).group(1)))
    tags = f'<!--seo--><meta name="description" content="{E(h1 + " · " + lead)}"><link rel="canonical" href="{url(folder, page)}">{alternates(page)}<!--/seo-->'
    path.write_text(s.replace("</title>", "</title>" + tags, 1), encoding="utf-8")


def sitemap():
    today, rows = date.today().isoformat(), []
    for page in ("", "support", "privacy"):
        alt = "".join(f'<xhtml:link rel="alternate" hreflang="{C[f]["lang"]}" href="{url(f, page)}"/>' for f in ORDER)
        alt += f'<xhtml:link rel="alternate" hreflang="x-default" href="{url("", page)}"/>'
        rows += [f"<url><loc>{url(f, page)}</loc><lastmod>{today}</lastmod>{alt}</url>" for f in ORDER]
    (ROOT / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
                                      'xmlns:xhtml="http://www.w3.org/1999/xhtml">\n' + "\n".join(rows) + "\n</urlset>\n", encoding="utf-8")


if __name__ == "__main__":
    for folder in ORDER:
        assert len(C[folder]["scenes"]) == len(SCENES), folder
        (ROOT / folder / "index.html").write_text(landing(folder), encoding="utf-8")
        for page in ("support", "privacy"):
            help_page(folder, page)
    sitemap()
    print("built", len(ORDER), "languages")
