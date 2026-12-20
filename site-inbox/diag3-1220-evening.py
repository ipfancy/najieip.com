#!/usr/bin/env python3
import re, glob, os
REPO = os.path.expanduser("~/wiki/najieip-verify")
t = open(os.path.join(REPO, "najie/blog/20261220-najie-shuzi-fenshen-jizhu.html"), encoding="utf-8").read()
h = t[:t.find("</head>")]
for m in re.findall(r"<meta[^>]*>", h):
    print("META", m[:180])
print("---IMG---", sorted(set(re.findall(r'src="([^"]+)"', t))))
print("---NEIGHBORS---", sorted(glob.glob(os.path.join(REPO, "najie/blog/202612*.html")))[-6:])
print("---IMG DIR---", sorted(os.listdir(os.path.join(REPO, "img")))[-12:])
