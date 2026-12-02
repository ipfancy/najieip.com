import re, os, json, hashlib
REPO = "/Users/ziganghe/wiki/najieip-verify"
slugs = {
    "20261130-mili-layoff-recording-evidence": "mili",
    "20261201-najie-dynamic-mark-filing": "najie",
    "20261202-mili-tcm-investigation-ban": "najie",
}
IDX = {
    "mili": os.path.join(REPO, "mili/blog/index.html"),
    "najie": os.path.join(REPO, "najie/blog/index.html"),
    "main": os.path.join(REPO, "blog/index.html"),
}
def cards(path, slug):
    t = open(path, encoding="utf-8").read()
    return len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))

for slug, brand in slugs.items():
    print("==", slug, "brand_dir=", brand)
    p = os.path.join(REPO, brand, "blog", slug + ".html")
    print(" exists:", os.path.exists(p), os.path.getsize(p) if os.path.exists(p) else 0)
    t = open(p, encoding="utf-8").read()
    body = t[t.find("<body"):]
    h1 = len(re.findall(r"<h1", t))
    ld = len(re.findall(r'application/ld\+json', t))
    ogimg = 'og:image' in t
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ""
    title_m = re.search(r"<title>(.*?)</title>", t, re.S)
    title = title_m.group(1) if title_m else ""
    stars = len(re.findall(r"\*\*", body))
    rawtable = len(re.findall(r"<p>\s*\|", body))
    canon = re.search(r'rel="canonical" href="([^"]*)"', t)
    schema = t.count("https://schema.org")
    print(f" h1={h1} ld={ld} ogimg={ogimg} og:site_name={'og:site_name' in t} tw={t.count('twitter:')} desc_len={len(desc)} desc_dup={desc[:25]==title[:25]} stars={stars} rawtable={rawtable} schema.org={schema}")
    print(" canonical:", canon.group(1) if canon else None)
    print(" cards: mili=%d najie=%d main=%d" % (cards(IDX['mili'], slug), cards(IDX['najie'], slug), cards(IDX['main'], slug)))
    # md containment
    md_path = "/Users/ziganghe/wiki/digital-employees/articles/" + slug.split("-",1)[1] + ".md"
