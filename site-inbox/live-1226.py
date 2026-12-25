#!/usr/bin/env python3
"""2026-12-26 线上终验：EN/FR 页 + 索引卡 + 中文页 hreflang + sitemap + 封面 + 核心页"""
import json, re, subprocess, time, os

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120 Safari/537.36"
REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261221-mili-ip-enforcement-supervision-three-cards"
BASE = "https://najieip.com"
CH = []
FAILS = []


def ok(name, cond, extra=""):
    CH.append(name)
    if not cond:
        FAILS.append(f"{name} {extra}")
    print(("PASS " if cond else "FAIL ") + name + (f" [{extra}]" if extra else ""))


def fetch(url, tries=4, binary=False):
    for i in range(tries):
        cmd = ["curl", "-s", "-L", "--max-time", "60", "-A", UA, "-o", "/dev/null" if binary else "-",
               "-w", "%{http_code}"]
        cmd.insert(2, url)
        r = subprocess.run(cmd, capture_output=True, text=True)
        code = r.stdout[-3:] if binary else None
        break_flag = False
        if i == 0:
            first = (r.stdout, r.returncode)
        returncode = r.returncode
        if binary:
            code = r.stdout.strip()[-3:]
            if code == "200":
                return code, ""
        else:
            code = r.stdout[-3:]
            if code == "200" and len(r.stdout) > 200:
                return code, r.stdout
        time.sleep(4)
    return (code if 'code' in dir() else "000"), ("" if binary else r.stdout)


def get(url, tries=4):
    for i in range(tries):
        r = subprocess.run(["curl", "-s", "-L", "--max-time", "60", "-A", UA, url],
                           capture_output=True, text=True)
        if r.returncode == 0 and len(r.stdout) > 200:
            return r.stdout
        time.sleep(4)
    return ""


def status(url, tries=4):
    for i in range(tries):
        r = subprocess.run(["curl", "-s", "-I", "-L", "--max-time", "60", "-A", UA,
                            "-o", "/dev/null", "-w", "%{http_code}", url],
                           capture_output=True, text=True)
        if r.stdout.strip() == "200":
            return "200"
        time.sleep(4)
    return r.stdout.strip() or "000"


for lang in ("en", "fr"):
    url = f"{BASE}/{lang}/blog/{SLUG}-{lang}.html"
    t = get(url)
    ok(f"{lang} page 200", len(t) > 5000, f"{len(t)} chars")
    ok(f"{lang} h1==1", t.count("<h1") == 1)
    ok(f"{lang} ld==2", t.count("application/ld+json") == 2)
    ok(f"{lang} schema.org==2", t.count("https://schema.org") == 2)
    ok(f"{lang} og:image", f'property="og:image" content="{BASE}/img/{SLUG}.png"' in t)
    ok(f"{lang} h2==5", t.count("<h2") == 5, str(t.count("<h2")))
    ok(f"{lang} table==1", t.count("<table") == 1)
    nb = re.sub(r'<div class="lang-bar">.*?</div>', "", t, flags=re.S)
    ok(f"{lang} CJK==0", len(re.findall(r"[\u4e00-\u9fff]", nb)) == 0)
    ok(f"{lang} canonical", f'rel="canonical" href="{url}"' in t)
    loc = open(os.path.join(REPO, f"{lang}/blog/{SLUG}-{lang}.html"), encoding="utf-8").read()
    ok(f"{lang} live==local", t == loc, f"live {len(t)}B vs local {len(loc)}B")

zh = get(f"{BASE}/mili/blog/{SLUG}.html")
ok("zh page 200", len(zh) > 5000, f"{len(zh)} chars")
ok("zh hreflang 4", sorted(set(re.findall(r'hreflang="([^"]+)"', zh))) == sorted(["zh-CN", "en", "fr", "x-default"]))
ok("zh canonical", f'rel="canonical" href="{BASE}/mili/blog/{SLUG}.html"' in zh)

for lang in ("en", "fr"):
    idx = get(f"{BASE}/{lang}/blog/")
    ok(f"{lang} index 200", len(idx) > 5000, f"{len(idx)} chars")
    ok(f"{lang} index card HIT", f"{SLUG}-{lang}.html" in idx)
    ok(f"{lang} index cards 34", idx.count('class="article-card"') == 34, str(idx.count('class="article-card"')))

sm = get(f"{BASE}/sitemap.xml")
ok("sitemap 200", len(sm) > 5000)
ok("sitemap loc 516", sm.count("<loc>") == 516, str(sm.count("<loc>")))
ok("sitemap has en", f"{BASE}/en/blog/{SLUG}-en.html" in sm)
ok("sitemap has fr", f"{BASE}/fr/blog/{SLUG}-fr.html" in sm)

ok("img 200", status(f"{BASE}/img/{SLUG}.png") == "200")
for p in ("/", "/mili/", "/najie/", "/en/", "/fr/", "/blog/", "/mili/blog/"):
    ok(f"core {p} 200", status(BASE + p) == "200")

print(f"CHECKS={len(CH)} FAILURES={len(FAILS)}")
for f in FAILS:
    print("  !", f)
