#!/usr/bin/env python3
"""线上终验 2026-12-29"""
import json, re, subprocess, sys, time

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
SLUG = "20261229-mili-trademark-pledge-online"
URL = f"https://najieip.com/mili/blog/{SLUG}.html"
fails = []


def get(url, tries=3, text=True):
    for i in range(tries):
        cb = f"{url}{'&' if '?' in url else '?'}cb={int(time.time()*1000)}"
        cmd = ["curl", "-s", "--max-time", "60", "-A", UA, "-w", "\n__CODE__%{http_code}", cb]
        r = subprocess.run(cmd, capture_output=True, text=True)
        body = r.stdout
        code = body.rsplit("__CODE__", 1)[-1].strip() if "__CODE__" in body else "000"
        body = body.rsplit("\n__CODE__", 1)[0]
        if code == "200":
            return body, code
        time.sleep(8)
    return body, code


def chk(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(extra)) if extra else ""))
    if not cond:
        fails.append(name)


b, code = get(URL)
chk("article 200", code == "200", f"bytes={len(b)}")
chk("h1==1", b.count("<h1") == 1, b.count("<h1"))
chk("ld>=2", b.count("application/ld+json") >= 2, b.count("application/ld+json"))
chk("og:image", "og:image" in b)
chk("schema.org x2", b.count("https://schema.org") >= 2)
chk("no **", b.count("**") == 0)
chk("slug in url", SLUG in b)

# 封面
r = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "40", "-A", UA,
                    f"https://najieip.com/img/{SLUG}.png"], capture_output=True, text=True)
chk("cover 200", r.stdout.strip() == "200", r.stdout.strip())

# 索引卡 HIT
for name, u in (("mili index", "https://najieip.com/mili/blog/"),
                ("main index", "https://najieip.com/blog/")):
    t, c = get(u)
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(SLUG), t))
    chk(f"{name} card", n == 1, f"count={n} code={c} bytes={len(t)}")

# articles.json
aj, c = get("https://najieip.com/articles.json")
try:
    d = json.loads(aj)
    arr = d if isinstance(d, list) else d["articles"]
    chk("live articles.json has entry", any(SLUG in json.dumps(x, ensure_ascii=False) for x in arr),
        f"total={len(arr)}")
    chk("live top1 == new", arr[0].get("url", "").endswith(SLUG), arr[0].get("url"))
except Exception as e:
    chk("live articles.json parse", False, e)

# sitemap
sm, c = get("https://najieip.com/sitemap.xml")
chk("sitemap has slug", SLUG in sm, f"loc={sm.count('<loc>')}")

print("FAILURES=" + ("NONE" if not fails else ",".join(fails)))
