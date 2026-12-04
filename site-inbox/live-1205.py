#!/usr/bin/env python3
"""2026-12-05 线上终验：EN/FR/zh 页 + 索引卡 + sitemap + 封面（重试取终态）"""
import re, subprocess, time, sys

BASE = "https://najieip.com"
SLUG = "20261128-mili-tcm-folk-prescription"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
F = []


def chk(c, m):
    print(("PASS " if c else "FAIL ") + m)
    if not c:
        F.append(m)


def get(path, tries=4):
    for i in range(tries):
        u = f"{BASE}{path}{'&' if '?' in path else '?'}cb={int(time.time())}{i}"
        p = subprocess.run(["curl", "-s", "-A", UA, "--max-time", "60", u], capture_output=True, text=True)
        if p.returncode == 0 and len(p.stdout) > 500:
            return p.stdout
        time.sleep(8)
    return ""


for lang in ("en", "fr"):
    path = f"/{lang}/blog/{SLUG}-{lang}.html"
    t = get(path)
    chk(bool(t), f"{lang} page reachable ({len(t)}B)")
    if not t:
        continue
    chk(t.count("<h1") == 1, f"{lang} h1==1")
    lds = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
    chk(len(lds) == 2, f"{lang} ld+json==2 ({len(lds)})")
    chk('og:image' in t and 'twitter:image' in t, f"{lang} og/twitter image")
    body_only = re.sub(r'<div class="lang-bar">.*?</div>', "", t, flags=re.S)
    chk(len(re.findall(r"[\u4e00-\u9fff]", body_only)) == 0, f"{lang} zero CJK outside lang-bar")
    chk(len(re.findall(r'hreflang="([^"]+)"', t)) == 4, f"{lang} hreflang 4")
    idx = get(f"/{lang}/blog/")
    chk(f"{SLUG}-{lang}.html" in idx, f"{lang} index card HIT (index {len(idx)}B)")

zh = get(f"/mili/blog/{SLUG}.html")
chk(bool(zh), f"zh page reachable ({len(zh)}B)")
chk(len(re.findall(r'hreflang="([^"]+)"', zh)) == 4, "zh hreflang 4")

sm = get("/sitemap.xml")
chk(f"{BASE}/en/blog/{SLUG}-en.html" in sm and f"{BASE}/fr/blog/{SLUG}-fr.html" in sm, "sitemap has both locs")
chk(sm.count("<loc>") == 463, f"sitemap loc==463 (got {sm.count('<loc>')})")

img = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA, "--max-time", "30",
                      f"{BASE}/img/20261128-tcm-folk-prescription.png"], capture_output=True, text=True).stdout
if img != "200":
    for _ in range(3):
        time.sleep(8)
        img = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA, "--max-time", "30",
                              f"{BASE}/img/20261128-tcm-folk-prescription.png"], capture_output=True, text=True).stdout
        if img == "200":
            break
chk(img == "200", f"cover img 200 (got {img})")

for p in ("/", "/mili/", "/najie/", "/blog/", "/mili/blog/"):
    code = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA, "--max-time", "40",
                           f"{BASE}{p}?cb={int(time.time())}"], capture_output=True, text=True).stdout
    if code != "200":
        for _ in range(2):
            time.sleep(4)
            code = subprocess.run(["curl", "-s", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA, "--max-time", "40",
                                   f"{BASE}{p}?cb={int(time.time())}"], capture_output=True, text=True).stdout
            if code == "200":
                break
    chk(code == "200", f"core {p} = {code}")

print("\nFAILURES:", F if F else "NONE")
