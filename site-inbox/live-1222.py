#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""线上终验 2026-12-22"""
import os, re, subprocess, time, hashlib

REPO = os.path.expanduser("~/wiki/najieip-verify")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
SLUG = "20261222-mili-platform-takedown-15days"
URL = f"https://najieip.com/mili/blog/{SLUG}.html"

def get(url, tries=3, timeout=30):
    last = ""
    for i in range(tries):
        p = subprocess.run(["curl", "-s", "--max-time", str(timeout), "-A", UA, url],
                           capture_output=True)
        if p.returncode == 0 and len(p.stdout) > 200:
            return p.stdout
        time.sleep(3)
    return b""

def code(url, tries=3):
    last = "000"
    for i in range(tries):
        p = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA,
                            "--max-time", "30", url], capture_output=True, text=True)
        last = (p.stdout or "000").strip() or "000"
        if last == "200":
            return last
        time.sleep(2)
    return last

local = open(os.path.join(REPO, "mili/blog", SLUG + ".html"), "rb").read()
print("== 线上文章页 ==")
print("http:", code(URL))
live = get(URL + "?cb=%d" % int(time.time()))
print("live_bytes:", len(live), "local_bytes:", len(local))
lt = live.decode("utf-8", "ignore")
print("h1:", len(re.findall(r"<h1[ >]", lt)), "ld:", lt.count("application/ld+json"),
      "og:image:", "og:image" in lt, "stars:", lt.count("**"))
print("IDENTICAL" if live == local else "DIFF")

print("== 封面图 ==")
print(code(f"https://najieip.com/img/{SLUG}.png"))

print("== 线上索引卡 HIT ==")
for name, u in (("main", "https://najieip.com/blog/"), ("mili", "https://najieip.com/mili/blog/")):
    b = get(u + "?cb=%d" % int(time.time()), tries=3, timeout=60).decode("utf-8", "ignore")
    hits = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(SLUG), b))
    print(f"{name}: {len(b)}B cards_hit={hits}")

print("== 线上 articles.json ==")
aj = get("https://najieip.com/articles.json?cb=%d" % int(time.time())).decode("utf-8", "ignore")
import json
try:
    d = json.loads(aj)
    arts = d if isinstance(d, list) else d.get("articles", [])
    print("live total:", len(arts), "has_today:", any(SLUG in a.get("url", "") for a in arts))
except Exception as e:
    print("AJERR", e, len(aj))

print("== md 全文包含（用 _163 源） ==")
mp = os.path.expanduser("~/wiki/digital-employees/articles/%s_163.md" % SLUG)
if os.path.exists(mp):
    md = open(mp, encoding="utf-8").read()
    lines = []
    for ln in md.split("\n"):
        s = ln.strip()
        if s.startswith("#") or s.startswith("<!--") or s.startswith("---"):
            continue
        if re.match(r"^\*\*[^*\n]{1,40}\*\*$", s) and len(s) < 60:
            continue
        if re.match(r"^[一二三四五六七八九十]+、", s) and len(s) < 40:
            continue
        lines.append(s)
    m = re.sub(r"\s+", "", "".join(lines))
    m = re.sub(r"[|:：\-—·\"“”'’「」『』【】`*]", "", m)
    body = lt[lt.find("<article"):lt.find("</article>")]
    pg = re.sub(r"<h[1-6].*?</h[1-6]>", " ", body, flags=re.S)
    pg = re.sub(r"<[^>]+>", " ", pg)
    pg = re.sub(r"\s+", "", pg)
    pg = re.sub(r"[|:：\-—·\"“”'’「」『』【】`*]", "", pg)
    print("md_len:", len(m), "pg_len:", len(pg), "contained:", m in pg)
else:
    print("no md source")
