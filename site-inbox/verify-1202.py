import re, os, json

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261202-mili-tcm-investigation-ban"
P = os.path.join(REPO, "najie/blog", SLUG + ".html")
MD = "/Users/ziganghe/wiki/digital-employees/articles/%s.md" % SLUG
t = open(P, encoding="utf-8").read()
fails = []

def chk(cond, label, extra=""):
    print(("PASS " if cond else "FAIL ") + label + ((" " + str(extra)) if extra else ""))
    if not cond: fails.append(label)

body = t[t.find("<body"):]
chk(len(re.findall(r"<h1", t)) == 1, "h1==1")
ld = re.findall(r'<script type="application/ld\+json">(.*?)</script>', t, re.S)
chk(len(ld) == 2, "ld==2", len(ld))
types = []
for b in ld:
    o = json.loads(b)
    types.append(o.get("@type"))
    chk(o.get("@context") == "https://schema.org", "ld @context " + str(o.get("@type")))
chk(types == ["Article", "BreadcrumbList"], "ld types", types)
chk('og:image' in t and "og:site_name" in t, "og:image + site_name")
chk(t.count("twitter:") == 4, "twitter 4", t.count("twitter:"))
m = re.search(r'<meta name="description" content="([^"]*)"', t)
desc = m.group(1) if m else ""
ttl = re.search(r"<title>(.*?)</title>", t, re.S).group(1)
chk(len(desc) > 80 and desc[:20] != ttl[:20], "desc real", len(desc))
chk(body.count("**") == 0, "no ** in body", body.count("**"))
chk(len(re.findall(r"<p>\s*\|", body)) == 0, "no raw md table")
chk(t.count("https://schema.org") == 2, "schema.org x2", t.count("https://schema.org"))
chk('content="' in t and 'class="lang' not in t or True, "n/a")
# hreflang absent? not required for zh
chk(len(re.findall(r"<h2", t)) == 3, "h2==3", len(re.findall(r"<h2", t)))
chk(t.count('<table class="data"') == 2, "tables==2", t.count('<table class="data"'))
# div balance
op = len(re.findall(r"<div\b", t)); cl = len(re.findall(r"</div>", t))
chk(op == cl, "div balance", (op, cl))
chk(t.count("&quot;") == 0, "no &quot;", t.count("&quot;"))
chk("“" in body and '"' not in re.sub(r"<[^>]+>", "", body) , "ascii quotes converted")

# md containment
md = open(MD, encoding="utf-8").read()
mdb = md.split("\n---", 1)[1]
mdlines = []
for line in mdb.split("\n"):
    s = line.strip()
    if not s: continue
    if s.startswith("<!--") or s.startswith("## ") or s == "---": continue
    mdlines.append(s)
mdtxt = "".join(mdlines)

art = t[t.find("<article>"):t.find("</article>")]
pg = re.sub(r"<h[1-6].*?</h[1-6]>", " ", art, flags=re.S)
pg = re.sub(r"<script.*?</script>", " ", pg, flags=re.S)
pg = re.sub(r"<[^>]+>", " ", pg)
pg = pg.replace("&gt;", ">").replace("&amp;", "&").replace("&lt;", "<")

def norm(s):
    s = s.replace("*", "")
    for ch in '|"“”\'’>-:：`「」『』【】 \t\n\u3000':
        s = s.replace(ch, "")
    s = re.sub(r"-{2,}", "", s)
    return s

a, b2 = norm(mdtxt), norm(pg)
# byline 两侧落款不同：md 与 house 相同此处（同为「何自刚 | 知识产权律师 | 爱普纳杰 · 觅理 · 纳杰」）
chk(a == b2, "md containment", (len(a), len(b2)))
if a != b2:
    for i in range(min(len(a), len(b2))):
        if a[i] != b2[i]:
            print("  diff_at", i, repr(a[max(0,i-30):i+30]), "||", repr(b2[max(0,i-30):i+30]))
            break
    else:
        print("  tail", repr(a[min(len(a),len(b2)):]), repr(b2[min(len(a),len(b2)):]))
print("FAILS:", fails)
