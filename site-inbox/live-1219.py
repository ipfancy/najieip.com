#!/usr/bin/env python3
"""2026-12-19 线上终验：EN/FR 页六项 + 索引卡 + 中文页 hreflang + sitemap + 封面"""
import json, re, subprocess, time

BASE = "https://najieip.com"
SLUG = "20261214-mili-exhibition-novelty"
BRAND = "mili"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
FAIL = []
N = 0


def get(url, retries=4):
    r = None
    for i in range(retries):
        r = subprocess.run(["curl", "-s", "-L", "--max-time", "60", "-A", UA, url],
                           capture_output=True, text=True)
        if r.stdout and len(r.stdout) > 500:
            return r.stdout
        time.sleep(5)
    return (r.stdout if r else "") or ""


def code(url, retries=3):
    out = ""
    for i in range(retries):
        r = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "30", "-A", UA, url],
                           capture_output=True, text=True)
        out = r.stdout.strip()
        if out == "200":
            return "200"
        time.sleep(4)
    return out


def chk(c, m):
    global N
    N += 1
    if not c:
        FAIL.append(m)


# Actions run status
try:
    runs = json.loads(subprocess.run(["curl", "-s", "--max-time", "30",
                                      "https://api.github.com/repos/ipfancy/najieip.com/actions/runs?per_page=4"],
                                     capture_output=True, text=True).stdout)
    for r in runs.get("workflow_runs", [])[:3]:
        print("[run]", r["head_sha"][:7], r["status"], r["conclusion"], r["created_at"])
except Exception as e:
    print("runs probe err", e)

for lang in ("en", "fr"):
    u = f"{BASE}/{lang}/blog/{SLUG}-{lang}.html"
    chk(code(u) == "200", f"{lang} HTTP")
    t = get(u + f"?cb={int(time.time())}")
    chk('og:image' in t, f"{lang} og:image")
    chk(t.count('application/ld+json') == 2, f"{lang} ld={t.count('application/ld+json')}")
    chk(t.count('https://schema.org') == 2, f"{lang} schema.org")
    no_lb = re.sub(r'<div class="lang-bar">.*?</div>', '', t, flags=re.S)
    chk(len(re.findall(r"[\u4e00-\u9fff]", no_lb)) == 0, f"{lang} CJK leak")
    chk(len(t) > 12000, f"{lang} body size {len(t)}")
    print(f"[{lang}] bytes={len(t)}")

for lang in ("en", "fr"):
    t = get(f"{BASE}/{lang}/blog/?cb={int(time.time())}")
    chk(f"{SLUG}-{lang}.html" in t, f"{lang} index card missing")
    print(f"[{lang} index] bytes={len(t)} card={t.count(SLUG + '-' + lang)}")

zh = get(f"{BASE}/{BRAND}/blog/{SLUG}.html?cb={int(time.time())}")
vals = re.findall(r'hreflang="([^"]+)"', zh)
chk(sorted(vals) == sorted(["zh-CN", "en", "fr", "x-default"]), f"zh hreflang {vals}")
print("[zh] hreflang", vals, "bytes", len(zh))

sm = get(f"{BASE}/sitemap.xml?cb={int(time.time())}")
locs = sm.count("<loc>")
chk(locs >= 501, f"sitemap loc {locs}")
for u in (f"{BASE}/en/blog/{SLUG}-en.html", f"{BASE}/fr/blog/{SLUG}-fr.html"):
    chk(u in sm, f"sitemap missing {u[20:]}")
print("[sitemap] loc", locs)

chk(code(f"{BASE}/img/{SLUG}.png") == "200", "cover png")

print(f"CHECKS={N} FAILURES={len(FAIL)}")
for f in FAIL:
    print("FAIL:", f)
