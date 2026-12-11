#!/usr/bin/env python3
import re, urllib.request, time
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
u = "https://najieip.com/najie/blog/20261211-mili-trademark-revocation-review-deadline.html"
r = urllib.request.Request(u + f"?cb={int(time.time())}", headers={"User-Agent": UA})
body = urllib.request.urlopen(r, timeout=45).read().decode("utf-8", "replace")
print("bytes", len(body.encode()), "ld", len(re.findall(r"application/ld\+json", body)), "og:image", 'og:image' in body)
print("h1", len(re.findall(r"<h1[ >]", body)), "canonical", re.search(r'canonical" href="([^"]+)', body))
print("has frontmatter leak:", bool(re.search(r"<p>\s*(title|slug)\s*[:：]", body)))
i = body.find("oaq")  # noop
# 与本地比字节
loc = open("/Users/ziganghe/wiki/najieip-verify/najie/blog/20261211-mili-trademark-revocation-review-deadline.html", encoding="utf-8").read()
print("local bytes", len(loc.encode()), "delta", len(body.encode()) - len(loc.encode()))
import difflib
d = list(difflib.unified_diff(loc.splitlines(), body.splitlines(), lineterm="", n=0))
print("diff lines", len(d))
for x in d[:12]: print("  ", x[:160])
