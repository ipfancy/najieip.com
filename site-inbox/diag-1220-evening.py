#!/usr/bin/env python3
"""SiteOps 12-20 夜检：当日/补发页六项 + 索引卡 + articles.json"""
import os, re, json, glob

REPO = os.path.expanduser("~/wiki/najieip-verify")
PAGES = [
    ("mili", "mili/blog/20261220-mili-parameter-patent-97-invalid-overturned.html"),
    ("najie", "najie/blog/20261220-najie-shuzi-fenshen-jizhu.html"),
    ("najie", "najie/blog/20261216-najie-sep-licensing-guideline.html"),
    ("najie", "najie/blog/20261216-najie-trademark-system-filing-forms.html"),
]

def check_page(brand, rel):
    p = os.path.join(REPO, rel)
    t = open(p, encoding="utf-8").read()
    slug = os.path.basename(rel)[:-5]
    body_i = t.find("<body")
    art = t[body_i:] if body_i >= 0 else t
    m = re.search(r"<article.*?</article>", art, re.S)
    art = m.group(0) if m else art
    desc = re.search(r'<meta name="description" content="([^"]*)"', t)
    title = re.search(r"<title>(.*?)</title>", t, re.S)
    ogimg = re.search(r'<meta property="og:image" content="([^"]*)"', t)
    ld = t.count("application/ld+json")
    types = re.findall(r'"@type":\s*"([^"]+)"', t)
    h1 = len(re.findall(r"<h1[ >]", art))
    h2 = len(re.findall(r"<h2[ >]", art))
    stars = len(re.findall(r"[0-9*]\*{2}", t))
    # markdown table leak
    tbl_leak = len(re.findall(r"<p>\s*\|", art))
    # leak markers
    leaks = {
        "p_dash": len(re.findall(r"<p>\s*-{3,}\s*</p>", art)),
        "p_gt": len(re.findall(r"<p[^>]*>\s*&gt;", art)),
        "fm": len(re.findall(r"<p>\s*(slug|title|date|brand|style|voice|end|tags|author)\s*[:：]", art)),
        "ascii_quote": art.count('"'),
    }
    md5 = os.path.exists(p)
    return dict(rel=rel, brand=brand, slug=slug, size=len(t.encode()),
                h1=h1, h2=h2, ld=ld, types=types[:4],
                ogimg=(ogimg.group(1) if ogimg else None),
                desc_len=(len(desc.group(1)) if desc else 0),
                desc_eq_title=(desc and title and desc.group(1).strip() == re.sub(r"\s*—.*$", "", title.group(1)).strip()),
                stars=stars, tbl_leak=tbl_leak, leaks=leaks)

def card_count(path, slug):
    t = open(path, encoding="utf-8").read()
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))

rows = []
for brand, rel in PAGES:
    info = check_page(brand, rel)
    slug = info["slug"]
    bin_ = os.path.join(REPO, brand, "blog", "index.html")
    main = os.path.join(REPO, "blog", "index.html")
    info["brand_cards"] = card_count(bin_, slug)
    info["main_cards"] = card_count(main, slug)
    rows.append(info)

print(json.dumps(rows, ensure_ascii=False, indent=1))

# articles.json
aj = json.load(open(os.path.join(REPO, "articles.json"), encoding="utf-8"))
arr = aj if isinstance(aj, list) else aj.get("articles", [])
print("ARTICLES_JSON_COUNT", len(arr))
for r in rows:
    hits = [i for i, a in enumerate(arr) if r["slug"] in a.get("url", "")]
    print("AJ", r["slug"], hits, "top6" if any(i < 6 for i in hits) else "")
print("TOP6", json.dumps([a.get("url") for a in arr[:6]], ensure_ascii=False))

# verify files exist for top6 and all
missing = [a.get("url") for a in arr if not os.path.exists(os.path.join(REPO, a.get("url", "").lstrip("/")))]
print("AJ_MISSING_FILES", len(missing), missing[:5])
