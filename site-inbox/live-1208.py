#!/usr/bin/env python3
# 2026-12-08 夜班 线上终验
import re, json, subprocess, time
S07 = "20261207-mili-patent-legitimate-source-defense"
S08 = "20261208-mili-corporate-veil-piercing"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
fails = []

def curl(url, out=None, tries=4, wait=12):
    for k in range(tries):
        cmd = ["curl", "-s", "-A", UA, "--max-time", "45"]
        if out: cmd += ["-o", out, "-w", "%{http_code}"]
        cmd.append(url + ("&" if "?" in url else "?") + "cb=%d" % int(time.time()))
        r = subprocess.run(cmd, capture_output=True)
        code = r.stdout.decode().strip() if out else str(len(r.stdout))
        if out and code == "200": return code, ""
        if not out and len(r.stdout) > 500: return "200", r.stdout.decode("utf-8", "ignore")
        time.sleep(wait)
    return code, ("" if out else r.stdout.decode("utf-8", "ignore"))

# 1 文章页
code, t = curl("https://najieip.com/mili/blog/" + S07 + ".html")
ld = len(re.findall(r"application/ld\+json", t)); h1 = len(re.findall(r"<h1[\s>]", t))
print("page", code, len(t.encode()), "ld", ld, "h1", h1, "ogimg", "og:image" in t, "stars", t.count("**"))
if not (code == "200" and ld == 2 and h1 == 1 and "og:image" in t and t.count("**") == 0): fails.append("page")

# 2 封面
code, _ = curl("https://najieip.com/img/" + S07 + ".png", out="/dev/null")
print("cover", code)
if code != "200": fails.append("cover")

# 3 索引卡
for p, sl in (("mili/blog/", S07), ("blog/", S07), ("blog/", S08)):
    code, t = curl("https://najieip.com/" + p)
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(sl), t))
    print("idx", p, sl[:18], code, "card", n, "len", len(t.encode()))
    if n != 1: fails.append("idx card " + p + sl)

# 4 articles.json
code, t = curl("https://najieip.com/articles.json")
try:
    d = json.loads(t); lst = d if isinstance(d, list) else d["articles"]
    print("articles.json", code, "n", len(lst), "top2", [a["url"] for a in lst[:2]])
    if lst[0]["url"].find(S08) < 0 or lst[1]["url"].find(S07) < 0: fails.append("aj order")
except Exception as e:
    fails.append("aj parse " + str(e)); print("aj err", e)

# 5 sitemap / feed
code, t = curl("https://najieip.com/sitemap.xml")
print("sitemap", code, "loc", t.count("<loc>"), "hasS07", S07 in t)
if S07 not in t: fails.append("sitemap")
code, t = curl("https://najieip.com/feed.xml")
print("feed", code, "hasS07", S07 in t)
if S07 not in t: fails.append("feed")

print("FAILS:", fails if fails else "NONE")
