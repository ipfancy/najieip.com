#!/usr/bin/env python3
import os, re, json, subprocess
REPO = os.path.expanduser("~/wiki/najieip-verify")
pages = ["najie/blog/20261225-najie-cnipa-706-cleanup.html",
         "mili/blog/20261224-mili-employee-loan-5000w.html",
         "mili/blog/20261223-mili-trademark-rules-pending.html"]
print("=== six-item page check ===")
for p in pages:
    fp = os.path.join(REPO, p)
    t = open(fp).read()
    h1 = t.count("<h1")
    ld = t.count("application/ld+json")
    ogimg = "og:image" in t
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ""
    ttl = re.search(r"<title>(.*?)</title>", t, re.S)
    ttl = ttl.group(1) if ttl else ""
    dup = desc.strip()[:20] in ttl and len(desc) < 80
    stars = len(re.findall(r"[0-9*]\*{2}[0-9.]*", t))
    rawstars = t.count("**") - stars
    baretable = len(re.findall(r"<p>\s*\|", t))
    print(f"{p}\n  bytes={os.path.getsize(fp)} h1={h1} ld={ld} ogimg={ogimg} desc_len={len(desc)} desc_dups_title={dup} rawstars={rawstars} baretable={baretable}")

print("\n=== articles.json guard ===")
r = subprocess.run(["python3", os.path.join(REPO, "site-inbox/guard-0918-articles-json.py"), "--check"], capture_output=True, text=True)
print((r.stdout or r.stderr)[-1500:])

print("\n=== articles.json / sitemap / feed presence (today slug 706) ===")
slug = "20261225-najie-cnipa-706-cleanup"
aj = json.load(open(os.path.join(REPO, "articles.json")))
items = aj if isinstance(aj, list) else aj.get("articles", [])
print("articles.json entries:", len(items), "today_in_aj:", any(slug in json.dumps(x) for x in items))
print("top6:", [x.get("url") for x in items[:6]])
sm = open(os.path.join(REPO, "sitemap.xml")).read()
print("sitemap has today:", slug in sm, "loc count:", sm.count("<loc>"))
for f in ["feed.xml", "mili/feed.xml", "najie/feed.xml"]:
    fp = os.path.join(REPO, f)
    if os.path.exists(fp):
        tt = open(fp).read()
        print(f, "has today:", slug in tt)
    else:
        print(f, "MISSING")
