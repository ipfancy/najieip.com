import re, os, json, subprocess, datetime
REPO = "/Users/ziganghe/wiki/najieip-verify"

def rd(p):
    return open(p, encoding="utf-8").read()

files = [
    "najie/blog/20261207-mili-trademark-malicious-application-penalty.html",
    "najie/blog/20261207-najie-antitrust-damages-burden.html",
]
main = rd(os.path.join(REPO, "blog/index.html"))
najie_idx = rd(os.path.join(REPO, "najie/blog/index.html"))
mili_idx = rd(os.path.join(REPO, "mili/blog/index.html"))

six_keys = ["h1", "ld", "ogimg", "descdup", "stars", "rawtable"]
report = {}
for f in files:
    p = os.path.join(REPO, f)
    exists = os.path.exists(p)
    d = {"exists": exists, "size": os.path.getsize(p) if exists else 0}
    if exists:
        t = rd(p)
        d["h1"] = len(re.findall(r"<h1[\s>]", t))
        d["ld"] = t.count("application/ld+json")
        d["ldtypes"] = re.findall(r'"@type":\s*"([^"]+)"', t)
        d["ogimg"] = "og:image" in t
        m = re.search(r'<meta name="description" content="([^"]*)"', t)
        h1m = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
        desc = m.group(1) if m else ""
        h1txt = re.sub(r"<[^>]+>", "", h1m.group(1)).strip() if h1m else ""
        d["desc_len"] = len(desc)
        d["descdup"] = desc.strip() == h1txt or desc.strip() == d.get("title", "")
        body = t[t.find("<body"):]
        body_noscript = re.sub(r"<script.*?</script>", " ", body, flags=re.S)
        body_noscript = re.sub(r"[0-9]\*{2,}[0-9.]*", "", body_noscript)
        d["stars"] = body_noscript.count("**")
        d["rawtable"] = len(re.findall(r"<p>\s*\|", body))
        d["style"] = ("<style>" in t) or ("/style.css" in t)
        d["h2"] = len(re.findall(r"<h2[\s>]", t))
        d["canon"] = (re.search(r'rel="canonical" href="([^"]+)"', t) or [None, ""])[1] if re.search(r'rel="canonical" href="([^"]+)"', t) else ""
    slug = os.path.basename(f)[:-5]
    d["slug"] = slug
    d["brand_card"] = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), najie_idx))
    d["mili_card"] = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), mili_idx))
    d["main_card"] = len(re.findall(r'<h2[^>]*><a href="[^"]*' + re.escape(slug), main))
    report[f] = d

# articles.json
aj = json.loads(rd(os.path.join(REPO, "articles.json")))
arts = aj if isinstance(aj, list) else aj["articles"]
top6 = arts[:6]
top6_ok = []
for a in top6:
    u = a.get("url", "")
    fp = os.path.join(REPO, u.lstrip("/"))
    top6_ok.append((u, os.path.exists(fp)))
report["_articles_json"] = {"total": len(arts), "top6": top6_ok}
for f, d in report.items():
    print(f, json.dumps(d, ensure_ascii=False))
