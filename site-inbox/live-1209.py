#!/usr/bin/env python3
"""SiteOps 1209 线上终验：卡片 HIT / 页面 200 / feed / sitemap"""
import subprocess, re, json, time, sys

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def get(url, retries=3, max_time=60):
    for i in range(retries):
        p = subprocess.run(["curl", "-s", "-A", UA, "--max-time", str(max_time),
                            "-w", "\n__CODE__%{http_code}", url], capture_output=True, text=True)
        out = p.stdout
        if "__CODE__" in out:
            body, code = out.rsplit("\n__CODE__", 1)
            if code.strip() == "200" and len(body) > 500:
                return body, code.strip()
        time.sleep(4)
    return out, code.strip() if "__CODE__" in out else "000"

def head(url, retries=3):
    for i in range(retries):
        p = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}",
                            "-A", UA, "--max-time", "30", url], capture_output=True, text=True)
        if p.stdout.strip() == "200":
            return "200"
        time.sleep(4)
    return p.stdout.strip()

MILI = "20261209-mili-trademark-agency-verify-706"
NAJ = "20261209-najie-shanghai-data-product-ip-registration"
fails = []
cb = "?cb=%d" % int(time.time())

pages = ["https://najieip.com/mili/blog/%s.html" % MILI,
         "https://najieip.com/najie/blog/%s.html" % NAJ]
for u in pages + ["https://najieip.com/img/20261209-mili-trademark-agency-verify.png",
                  "https://najieip.com/img/20261209-shanghai-data-registration.png"]:
    c = head(u)
    ok = c == "200"
    if not ok: fails.append("HTTP %s %s" % (c, u))
    print("HEAD %s %s" % (c, u.rsplit("/", 1)[-1]))

# index cards live
for url, slug, label in [
    ("https://najieip.com/mili/blog/" + cb, MILI, "mili index"),
    ("https://najieip.com/najie/blog/" + cb, NAJ, "najie index"),
    ("https://najieip.com/blog/" + cb, MILI, "main index mili-slug"),
    ("https://najieip.com/blog/" + cb, NAJ, "main index najie-slug"),
]:
    b, c = get(url)
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug) + r'[^"]*"', b))
    ok = n >= 1
    if not ok: fails.append("CARD %s n=%d" % (label, n))
    print("CARD %-22s n=%d bytes=%d (%s)" % (label, n, len(b.encode()), c))

# feed
b, c = get("https://najieip.com/feed.xml" + cb, max_time=45)
for slug in (MILI, NAJ):
    ok = slug in b
    if not ok: fails.append("FEED missing %s" % slug)
    print("FEED %s %s" % ("HIT " if ok else "MISS", slug))

# sitemap
b, c = get("https://najieip.com/sitemap.xml" + cb, max_time=45)
locs = re.findall(r"<loc>(.*?)</loc>", b)
print("SITEMAP loc=%d bytes=%d" % (len(locs), len(b.encode())))
for slug in (MILI, NAJ):
    ok = any(slug in l for l in locs)
    if not ok: fails.append("SITEMAP missing %s" % slug)
    print("SITEMAP %s %s" % ("HIT " if ok else "MISS", slug))

# page six-item live on the two new
for u in pages:
    b, c = get(u + cb)
    h1 = len(re.findall(r"<h1[ >]", b)); ld = b.count("application/ld+json")
    og = "og:image" in b; stars = len(re.findall(r"(?<![0-9*])\*\*", re.sub(r"[0-9]\*{2,}[0-9.]*", "", b)))
    ok = h1 == 1 and ld >= 2 and og and stars == 0 and 'https://schema.org' in b
    if not ok: fails.append("SIX %s h1=%d ld=%d og=%s **=%d" % (u, h1, ld, og, stars))
    print("SIX %s h1=%d ld=%d og=%s schema=%s **=%d" % (u.rsplit("/",1)[-1], h1, ld, og, 'https://schema.org' in b, stars))

print("\nFAILURES:", fails if fails else "NONE")
