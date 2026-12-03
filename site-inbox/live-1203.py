#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""1203 夜班线上终验：文章页 + 封面 + 索引卡 + live articles.json"""
import subprocess, time, re, json, os

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
slug = "20261203-mili-trademark-after-company-deregistration"
URL = f"https://najieip.com/najie/blog/{slug}.html?cb={int(time.time())}"
IMG = f"https://najieip.com/img/{slug}.png"
FAIL = []

def get(url, binary=False, tries=3):
    for i in range(tries):
        cmd = ["curl", "-4", "-sL", "-A", UA, "--max-time", "60"]
        if binary:
            cmd += ["-o", "/dev/null", "-w", "%{http_code}"]
        cmd += [url]
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
        out = r.stdout
        if binary:
            if out.strip() == "200":
                return out.strip()
        elif out and len(out) > 500:
            return out
        time.sleep(15)
    return "" if not binary else "000"

# 等待 Pages 构建：最多 4 轮
t = ""
for k in range(4):
    t = get(URL)
    if t and "twitter:image" in t and f"img/{slug}.png" in t:
        break
    time.sleep(40)

if not t:
    FAIL.append("article page unreachable")
else:
    checks = {
        "h1==1": len(re.findall(r"<h1", t)) == 1,
        "ld==2": t.count("application/ld+json") == 2,
        "og:image": "og:image" in t,
        "og:site_name": 'og:site_name' in t,
        "twitter:card=large": 'summary_large_image' in t,
        "twitter:image": 'twitter:image' in t,
        "keywords": 'name="keywords"' in t,
        "stars0": len(re.findall(r"(?<![0-9*])\*\*", t)) == 0,
        "gt-leak0": "<p>&gt;" not in t,
        "desc>80": len(re.search(r'<meta name="description" content="([^"]*)"', t).group(1)) > 80,
    }
    for k, v in checks.items():
        print(("PASS " if v else "FAIL ") + k)
        if not v:
            FAIL.append(k)
    print("live_bytes", len(t.encode()))

code = get(IMG, binary=True)
print("img", code)
if code != "200":
    FAIL.append("img " + code)

# articles.json
aj = get(f"https://najieip.com/articles.json?cb={int(time.time())}", tries=4)
if aj:
    d = json.loads(aj)
    arr = d if isinstance(d, list) else d.get("articles", [])
    print("live_articles_json", len(arr))
    if len(arr) != 295:
        FAIL.append(f"articles.json {len(arr)}")
else:
    FAIL.append("articles.json fetch")

sm = get(f"https://najieip.com/sitemap.xml?cb={int(time.time())}")
print("live_sitemap_loc", sm.count("<loc>"))

print("FAILURES=", FAIL if FAIL else "NONE")
