#!/usr/bin/env python3
import re, os, json, sys

REPO = os.path.expanduser("~/wiki/najieip-verify")
FP = os.path.join(REPO, "mili/blog/20261229-mili-trademark-pledge-online.html")
APPLY = "--apply" in sys.argv

t = open(FP, encoding="utf-8").read()
orig = t

LEAK = re.compile(r'<p>\s*(?:title|date|brand|slug|ai_smell|style|voice|end|tags|author)\s*[:：][^<]*</p>\s*(?:<br>\s*)?')
leaks = LEAK.findall(t)
print("LEAKS_FOUND:", len(leaks))
for l in leaks:
    print("   ", repr(l[:90]))

t2 = LEAK.sub("", t)

# whitespace tidy: collapse leading blank lines produced at article start
t2 = re.sub(r'(<h1>[^<]*</h1>)\s*(?:\n\s*)+', r'\1\n', t2, count=1)

# build real description from first two substantive paragraphs
paras = re.findall(r'<p>(.*?)</p>', t2, re.S)
cand = []
for p in paras:
    txt = re.sub(r'<[^>]+>', '', p).strip()
    if len(txt) < 18 or txt.startswith('*') or '何自刚' in txt or '本文' in txt:
        continue
    if re.match(r'^(slug|title|date|brand)\s*[:：]', txt):
        continue
    cand.append(txt)
    if len(''.join(cand)) >= 150:
        break
desc_full = ''.join(cand)
desc = desc_full[:150]
# ensure clean ending
if len(desc) < len(desc_full):
    cut = max(desc.rfind('。'), desc.rfind('？'), desc.rfind('！'))
    if cut > 80:
        desc = desc[:cut+1]
desc = desc.replace('"', '“').replace('"', '”')
print("NEW_DESC(%d): %s" % (len(desc), desc))

# replace the three meta descriptions (they currently start with 'slug: ...')
def fixmeta(s, attr):
    pat = re.compile(r'(<meta (?:name|property)="' + re.escape(attr) + r'" content=")([^"]*)(">)')
    m = pat.search(s)
    if not m:
        print("MISS meta", attr); return s
    return pat.sub(lambda mm: mm.group(1) + desc + mm.group(3), s, count=1)

for a in ("description", "og:description", "twitter:description"):
    t2 = fixmeta(t2, a)

# JSON-LD description 同源污染：逐块 json.loads 后改 description 再回写
def fixld(s):
    def rep(m):
        blk = json.loads(m.group(1))
        if isinstance(blk.get("description"), str) and blk["description"].startswith("slug:"):
            blk["description"] = desc
        return '<script type="application/ld+json">' + json.dumps(blk, ensure_ascii=False) + '</script>'
    return re.sub(r'<script type="application/ld\+json">(.*?)</script>', rep, s, flags=re.S)
t2 = fixld(t2)

# assertions
assert LEAK.search(t2) is None, "leak remains"
assert len(re.findall(r'<h1[\s>]', t2)) == 1
assert t2.count("application/ld+json") == 2
for blk in re.findall(r'<script type="application/ld\+json">(.*?)</script>', t2, re.S):
    json.loads(blk)
assert "slug: 20261229" not in t2, "slug leak in head"

# body prose unchanged: compare paragraph text lists (excluding removed leak paragraphs)
def ptexts(s):
    body = s[s.find("<body"):]
    body = re.sub(r'<script.*?</script>', ' ', body, flags=re.S)
    out = re.sub(r'<[^>]+>', ' ', body)
    return re.sub(r'\s+', ' ', out).strip()

leak_txt = ''.join(re.sub(r'<[^>]+>', ' ', l).strip() + ' ' for l in leaks)
a, b = ptexts(orig), ptexts(t2)
expected = re.sub(r'\s+', ' ', a.replace(leak_txt.strip(), ' ')).strip()
print("BODY_EQUAL:", re.sub(r'\s+', '', expected) == re.sub(r'\s+', '', b.replace(desc, desc))) # desc not in body
print("LEN orig/new:", len(orig), len(t2))

if APPLY:
    open(FP, "w", encoding="utf-8").write(t2)
    print("WRITTEN", os.path.getsize(FP))
else:
    print("DRY-RUN (use --apply)")
