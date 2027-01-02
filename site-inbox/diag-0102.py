import os, re, json, subprocess, glob

REPO = "/Users/ziganghe/wiki/najieip-verify"
# recent blog files via git log
out = subprocess.run(["git","-C",REPO,"log","--since=3.days","--name-only","--diff-filter=AM","--pretty=format:"],
                     capture_output=True, text=True).stdout
files = sorted({l.strip() for l in out.splitlines() if l.strip().endswith(".html") and "/blog/" in l and not l.endswith("index.html")})
print("recent blog files:", len(files))
for f in files: print("  ", f)

def read(p):
    return open(os.path.join(REPO,p), encoding="utf-8").read()

main_idx = read("blog/index.html")
idxs = {b: read(f"{b}/blog/index.html") for b in ("mili","najie","aipunajie")}
arts = json.load(open(os.path.join(REPO,"articles.json"), encoding="utf-8"))
arts = arts if isinstance(arts,list) else arts["articles"]

for f in files:
    t = read(f)
    slug = os.path.basename(f)[:-5]
    brand = f.split("/")[0]
    h1 = len(re.findall(r"<h1[ >]", t))
    ld = t.count("application/ld+json")
    ogimg = "og:image" in t
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    desc = m.group(1) if m else ""
    ti = re.search(r"<title>(.*?)</title>", t, re.S)
    title = ti.group(1).strip() if ti else ""
    desc_repeat = desc and (desc[:30] in title or title[:30] in desc)
    body = t[t.find("<body"):]
    stars = len(re.findall(r"(?<![0-9*])\*\*", body))
    rawtab = len(re.findall(r"<p>\s*\|", body))
    style = ("<style" in t) or ("/style.css" in t)
    card_b = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), idxs.get(brand,"")))
    card_m = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), main_idx))
    in_art = any(slug in str(a.get("url","")) for a in arts)
    print(f"\n== {f} ({os.path.getsize(os.path.join(REPO,f))}B)")
    print(f"   h1={h1} ld={ld} ogimg={ogimg} style={style} desc_len={len(desc)} desc_repeat={bool(desc_repeat)} stars={stars} rawtab={rawtab}")
    print(f"   brand_card={card_b} main_card={card_m} in_articles_json={in_art}")
    # md containment
    mdp = f"/Users/ziganghe/wiki/digital-employees/articles/{slug}.md"
    if not os.path.exists(mdp):
        mdp2 = glob.glob(f"/Users/ziganghe/wiki/digital-employees/articles/*{slug}*.md")
        mdp = mdp2[0] if mdp2 else None
    if mdp:
        md = open(mdp, encoding="utf-8").read()
        b = md.split("\n---",1)[1] if "\n---" in md else md
        art = re.search(r"<article.*?</article>", t, re.S)
        pg = art.group(0) if art else body
        pg = re.sub(r"<script.*?</script>"," ",pg,flags=re.S)
        pg = re.sub(r"<h[1-6].*?</h[1-6]>"," ",pg,flags=re.S)
        pg = re.sub(r"<[^>]+>"," ",pg)
        def norm(s):
            s = re.sub(r"<!--.*?-->"," ",s,flags=re.S)
            s = re.sub(r"^\s*#\s.*$"," ",s,flags=re.M)
            s = re.sub(r"^\s*\*\*[^*\n]{1,30}\*\*\s*$"," ",s,flags=re.M)
            s = re.sub(r"^\s*\d+\.\s+"," ",s,flags=re.M)
            s = re.sub(r"-{3,}"," ",s)
            for ch in "*|:#“”\"'’「」『』【】>":
                s = s.replace(ch," ")
            return re.sub(r"\s+","",s)
        nm, np_ = norm(b), norm(pg)
        print(f"   md_contained={nm in np_} len(md)={len(nm)} len(page)={len(np_)}")
        if nm not in np_:
            # find diff point
            i = 0
            while i < min(len(nm), len(np_)) and nm[i]==np_[i]: i+=1
            print("   diff_at", i, repr(nm[i:i+60]), "VS", repr(np_[i:i+60]))
    else:
        print("   md source not found")

# articles.json top6
print("\narticles.json top6:")
for a in arts[:6]:
    u = a.get("url","")
    p = os.path.join(REPO, u.lstrip("/"))
    print("  ", a.get("date"), u, os.path.exists(p))
