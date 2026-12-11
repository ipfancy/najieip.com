#!/usr/bin/env python3
import re, os
REPO = "/Users/ziganghe/wiki/najieip-verify"
stem2 = "20261211-mili-trademark-revocation-review-deadline"
t2 = open(os.path.join(REPO, "najie/blog", stem2 + ".html"), encoding="utf-8").read()
a2 = t2[t2.find("<article"):t2.find("</article>")]
print("P2 ART TAIL:\n", a2[-900:])
print("\nP2 HEAD META:")
for pat in [r"<title>.*?</title>", r'<meta name="description"[^>]*>', r'<link rel="canonical"[^>]*>',
            r'<meta property="og:[^"]*"[^>]*>', r'<meta name="twitter[^"]*"[^>]*>', r'<meta name="keywords"[^>]*>',
            r'<link rel="alternate"[^>]*>']:
    for m in re.findall(pat, t2)[:8]:
        print("  ", m[:180])
print("\nP2 ld blocks:", len(re.findall(r'application/ld\+json', t2)))
# p2 md 内容比对
md = open("/Users/ziganghe/wiki/digital-employees/articles/" + stem2 + ".md", encoding="utf-8").read()
parts = md.split("\n---\n")
b = parts[2] if len(parts) >= 3 else parts[-1]
b = "\n".join(l for l in b.split("\n") if not re.match(r"^\s*#", l) and not re.match(r"^\s*-{3,}\s*$", l))
def tx(s):
    s = re.sub(r"<h[1-6].*?</h[1-6]>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", "", s)
    for ch in "\"\u201c\u201d'\u2018\u2019*| \t\r\n:-":
        s = s.replace(ch, "")
    return s
mt, pt = tx(b), tx(a2)
print("\nP2 contained:", mt in pt, len(mt), len(pt))
if mt not in pt:
    i = 0
    while i < min(len(mt), len(pt)) and mt[i] == pt[i]: i += 1
    print(" diff_at", i, "\n  md:", repr(mt[i:i+120]), "\n  pg:", repr(pt[i:i+120]))
