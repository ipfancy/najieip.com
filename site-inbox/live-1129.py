#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""11-29 夜检线上终验"""
import subprocess, json, re, time

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
def get(url, tries=3, timeout="60"):
    for i in range(tries):
        r = subprocess.run(["curl","-s","-A",UA,"--max-time",timeout,url],
                           capture_output=True)
        if r.returncode == 0 and len(r.stdout) > 300:
            return r.stdout.decode("utf-8","replace")
        time.sleep(3)
    return ""

def code(url):
    for i in range(3):
        r = subprocess.run(["curl","-sI","-o","/dev/null","-w","%{http_code}","-A",UA,"--max-time","30",url],
                           capture_output=True, text=True)
        c = r.stdout.strip()
        if c == "200": return c
        time.sleep(2)
    return c

fails = []
cb = str(int(time.time()))

# 1 today's article live
slug = "20261129-najie-refurbished-bag-trademark-exhaustion"
url = f"https://najieip.com/najie/blog/{slug}.html?cb={cb}"
t = get(url)
local = open(f"/Users/ziganghe/wiki/najieip-verify/najie/blog/{slug}.html", encoding="utf-8").read()
print("live bytes", len(t.encode()), "local bytes", len(local.encode()))
checks = {
  "h1": len(re.findall(r"<h1[\s>]", t)),
  "ld": t.count("application/ld+json"),
  "ogimg": "og:image" in t,
  "stars": len(re.findall(r"(?<![0-9])\*\*", re.sub(r"[0-9]\*{2,}[0-9.]*", "", t))),
  "schema": t.count("https://schema.org"),
}
print("live checks", checks)
if checks["h1"] != 1: fails.append("live h1")
if checks["ld"] < 2: fails.append("live ld")
if not checks["ogimg"]: fails.append("live og:image")
if checks["stars"] != 0: fails.append("live stars")

# 2 cover image
c = code(f"https://najieip.com/img/{slug}.png")
print("cover", c)
if c != "200": fails.append("cover " + c)

# 3 live articles.json
aj = get(f"https://najieip.com/articles.json?cb={cb}")
try:
    d = json.loads(aj)
    arr = d if isinstance(d, list) else d["articles"]
    print("live articles.json count", len(arr))
    if len(arr) != 289: fails.append(f"articles.json {len(arr)}!=289")
except Exception as e:
    fails.append("articles.json parse " + str(e))

# 4 live index cards
for path, label in [(f"/najie/blog/?cb={cb}", "najie idx"), (f"/blog/?cb={cb}", "main idx")]:
    h = get("https://najieip.com" + path)
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), h))
    print(label, "card hits", n, "len", len(h))
    if n != 1: fails.append(label + " card")

# 5 core pages quick
for u in ["https://najieip.com", "https://najieip.com/mili/", "https://najieip.com/najie/", "https://najieip.com/sitemap.xml"]:
    c = code(u)
    if c != "200": fails.append(u + " " + c)
print("CORE_OK")

print("FAILURES=", fails if fails else "NONE")
