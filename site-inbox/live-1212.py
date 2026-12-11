#!/usr/bin/env python3
"""2026-12-12 线上终验：EN/FR 页六项 + 索引卡 + 中文页 hreflang + sitemap + 封面"""
import json, re, subprocess, time

BASE = "https://najieip.com"
SLUG = "20261202-mili-tcm-investigation-ban"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
FAIL = []
N = 0


def get(url, retries=3):
    for i in range(retries):
        r = subprocess.run(["curl", "-s", "-L", "--max-time", "60", "-A", UA, url],
                           capture_output=True, text=True)
        if r.stdout and len(r.stdout) > 500:
            return r.stdout
        time.sleep(4)
    return r.stdout or ""


def code(url):
    for i in range(3):
        r = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "30", "-A", UA, url],
                           capture_output=True, text=True)
        if r.stdout.strip() == "200":
            return "200"
        time.sleep(4)
    return r.stdout.strip()


def chk(c, m):
    global N
    N += 1
    if not c:
        FAIL.append(m)


for lang in ("en", "fr"):
    u = f"{BASE}/{lang}/blog/{SLUG}-{lang}.html"
    chk(code(u) == "200", f"{lang} HTTP")
    t = get(u)
    chk('og:image' in t, f"{lang} og:image")
    chk(t.count('application/ld+json') == 2, f"{lang} ld={t.count('application/ld+json')}")
    chk(t.count('https://schema.org') == 2, f"{lang} schema.org")
    no_lb = re.sub(r'<div class="lang-bar">.*?</div>', '', t, flags=re.S)
    chk(len(re.findall(r"[\u4e00-\u9fff]", no_lb)) == 0, f"{lang} CJK leak")
    chk(len(t) > 14000, f"{lang} body size {len(t)}")
    print(f"[{lang}] bytes={len(t)}")

# 索引卡
for lang in ("en", "fr"):
    t = get(f"{BASE}/{lang}/blog/?cb={int(time.time())}")
    chk(f"{SLUG}-{lang}.html" in t, f"{lang} index card missing")
    print(f"[{lang} index] bytes={len(t)} card={t.count(SLUG + '-' + lang)}")

# 中文页 hreflang
zh = get(f"{BASE}/najie/blog/{SLUG}.html?cb={int(time.time())}")
vals = re.findall(r'hreflang="([^"]+)"', zh)
chk(sorted(vals) == sorted(["zh-CN", "en", "fr", "x-default"]), f"zh hreflang {vals}")
print("[zh] hreflang", vals, "bytes", len(zh))

# sitemap
sm = get(f"{BASE}/sitemap.xml?cb={int(time.time())}")
locs = sm.count("<loc>")
chk(locs >= 486, f"sitemap loc {locs}")
for u in (f"{BASE}/en/blog/{SLUG}-en.html", f"{BASE}/fr/blog/{SLUG}-fr.html"):
    chk(u in sm, f"sitemap missing {u[20:]}")
print("[sitemap] loc", locs)

# 封面
chk(code(f"{BASE}/img/{SLUG}.png") == "200", "cover png")

print(f"CHECKS={N} FAILURES={len(FAIL)}")
for f in FAIL:
    print("FAIL:", f)
