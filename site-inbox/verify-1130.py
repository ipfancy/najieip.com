import os, re
REPO = os.path.expanduser("~/wiki/najieip-verify")
ART = os.path.expanduser("~/wiki/digital-employees/articles")
SLUG = "20261130-mili-layoff-recording-evidence"

md = open(os.path.join(ART, SLUG + ".md"), encoding="utf-8").read()
md_body = md.split("\n---", 1)[1]
md_body = re.sub(r"^\n+", "", md_body)

def norm_md(s):
    out = []
    for raw in s.split("\n\n"):
        x = raw.strip()
        if not x:
            continue
        if x.startswith("<!--"):
            continue
        x = re.sub(r"\s*\n\s*", "", x)
        if re.fullmatch(r"\*\*.{1,60}?\*\*", x):
            continue                      # h2 行整行丢弃
        x = x.replace("**", "")
        out.append(x)
    r = "".join(out)
    r = re.sub(r"^\d+\.\s+", "", r, flags=re.M)
    r = re.sub(r"[-:|\s]+", "", r)
    r = r.replace("“", "").replace("”", "").replace('"', "")
    return r

page = open(os.path.join(REPO, "mili/blog", SLUG + ".html"), encoding="utf-8").read()
a = page[page.find("<article"):page.find("</article>")]
a = re.sub(r"<h[1-6].*?</h[1-6]>", " ", a, flags=re.S)
a = re.sub(r"<figure.*?</figure>", " ", a, flags=re.S)
a = re.sub(r"<[^>]+>", "", a)
pg = re.sub(r"[-:|\s]+", "", a).replace("“", "").replace("”", "").replace('"', "")

m = norm_md(md_body)
print("md_len=%d page_len=%d contained=%s" % (len(m), len(pg), m in pg))
if m not in pg:
    i = next((k for k in range(min(len(m), len(pg))) if m[k] != pg[k]), -1)
    print("diff_at=", i, "md=", m[max(0,i-40):i+40], "| pg=", pg[max(0,i-40):i+40])

# 结构断言
print("h1=%d h2=%d ld=%d stars=%d fig=%d" % (
    page.count("<h1"), len(re.findall(r"<h2[\s>]", page)),
    len(re.findall(r"application/ld\+json", page)), page.count("**"),
    page.count("<figure")))
for key in ["og:image", "twitter:image", "og:site_name", "keywords", "canonical"]:
    print(f"  {key}: {'OK' if key in page else 'MISSING'}")
tcm = open(os.path.join(REPO, "mili/blog/20261128-mili-tcm-folk-prescription.html"), encoding="utf-8").read()
d = re.search(r'<meta name="description" content="([^"]*)"', tcm).group(1)
print("tcm desc_len=%d ascii_quote=%d" % (len(d), d.count('"')))
print("tcm sample:", d[:60])
