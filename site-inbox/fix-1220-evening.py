#!/usr/bin/env python3
"""SiteOps 12-20 夜修：
A. najie 20261220 数字分身页补 og:image + twitter 全卡（配封面图入库）
B. 主索引补 3 张 najie 缺卡（12-20 数字分身 / 12-16 SEP 指南 / 12-16 商标书式）
用法: python3 site-inbox/fix-1220-evening.py [--apply]
"""
import os, re, sys, json, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
APPLY = "--apply" in sys.argv
FAIL = []

def rd(p):
    return open(p, encoding="utf-8").read()

# ---------- A. head 补 og:image / twitter ----------
page_rel = "najie/blog/20261220-najie-shuzi-fenshen-jizhu.html"
pp = os.path.join(REPO, page_rel)
t = rd(pp)
slug = "20261220-najie-shuzi-fenshen-jizhu"
img_rel = f"img/{slug}.png"
img_path = os.path.join(REPO, img_rel)
title_m = re.search(r'<meta property="og:title" content="([^"]*)"', t)
desc_m = re.search(r'<meta property="og:description" content="([^"]*)"', t)
ogtitle = title_m.group(1) if title_m else ""
ogdesc = desc_m.group(1) if desc_m else ""

if APPLY and not os.path.exists(img_path):
    COVER = os.path.expanduser("~/.hermes/scripts/make-cover-simple.py")
    r = subprocess.run(["python3", COVER, "我的数字分身，今天学会了「记住」", img_path,
                        "数字员工真正的价值，不是能答，是能记住"],
                       capture_output=True, text=True)
    print("COVER_GEN", r.returncode, r.stdout.strip()[:200], r.stderr.strip()[:200])
    print("COVER_SIZE", os.path.getsize(img_path) if os.path.exists(img_path) else "MISSING")

if "og:image" not in t:
    ogimg_url = f"https://najieip.com/{img_rel}"
    block = (f'<meta property="og:image" content="{ogimg_url}">\n'
             f'  <meta property="og:image:width" content="1080">\n'
             f'  <meta property="og:image:height" content="1350">\n'
             f'  <meta name="twitter:card" content="summary_large_image">\n'
             f'  <meta name="twitter:title" content="{ogtitle}">\n'
             f'  <meta name="twitter:description" content="{ogdesc}">\n'
             f'  <meta name="twitter:image" content="{ogimg_url}">')
    old = '<meta name="twitter:card" content="summary">'
    if old not in t:
        FAIL.append("no twitter:card anchor")
    else:
        t2 = t.replace(old, block, 1)
        head_end = t.find("</head>") + 7
        # body 未改动断言
        assert t2[t2.find("</head>") + 7:] == t[head_end:], "BODY CHANGED!"
        assert t2.count('property="og:image"') == 1 and t2.count('name="twitter:image"') == 1
        print("A: head patched, size", len(t.encode()), "->", len(t2.encode()))
        if APPLY:
            open(pp, "w", encoding="utf-8").write(t2)
        t = t2
else:
    print("A: og:image already present")

# ---------- B. 主索引补卡 ----------
main_path = os.path.join(REPO, "blog/index.html")
najie_idx = rd(os.path.join(REPO, "najie/blog/index.html"))
mt = rd(main_path)

def card_blocks(s):
    out = []
    for m in re.finditer(r'<div class="article-card">', s):
        i = m.start(); d = 0; j = i
        while True:
            mo = re.compile(r'<div\b|</div>').search(s, j)
            if not mo: break
            d += 1 if mo.group(0) == '<div' else -1
            j = mo.end()
            if d == 0:
                out.append((i, j)); break
    return out

def date_of(blk):
    m = re.search(r'class="meta">.*?(\d{4}-\d{2}-\d{2})', blk, re.S)
    return m.group(1) if m else None

def najie_card_fields(sl):
    m = re.search(r'<h[23][^>]*><a href="[^"]*' + re.escape(sl), najie_idx)
    if not m: return None
    start = najie_idx.rfind('<div class="article-card">', 0, m.start())
    d = 0; j = start
    while True:
        mo = re.compile(r'<div\b|</div>').search(najie_idx, j)
        d += 1 if mo.group(0) == '<div' else -1
        j = mo.end()
        if d == 0:
            blk = najie_idx[start:j]; break
    title = re.search(r'<h2><a href="[^"]*">(.*?)</a></h2>', blk, re.S).group(1)
    date = re.search(r'(\d{4}-\d{2}-\d{2})', blk).group(1)
    desc = re.search(r'<p>(.*?)</p>', blk, re.S).group(1)
    return dict(slug=sl, title=title, date=date, desc=desc)

NEW = [
    ("20261220-najie-shuzi-fenshen-jizhu", "2026-12-20"),
    ("20261216-najie-sep-licensing-guideline", "2026-12-16"),
    ("20261216-najie-trademark-system-filing-forms", "2026-12-16"),
]

added = 0
for sl, date in NEW:
    if re.search(r'<h[23][^>]*><a href="[^"]*' + re.escape(sl), mt):
        print("B: already has card", sl); continue
    f = najie_card_fields(sl)
    if not f:
        FAIL.append("no najie card template for " + sl); continue
    card = ('<div class="article-card">\n'
            f'      <h2><a href="/najie/blog/{sl}.html">{f["title"]}</a></h2>\n'
            f'      <div class="meta"><span class="tag">纳杰</span> {f["date"]} · 北京纳杰知识产权代理有限公司</div>\n'
            f'      <p>{f["desc"]}</p>\n'
            '    </div>')
    bl = card_blocks(mt)
    dates = [date_of(mt[i:j]) for i, j in bl]
    tgt = None
    for k, d in enumerate(dates):
        if d and d < date:
            tgt = bl[k][0]; break
    if tgt is None:
        tgt = bl[-1][1]
    mt2 = mt[:tgt] + card + "\n  " + mt[tgt:]
    assert mt2.replace(card + "\n  ", "", 1) == mt, "outside-change!"
    mt = mt2; added += 1
    print("B: added", sl, "at", tgt, "cards now", len(card_blocks(mt)))

print("APPLIED_ADDED", added, "FAIL", FAIL)
# 终验
bl = card_blocks(mt)
print("MAIN_CARDS", len(bl), "article_card tags", mt.count('<div class="article-card">'),
      "open", len(re.findall(r'<div\b', mt)), "close", mt.count('</div>'))
print("MALFORMED", sum(1 for i, j in bl if not mt[i:j].lstrip().startswith('<div class="article-card">\n' ) or '<h2><a href=' not in mt[i:j]))
print("STARS", mt.count("**"))
if APPLY and added:
    open(main_path, "w", encoding="utf-8").write(mt)
    print("WROTE main index")
