#!/usr/bin/env python3
"""12-20 夜班线上终验（轮询 Pages 传播）"""
import subprocess, re, time, sys

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
BASE = "https://najieip.com"

def curl(url, head=False):
    cmd = ["curl", "-s", "-A", UA, "--max-time", "60"]
    if head:
        cmd += ["-I", "-o", "/dev/null", "-w", "%{http_code}"]
    cmd += [url]
    r = subprocess.run(cmd, capture_output=True, text=True)
    return r.stdout

pages = {
    "/najie/blog/20261220-najie-shuzi-fenshen-jizhu.html": ("og:image", "twitter:image"),
    "/najie/blog/20261216-najie-sep-licensing-guideline.html": ("og:image",),
    "/najie/blog/20261216-najie-trademark-system-filing-forms.html": ("og:image",),
    "/mili/blog/20261220-mili-parameter-patent-97-invalid-overturned.html": ("og:image",),
}
slugs = ["20261220-najie-shuzi-fenshen-jizhu", "20261216-najie-sep-licensing-guideline", "20261216-najie-trademark-system-filing-forms"]

deadline = time.time() + 300
ok = False
while time.time() < deadline:
    fails = []
    for p, probes in pages.items():
        body = curl(f"{BASE}{p}?cb={int(time.time())}")
        if not body.startswith("<!DOCTYPE") and "<html" not in body:
            hb = curl(f"{BASE}{p}", head=True)
            fails.append(f"{p} status={hb} len={len(body)}")
            continue
        for pr in probes:
            if pr not in body:
                fails.append(f"{p} missing {pr}")
    idx = curl(f"{BASE}/blog/?cb={int(time.time())}")
    for s in slugs:
        n = len(re.findall(r'<h2><a href="[^"]*' + re.escape(s), idx))
        if n != 1:
            fails.append(f"main index {s} cards={n} (idx_len={len(idx)})")
    img = curl(f"{BASE}/img/20261220-najie-shuzi-fenshen-jizhu.png", head=True)
    if img != "200":
        fails.append(f"cover status={img}")
    if not fails:
        ok = True
        break
    print("WAIT", fails)
    time.sleep(30)

print("PAGES_STATUS", {p: curl(f"{BASE}{p}", head=True) for p in pages})
print("COVER", curl(f"{BASE}/img/20261220-najie-shuzi-fenshen-jizhu.png", head=True))
print("MAIN_INDEX_LEN", len(curl(f"{BASE}/blog/")))
print("LIVE_RESULT", "PASS" if ok else "FAIL")
