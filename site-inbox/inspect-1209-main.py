import re
t = open("/Users/ziganghe/wiki/najieip-verify/blog/index.html", encoding="utf-8").read()
body = t[t.find("<body"):]
cards = re.findall(r'<div class="article-card">\s*<h2><a href="([^"]+)"', body)
dates = re.findall(r'<div class="meta">.*?(\d{4}-\d{2}-\d{2})', body, re.S)
print("total cards", len(cards), "dates", len(dates))
for c, d in list(zip(cards, dates))[:12]:
    print(d, c.split("/blog/")[-1][:70])
mono = all(dates[i] >= dates[i + 1] for i in range(min(len(dates) - 1, 11)))
print("top12 non-increasing:", mono)
