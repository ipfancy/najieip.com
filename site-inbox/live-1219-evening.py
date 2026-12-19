#!/usr/bin/env python3
# 线上终验（12-19 夜班）
import subprocess, os, re, time, json

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
CD = os.path.expanduser("~/wiki/najieip-verify")
os.chdir(CD)
F = "mili/blog/20261219-mili-fabricated-patent-applicant-penalty.html"
fails = []

def curl(url, extra=None, binary=False):
    cmd = ["curl", "-s", "--max-time", "60", "-A", UA, url]
    if binary: cmd += ["-o", "/dev/null", "-w", "%{http_code}"]
    else: cmd += ["-w", "\n__CODE__%{http_code}"]
    r = subprocess.run(cmd, capture_output=True, text=True)
    if binary:
        return r.stdout.strip()
    out = r.stdout
    if "__CODE__" in out:
        body, code = out.rsplit("\n__CODE__", 1)
        return code.strip(), body
    return "000", ""

cb = str(int(time.time()))
local = open(F, "rb").read()
for attempt in range(4):
    code, body = curl(f"https://najieip.com/{F}?cb={cb}{attempt}")
    if code == "200" and "og:image" in body and "<hr>" in body and "&gt;" not in body:
        break
    time.sleep(20)
print("ARTICLE", code, "len_chars", len(body), "local_bytes", len(local))
print("  has_hr", "<hr>" in body, "| plain_gt", "&gt;" in body, "| ld", body.count("application/ld+json"),
      "| h1", len(re.findall(r"<h1[ >]", body)), "| og:image", 'property="og:image"' in body)
if code != "200": fails.append("article code " + code)
if "<hr>" not in body: fails.append("hr missing live")
if "&gt;" in body: fails.append("gt leaked live")
if len(body) < 10000: fails.append("article len short")

for path, key in [("mili/blog/index.html", "20261219-mili-fabricated"),
                  ("blog/index.html", "20261219-mili-fabricated"),
                  ("feed.xml", "20261219-mili-fabricated"),
                  ("sitemap.xml", "20261219-mili-fabricated"),
                  ("img/20261219-mili-fabricated-patent-applicant-penalty.png", None)]:
    if path.endswith(".png"):
        c = curl(f"https://najieip.com/{path}?cb={cb}", binary=True)
        print("IMG", c, path)
        if c != "200": fails.append("img " + c)
        continue
    c, b = curl(f"https://najieip.com/{path}?cb={cb}")
    hit = key in b
    print(f"{path} code={c} hit={hit} bytes={len(b.encode())}")
    if c != "200" or not hit: fails.append(f"{path} c={c} hit={hit}")

c, b = curl(f"https://najieip.com/articles.json?cb={cb}")
aj = json.loads(b); aj = aj if isinstance(aj, list) else aj.get("articles", [])
print("articles.json live count", len(aj), "top1", aj[0].get("url") if aj else None)
if not aj or "20261219-mili-fabricated" not in aj[0].get("url", ""): fails.append("articles.json top1")

print("FAILURES:", fails if fails else "NONE")
