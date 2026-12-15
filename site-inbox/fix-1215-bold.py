#!/usr/bin/env python3
import re, os, sys

REPO = "/Users/ziganghe/wiki/najieip-verify"
PAGE = os.path.join(REPO, "mili/blog/20261215-mili-wellknown-crossclass.html")
t = open(PAGE, encoding="utf-8").read()
b = t[t.find("<article"):t.find("</article>")]
pairs = ["不予注册并禁止使用", "先注册，才有钱赔。"]
n = 0
for s in pairs:
    old = "<p>" + s if False else s
    # only wrap inside <p> text nodes
    pat = re.compile(r'(<p>(?:(?!</p>).)*?)' + re.escape(s) + r'((?:(?!</p>).)*?</p>)', re.S)
    new_b, k = pat.subn(lambda m: m.group(1) + "<strong>" + s + "</strong>" + m.group(2), b, count=1)
    if k:
        b = new_b; n += k
    else:
        print("NOT FOUND in body:", s)
t2 = t.replace(b, b)  # placeholder
t2 = t[:t.find("<article")] + b + t[t.find("</article>"):]
assert t2.count("**") == 0 and t2.count("<strong>") == 2, (t2.count("<strong>"), t2.count("**"))
if "--apply" in sys.argv:
    open(PAGE, "w", encoding="utf-8").write(t2)
    print("APPLIED strong=2 bytes", os.path.getsize(PAGE))
else:
    print("DRY strong", t2.count("<strong>"))
