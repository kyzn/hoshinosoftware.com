"""Add description, canonical, hreflang and JSON-LD to app pages; write sitemap.xml, robots.txt, llms.txt.
Idempotent: the injected head block sits between <!-- agent-meta --> markers and is replaced on rerun."""
import html, json, re, subprocess, sys
from pathlib import Path

DOCS = Path(sys.argv[1]).resolve()
SITE = "https://hoshinosoftware.com"
START, END = "<!-- agent-meta -->", "<!-- /agent-meta -->"

OS = {}  # app -> operatingSystem, from homepage categories
CAT_OS = {"Smartphone": "iOS", "Smartwatch": "watchOS", "Computer": "macOS"}
home = (DOCS / "index.html").read_text()
catalog = []  # (category, app, name, tagline)
for sec in re.findall(r'<h2>(.*?)</h2></div><ul class="catalog-grid">(.*?)</ul>', home):
    cat, body = sec
    for app, name, tag in re.findall(r'href="\./([^/]+)/".*?<h3>(.*?)</h3><p>(.*?)</p>', body):
        OS[app] = CAT_OS[cat]
        catalog.append((cat, app, html.unescape(name), html.unescape(tag)))

TR_FIRST = {"musahitsayaci", "plaka"}
def hreflang(lang): return {"zh-hans": "zh-Hans", "zh-hant": "zh-Hant"}.get(lang, lang)

def strip(s): return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", s))).strip()

def describe(p):
    text = strip(p)
    sents = re.findall(r".+?(?:[.!?。！？](?=\s|$)|[。！？]|$)", text)
    out = ""
    for s in (x.strip() for x in sents if x.strip()):
        out = out + ("" if not out or out[-1] in "。！？" else " ") + s
        if len(out) >= 90: break
    if len(out) > 160:
        cut = out[:157]
        out = (cut.rsplit(" ", 1)[0] if " " in cut else cut).rstrip(",:;،") + "…"
    return out

def lastmod(path):
    # Uncommitted edits ship with the next push, so they count as today.
    dirty = subprocess.run(["git", "status", "--porcelain", "--", str(path)], cwd=DOCS, capture_output=True, text=True)
    if dirty.stdout.strip(): return __import__("datetime").date.today().isoformat()
    r = subprocess.run(["git", "log", "-1", "--format=%cs", "--", str(path)], cwd=DOCS, capture_output=True, text=True)
    return r.stdout.strip() or None

def inject(path, block):
    src = path.read_text()
    src = re.sub(r"\n?" + re.escape(START) + r".*?" + re.escape(END) + r"\n?", "\n", src, flags=re.S)
    src = src.replace("</head>", block + "\n</head>", 1)
    path.write_text(src)

pages = []  # (url, path)
for app_dir in sorted(p for p in DOCS.iterdir() if p.is_dir() and p.name in OS):
    app = app_dir.name
    langs = sorted(d.name for d in app_dir.iterdir() if (d / "index.html").exists() and d.name != "images")
    targets = [(l, app_dir / l / "index.html", f"{SITE}/{app}/{l}/") for l in langs] or \
              [(None, app_dir / "index.html", f"{SITE}/{app}/")]
    default = "tr" if app in TR_FIRST else "en"
    for lang, path, url in targets:
        src = path.read_text()
        title = strip(re.search(r"<title>(.*?)</title>", src, re.S).group(1))
        intro = re.search(r'class="product-heading".*?<p>(.*?)</p>', src, re.S).group(1)
        desc = describe(intro)
        store = re.search(r"https://apps\.apple\.com/app/id(\d+)", src).group(1)
        icon = re.search(r'<img src="(?:\.\./)+icons/([^"?]+)', src).group(1)
        page_lang = re.search(r'<html lang="([^"]+)"', src).group(1)
        req = re.search(r'class="compatibility-note">(.*?)</p>', src)
        ld = {
            "@context": "https://schema.org", "@type": "SoftwareApplication",
            "name": title, "description": desc, "operatingSystem": OS[app],
            "url": url, "downloadUrl": f"https://apps.apple.com/app/id{store}",
            "image": f"{SITE}/icons/{icon}", "inLanguage": page_lang,
            "publisher": {"@type": "Organization", "name": "Hoshino Software & Security", "url": SITE + "/"},
        }
        if req: ld["softwareRequirements"] = strip(req.group(1))
        lines = [START,
                 f'<meta name="description" content="{html.escape(desc, quote=False).replace(chr(34), "&quot;")}">',
                 f'<link rel="canonical" href="{url}">']
        if lang:
            lines += [f'<link rel="alternate" hreflang="{hreflang(l)}" href="{SITE}/{app}/{l}/">' for l in langs]
            lines.append(f'<link rel="alternate" hreflang="x-default" href="{SITE}/{app}/{default if default in langs else "en"}/">')
        lines += ['<script type="application/ld+json">' + json.dumps(ld, ensure_ascii=False) + "</script>", END]
        inject(path, "\n".join(lines))
        pages.append((url, path))

# homepage
org = {"@context": "https://schema.org", "@type": "Organization", "name": "Hoshino Software & Security",
       "alternateName": "星野ソフトウェア＆セキュリティ", "url": SITE + "/", "logo": f"{SITE}/hoshino.png"}
inject(DOCS / "index.html", "\n".join([START, f'<link rel="canonical" href="{SITE}/">',
       '<script type="application/ld+json">' + json.dumps(org, ensure_ascii=False) + "</script>", END]))
pages.insert(0, (SITE + "/", DOCS / "index.html"))

sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for url, path in pages:
    lm = lastmod(path)
    sm.append(f"  <url><loc>{url}</loc>" + (f"<lastmod>{lm}</lastmod>" if lm else "") + "</url>")
sm.append("</urlset>")
(DOCS / "sitemap.xml").write_text("\n".join(sm) + "\n")

(DOCS / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")

llms = ["# Hoshino Software & Security", "",
        "> Small, focused apps for iPhone, iPad, Apple Watch and Mac.", "",
        "Each app has a page per language at /<app>/<lang>/ with features, support and legal sections.", ""]
for cat in dict.fromkeys(c for c, *_ in catalog):
    llms.append(f"## {cat}\n")
    for c, app, name, tag in catalog:
        if c != cat: continue
        app_dir = DOCS / app
        has = (app_dir / "en" / "index.html").exists()
        llms.append(f"- [{name}]({SITE}/{app}/{'en/' if has else ''}): {tag}")
    llms.append("")
(DOCS / "llms.txt").write_text("\n".join(llms))
print(f"{len(pages)} pages")
