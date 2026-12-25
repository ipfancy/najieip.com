#!/usr/bin/env python3
import sqlite3, json, os, re, subprocess, glob, datetime
REPO = os.path.expanduser("~/wiki/najieip-verify")
DB = os.path.expanduser("~/wiki/database/content.db")

print("=== 1) content.db recent published ===")
con = sqlite3.connect(DB)
cur = con.cursor()
try:
    rows = cur.execute("SELECT article_id,title,publish_date,source_file FROM articles WHERE status='published' AND publish_date >= date('now','-3 days') ORDER BY publish_date").fetchall()
except Exception as e:
    print("ERR", e); rows = []
for r in rows:
    print(" | ".join(str(x)[:70] for x in r))

print("\n=== 2) .published.json recent ===")
pj = os.path.expanduser("~/wiki/digital-employees/articles/.published.json")
try:
    d = json.load(open(pj))
    items = d.items() if isinstance(d, dict) else [(x.get("slug"), x) for x in d]
    recent = []
    for k, v in items:
        if isinstance(v, dict):
            ts = str(v.get("published_at") or v.get("date") or "")
            if ts >= "2026-12-23":
                recent.append((k, ts[:16]))
    for k, t in sorted(recent, key=lambda x: x[1]):
        print(k, t)
except Exception as e:
    print("ERR", e)

print("\n=== 3) recently git-touched article pages ===")
out = subprocess.run(["git", "-C", REPO, "log", "--since=3.days", "--name-only", "--diff-filter=AM", "--pretty=format:"], capture_output=True, text=True).stdout
files = sorted({f for f in out.split("\n") if f.strip()})
arts = [f for f in files if f.endswith(".html") and "/blog/" in f and "index.html" not in f]
for a in arts:
    print(a)

print("\n=== 4) index card check for recent articles ===")
main = open(os.path.join(REPO, "blog/index.html")).read()
brands = {"mili": open(os.path.join(REPO, "mili/blog/index.html")).read(),
          "najie": open(os.path.join(REPO, "najie/blog/index.html")).read(),
          "aipunajie": open(os.path.join(REPO, "aipunajie/blog/index.html")).read()}
for a in arts:
    slug = os.path.basename(a)[:-5]
    brand = a.split("/")[0]
    mc = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug) + r'[^"]*"', main))
    bc = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug) + r'[^"]*"', brands.get(brand, "")))
    print(f"{a}  main_cards={mc} brand_cards({brand})={bc}")
