import os, re
REPO="/Users/ziganghe/wiki/najieip-verify"
PUB="/Users/ziganghe/wiki/digital-employees/articles/published"
def txt(h):
    h=re.sub(r"<script.*?</script>"," ",h,flags=re.S)
    h=re.sub(r"<[^>]+>"," ",h)
    return re.sub(r"\s+","",h).replace("“","").replace("”","").replace("「","").replace("」","")
for stem in ["20261229-mili-trademark-pledge-online","20261231-mili-trademark-law-version","20270101-mili-voluntary-cancellation-one-year","20270102-mili-dji-bambu-noncompete-100w"]:
    t=open(f"{REPO}/mili/blog/{stem}.html",encoding="utf-8").read()
    raw=open(f"{PUB}/{stem}.md",encoding="utf-8").read()
    art=re.search(r"<article.*?</article>",t,re.S)
    pg=txt(art.group(0) if art else t)
    # body paragraphs from md: drop comment/frontmatter/heading/list markers
    lines=[]
    for ln in raw.splitlines():
        s=ln.strip()
        if not s or s.startswith("<!--") or s.startswith("--") or re.match(r"^[A-Za-z_]{2,12}\s*:", s): continue
        s=re.sub(r"^#{1,6}\s*","",s); s=re.sub(r"^\d+\.\s*","",s); s=re.sub(r"^[-*]\s*","",s)
        s=s.replace("**","").replace("“","").replace("”","").replace("「","").replace("」","")
        lines.append(re.sub(r"\s+","",s))
    cand=[l for l in lines if len(l)>=25]
    missing=[l for l in cand if l not in pg]
    print(stem, "paras_ge25:",len(cand), "missing:",len(missing))
    for m in missing[:4]: print("    MISS:", m[:80])
