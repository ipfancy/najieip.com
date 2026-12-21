#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""SiteOps 每日巡检 diag 2026-12-21 (evening)"""
import os, re, json, sqlite3, subprocess, time, glob

REPO = os.path.expanduser("~/wiki/najieip-verify")
DB = os.path.expanduser("~/wiki/database/content.db")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def curl_code(url, tries=3):
    last = "000"
    for i in range(tries):
        p = subprocess.run(["curl","-sI","-o","/dev/null","-w","%{http_code}","-A",UA,"--max-time","30",url],
                           capture_output=True, text=True)
        last = (p.stdout or "000").strip() or "000"
        if last == "200":
            return last
        time.sleep(2)
    return last

print("=== 1. HTTP 核心页 ===")
core = ["https://najieip.com", "https://najieip.com/mili/", "https://najieip.com/najie/",
        "https://najieip.com/blog/", "https://najieip.com/sitemap.xml", "https://najieip.com/llms.txt"]
for u in core:
    print(curl_code(u), u)

print("\n=== 2. content.db 近2天已发布 ===")
con = sqlite3.connect(DB)
cur = con.cursor()
try:
    rows = cur.execute("SELECT article_id, title, publish_date FROM articles WHERE status='published' AND publish_date >= date('now','-2 days') ORDER BY publish_date DESC").fetchall()
except Exception as e:
    print("SQLERR", e)
    rows = []
    try:
        rows = cur.execute("SELECT article_id, title, publish_date FROM articles WHERE publish_date >= date('now','-2 days') ORDER BY publish_date DESC").fetchall()
    except Exception as e2:
        print("SQLERR2", e2)
for r in rows:
    print(r)

main_idx = open(os.path.join(REPO,"blog/index.html"), encoding="utf-8").read()
brand_idx = {}
for b in ("mili","najie","aipunajie"):
    p = os.path.join(REPO,b,"blog/index.html")
    brand_idx[b] = open(p, encoding="utf-8").read() if os.path.exists(p) else ""

def card_hits(t, slug):
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))

print("\n=== 3. 近2天文章的索引/页面命中 ===")
for aid, title, pd in rows:
    print(f"[{aid}] {pd} | {title}")

# 扫描品牌博客目录最近文件（按 mtime / 文件名日期）
print("\n=== 4. 品牌博客最近3日文章页 ===")
recent_pages = []
for b in ("mili","najie","aipunajie"):
    d = os.path.join(REPO,b,"blog")
    for f in sorted(glob.glob(os.path.join(d,"*.html")), key=os.path.getmtime, reverse=True)[:6]:
        fn = os.path.basename(f)
        if fn == "index.html":
            continue
        m = re.match(r'^(\d{8})', fn)
        if m and m.group(1) >= "20261219":
            recent_pages.append((b, fn, os.path.getsize(f)))
for r in recent_pages:
    b, fn, sz = r
    slug = fn[:-5]
    in_main = card_hits(main_idx, slug)
    in_brand = card_hits(brand_idx[b], slug) if brand_idx[b] else -1
    print(f"{r[0]}/{fn} {sz}B | main_cards={in_main} brand_cards={in_brand}")

print("\n=== 5. articles.json 首页 top6 曝光检查 ===")
aj = os.path.join(REPO,"articles.json")
if os.path.exists(aj):
    d = json.load(open(aj, encoding="utf-8"))
    arts = d if isinstance(d, list) else d.get("articles", [])
    print("total", len(arts))
    for a in arts[:6]:
        url = a.get("url","")
        fp = os.path.join(REPO, url.lstrip("/"))
        print(("OK " if os.path.exists(fp) else "404 "), url, a.get("date",""))
else:
    print("NO articles.json")
