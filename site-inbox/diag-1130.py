import os, re, json, subprocess

REPO = os.path.expanduser("~/wiki/najieip-verify")
files = [
    "mili/blog/20261130-mili-layoff-recording-evidence.html",
    "najie/blog/20261129-najie-refurbished-bag-trademark-exhaustion.html",
    "mili/blog/20261128-mili-tcm-folk-prescription.html",
    "najie/blog/20261128-najie-crossborder-data-ip-registration.html",
]

def analyze(rel):
    p = os.path.join(REPO, rel)
    t = open(p, encoding="utf-8", errors="replace").read()
    body = t[t.find("<body"):] if "<body" in t else t
    ld = len(re.findall(r'application/ld\+json', t))
    h1 = len(re.findall(r'<h1[\s>]', t))
    h2 = len(re.findall(r'<h2[\s>]', t))
    ogimg = bool(re.search(r'property="og:image"', t))
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ""
    title = ""
    mt = re.search(r'<title>(.*?)</title>', t, re.S)
    if mt: title = mt.group(1)
    stars = len(re.findall(r'(?<![0-9*])\*\*', body))
    stars = len(re.findall(r'\*\*', re.sub(r'[0-9]\*{2,}[0-9.]*', '', body)))
    pipetable = len(re.findall(r'<p>\s*\|', body))
    hasstyle = ('<style>' in t) or ('/style.css' in t)
    canonical = ""
    mc = re.search(r'rel="canonical" href="([^"]*)"', t)
    if mc: canonical = mc.group(1)
    print(f"{rel}")
    print(f"  size={os.path.getsize(p)}B h1={h1} h2={h2} ld={ld} ogimg={ogimg} style={hasstyle}")
    print(f"  desc_len={len(desc)} title_len={len(title)} stars={stars} pipetable={pipetable}")
    print(f"  canonical={canonical}")
    print(f"  desc={desc[:90]}")
    print(f"  title={title[:90]}")
    return dict(rel=rel, size=os.path.getsize(p), h1=h1, ld=ld, ogimg=ogimg, desc=desc, title=title)

res = [analyze(f) for f in files if os.path.exists(os.path.join(REPO, f))]
print("\n=== INDEX PRESENCE ===")
idx = {
    "main": os.path.join(REPO, "blog/index.html"),
    "mili": os.path.join(REPO, "mili/blog/index.html"),
    "najie": os.path.join(REPO, "najie/blog/index.html"),
}
slugs = {
    "20261130-mili-layoff-recording-evidence": "mili",
    "20261129-najie-refurbished-bag-trademark-exhaustion": "najie",
    "20261128-mili-tcm-folk-prescription": "mili",
    "20261128-najie-crossborder-data-ip-registration": "najie",
}
for slug, brand in slugs.items():
    row = []
    for k, p in idx.items():
        t = open(p, encoding="utf-8", errors="replace").read()
        n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))
        row.append(f"{k}={n}")
    print(f"{slug[:45]:45s} " + " ".join(row))
