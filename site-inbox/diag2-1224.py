import re, os
R = "/Users/ziganghe/wiki/najieip-verify"
for f in ["najie/blog/faq-trademark-renewal.html","najie/blog/faq-annual-fee-overdue.html","najie/blog/faq-overseas-search.html"]:
    t = open(os.path.join(R,f),encoding="utf-8").read()
    print(f, "canonical:", 'rel="canonical"' in t, "twitter:", t.count("twitter:"),
          "ogimg:", 'og:image' in t, "ld:", t.count('application/ld+json'),
          "hreflang:", t.count("hreflang"), "in najie idx:", "faq-" in open(os.path.join(R,"najie/blog/index.html"),encoding="utf-8").read())

# body containment for today's article using _163.md variant
md = open("/Users/ziganghe/wiki/digital-employees/articles/20261224-mili-employee-loan-5000w_163.md",encoding="utf-8").read()
if md.startswith("---"):
    md = re.sub(r"^\n+","", md.split("\n---",1)[1])
t = open(os.path.join(R,"mili/blog/20261224-mili-employee-loan-5000w.html"),encoding="utf-8").read()
art = re.search(r"<article.*?</article>", t, re.S).group(0)
pg = re.sub(r"<h[1-6].*?</h[1-6]>"," ",art,flags=re.S)
pg = re.sub(r"<script.*?</script>"," ",pg,flags=re.S)
pg = re.sub(r"<[^>]+>"," ",pg)
strip = "|#*`>:-–—“”\"'’ \t\n　」「『』【】()（）…"
def norm(s):
    s = re.sub(r"<!--.*?-->"," ",s,flags=re.S)
    s = re.sub(r"[0-9]\*{2,}[0-9.]*"," ",s)
    keep=[]
    for ln in s.split("\n"):
        l=ln.strip()
        if not l: continue
        if l.startswith("#"): continue
        if re.match(r"^[一二三四五六七八九十]、",l): continue
        if re.match(r"^\*\*[^*\n]{1,30}\*\*$",l) and not l.rstrip("*").endswith(("。","！","？")): continue
        if re.match(r"^-{3,}$",l): continue
        keep.append(l)
    s = " ".join(keep)
    s = re.sub(r"^\d+\.\s+"," ",s)
    for c in strip: s=s.replace(c,"")
    return re.sub(r"\s+","",s)
a,b = norm(md), norm(pg)
print("md163 len", len(a), "page len", len(b), "contained", a in b,
      "diff_at", next((i for i in range(min(len(a),len(b))) if a[i]!=b[i]), -1))
