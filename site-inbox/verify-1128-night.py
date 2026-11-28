import re, os, subprocess, json
REPO = os.path.expanduser("~/wiki/najieip-verify")

def analyze(t):
    opens = len(re.findall(r"<div\b", t)); closes = t.count("</div>")
    cards = len(re.findall(r'<div class="article-card">', t))
    # depth histogram
    hist = {}
    for m in re.finditer(r"<div\b|</div>", t):
        pass
    depth, bad = 0, 0
    for m in re.finditer(r"<div\b|</div>", t):
        if m.group(0) == "<div":
            depth += 1
        else:
            depth -= 1
            if depth < 0: bad += 1; depth = 0
    return opens, closes, cards, depth, bad

for f in ["mili/blog/index.html", "najie/blog/index.html", "blog/index.html"]:
    p = os.path.join(REPO, f)
    t = open(p, encoding="utf-8").read()
    cur = analyze(t)
    prev = subprocess.run(["git", "show", "HEAD:" + f], cwd=REPO, capture_output=True, text=True).stdout
    pr = analyze(prev)
    print("%-24s cards %d->%d div %d/%d -> %d/%d depth %d->%d bad %d->%d" % (
        f, pr[2], cur[2], pr[0], pr[1], cur[0], cur[1], pr[3], cur[3], pr[4], cur[4]))
    # 新卡位置
    for slug in ["20261128-mili-ip-asset-securitization-15plan", "20261128-najie-crossborder-data-ip-registration"]:
        hits = [m.start() for m in re.finditer(r'<h[23][^>]*><a href="[^"]*' + slug, t)]
        if hits:
            body = t[t.find("<body"):]
            bodyt = t[t.find("<body"):]
            cards_pos = [m.start() for m in re.finditer(r'<div class="article-card">', t)]
            idx = [i for i, cp in enumerate(cards_pos) if cp > hits[0]]
            print("   %-52s hits=%d card_rank=%s" % (slug[:50], len(hits), (len(cards_pos) - len(idx)) if idx else len(cards_pos)))
# tcm page
p = os.path.join(REPO, "mili/blog/20261128-mili-tcm-folk-prescription.html")
t = open(p, encoding="utf-8").read()
print("\nTCM page size=%dB h1=%d h2=%d ld=%d og=%d stars=%d descdup=%s" % (
    os.path.getsize(p), len(re.findall(r"<h1[ >]", t)), len(re.findall(r"<h2[ >]", t)),
    t.count("application/ld+json"), 1 if "og:image" in t else 0,
    len(re.findall(r"[^0-9*]\*\*", t)),
    t.count("<p>---</p>")))
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S):
    json.loads(blk)
print("ld json.loads OK x%d" % t.count("application/ld+json"))
print("schema.org count=%d" % t.count("https://schema.org"))
print("canonical:", re.search(r'<link rel="canonical" href="([^"]*)"', t).group(1))
