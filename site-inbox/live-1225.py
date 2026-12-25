#!/usr/bin/env python3
import os, subprocess, re, json
REPO = os.path.expanduser("~/wiki/najieip-verify")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
def fetch(url, tries=3):
    for i in range(tries):
        r = subprocess.run(["curl", "-s", "--max-time", "60", "-A", UA, "-w", "\n%{http_code}", url], capture_output=True)
        out = r.stdout.decode("utf-8", "replace")
        if "\n" in out:
            body, code = out.rsplit("\n", 1)
            if code.strip() == "200":
                return body, 200
    return "", code.strip() if 'code' in dir() else "000"

fails = []
slug = "20261225-najie-cnipa-706-cleanup"
local = open(os.path.join(REPO, "najie/blog", slug + ".html")).read()
body, code = fetch(f"https://najieip.com/najie/blog/{slug}.html?cb={os.getpid()}")
print(f"article live code={code} bytes={len(body.encode())} local_bytes={len(local.encode())}")
if code != 200: fails.append("article not 200")
for probe in ["og:image", "application/ld+json", "<h1"]:
    if probe not in body: fails.append(f"article missing {probe}")
if len(body.encode()) < len(local.encode()) - 400:
    fails.append(f"article live shorter ({len(body.encode())})")

mi, c1 = fetch("https://najieip.com/blog/?cb=1")
print(f"main index code={c1} cards_hit={len(re.findall(r'<h[23][^>]*><a href=\"[^\"]*' + slug, mi))}")
if slug not in mi: fails.append("main index missing card")
ni, c2 = fetch("https://najieip.com/najie/blog/?cb=1")
print(f"najie index code={c2} bytes={len(ni.encode())} hit={slug in ni}")
if slug not in ni: fails.append("najie index missing card")

# og:image asset
m = re.search(r'og:image" content="([^"]+)"', local)
if m:
    img = m.group(1)
    r = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "40", "-A", UA, img], capture_output=True, text=True)
    print("og:image:", img, r.stdout.strip())
    if r.stdout.strip() != "200": fails.append("og:image not 200")

aj, c3 = fetch("https://najieip.com/articles.json?cb=1")
try:
    d = json.loads(aj); items = d if isinstance(d, list) else d.get("articles", [])
    print("live articles.json entries:", len(items))
except Exception as e:
    print("articles.json parse err", e); fails.append("articles.json")

print("FAILURES:", fails if fails else "NONE")
