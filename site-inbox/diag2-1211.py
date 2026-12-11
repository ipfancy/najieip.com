#!/usr/bin/env python3
import re, os
REPO = "/Users/ziganghe/wiki/najieip-verify"
for stem in ["20261210-mili-trademark-nonuse-ex-officio", "20261211-mili-trademark-revocation-review-deadline"]:
    t = open(os.path.join(REPO, "najie/blog", stem + ".html"), encoding="utf-8").read()
    print("=====", stem, "bytes", len(t.encode()))
    for m in re.finditer(r"(title|date|brand|slug|ai_smell)\s*[:：]", t):
        s = max(0, m.start() - 150)
        print("  CTX:", repr(t[s:m.start() + 200]))
        break
    print("  figures:", len(re.findall(r"<figure", t)), "p:", len(re.findall(r"<p[ >]", t)))
    print("  ld types:", re.findall(r'"@type": "([^"]+)"', t))
    # article 区间内所有非 p/h 的文本块
    art = t[t.find("<article"):t.find("</article>")]
    print("  art_len", len(art), "has_figcaption", "<figcaption" in art)
    # md 源 head 结构
    md = open("/Users/ziganghe/wiki/digital-employees/articles/" + stem + ".md", encoding="utf-8").read()
    print("  MD HEAD:", repr(md[:260]))
