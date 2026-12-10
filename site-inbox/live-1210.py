#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""2026-12-10 夜班线上终验（轮询 Actions run + 直连 najieip.com）"""
import json, re, subprocess, time, sys, os

REPO = os.path.expanduser("~/wiki/najieip-verify")
SHA = subprocess.run(["git", "-C", REPO, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()[:7]
BASE = "https://najieip.com"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
SLUG = "20261210-mili-trademark-nonuse-ex-officio"

def curl(url, tries=3, binary=False):
    for i in range(tries):
        cmd = ["curl", "-s", "-A", UA, "--max-time", "60", "-w", "\n__CODE__%{http_code}__SIZE__%{size_download}"]
        if binary:
            cmd.insert(1, "-o"); cmd.insert(2, "/dev/null")
        cmd.append(url)
        r = subprocess.run(cmd, capture_output=True, text=True, errors="replace")
        out = r.stdout
        m = re.search(r"__CODE__(\d+)__SIZE__(\d+)", out or "")
        if m and m.group(1) == "200":
            return out[:m.start()], 200, int(m.group(2))
        time.sleep(8)
    return "", int(m.group(1)) if m else 0, 0

# 1) Actions run
run_ok = None
for _ in range(18):
    api = subprocess.run(["curl", "-s", "--max-time", "30",
                          "https://api.github.com/repos/ipfancy/najieip.com/actions/runs?per_page=5"],
                         capture_output=True, text=True, errors="replace").stdout
    try:
        d = json.loads(api)
        for w in d.get("workflow_runs", []):
            if w.get("head_sha", "").startswith(SHA):
                run_ok = (w.get("status"), w.get("conclusion"))
                break
    except Exception:
        pass
    if run_ok and run_ok[0] == "completed":
        break
    time.sleep(20)
print("ACTIONS", SHA, run_ok)

time.sleep(40)
F = []

# 2) 文章页
body, code, size = curl(f"{BASE}/najie/blog/{SLUG}.html?cb={int(time.time())}")
if code != 200:
    F.append(f"page HTTP {code}")
h1 = len(re.findall(r"<h1[ >]", body))
ld = len(re.findall(r"application/ld\+json", body))
ogimg = "og:image" in body
stars = len(re.findall(r"(?<![0-9*])\*\*", body))
schema = body.count("https://schema.org")
print(f"PAGE code={code} chars={len(body)} h1={h1} ld={ld} schema={schema} ogimg={ogimg} stars={stars}")
for cond, msg in [(h1 == 1, f"h1={h1}"), (ld == 2, f"ld={ld}"), (ogimg, "no og:image"),
                  (schema == 2, f"schema={schema}"), (stars == 0, f"stars={stars}"),
                  ('"@context"' in body, "no context")]:
    if not cond:
        F.append(msg)
if "三年没用的商标" not in body:
    F.append("正文标题缺失")

# 3) 封面图
_, ic, isz = curl(f"{BASE}/img/{SLUG}.png", binary=True)
print("IMG code=", ic, "size=", isz)
if ic != 200:
    F.append(f"img {ic}")

# 4) 双索引卡
for label, url in [("najie/blog/", f"{BASE}/najie/blog/?cb={int(time.time())}"),
                   ("blog/", f"{BASE}/blog/?cb={int(time.time())}")]:
    t, c, s = curl(url)
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + SLUG, t))
    print(f"INDEX {label} code={c} bytes={s} card={n}")
    if c != 200 or n < 1:
        F.append(f"index {label} card={n} code={c}")

# 5) articles.json
aj, c, s = curl(f"{BASE}/articles.json?cb={int(time.time())}")
tot = -1
try:
    d = json.loads(aj)
    items = d if isinstance(d, list) else d.get("articles", [])
    tot = len(items)
    top6 = [it.get("url") for it in items[:6]]
    print("ARTICLES.JSON total=", tot)
    print("  top1=", top1 if False else (top6[0] if top6 else None))
except Exception as e:
    F.append("articles.json parse: " + str(e)[:60])
if tot != 310:
    F.append(f"articles.json total={tot} (expect 310)")

# 6) sitemap 含该文
sm, c, s = curl(f"{BASE}/sitemap.xml?cb={int(time.time())}")
n = sm.count("20261210-mili-trademark-nonuse-ex-officio")
print("SITEMAP code=", c, "hit=", n)
if n < 1:
    F.append("sitemap missing slug")

print("FAILURES=", F if F else "NONE")
