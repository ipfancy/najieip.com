import re, os, glob
REPO = "/Users/ziganghe/wiki/najieip-verify"
os.chdir(REPO)
print("mili/blog 20261207 files:", glob.glob("mili/blog/*20261207*"))
feed = open("feed.xml", encoding="utf-8").read() if os.path.exists("feed.xml") else ""
print("feed has antitrust:", "20261207-najie-antitrust-damages-burden" in feed)
print("feed has trademark:", "20261207-mili-trademark-malicious-application-penalty" in feed)
t = open("blog/index.html", encoding="utf-8").read()
b = t[t.find("<body"):]
cards = re.findall(r'<div class="article-card">\s*<h2><a href="([^"]+)"', b)
print("total cards:", len(cards))
for c in cards[:6]:
    print("  ", c)
# find first card block for antitrust article in najie index to use as template
ni = open("najie/blog/index.html", encoding="utf-8").read()
m = re.search(r'<h2><a href="[^"]*20261207-najie-antitrust-damages-burden', ni)
print("najie idx pos:", m.start() if m else None)
if m:
    print(ni[max(0, m.start()-300):m.start()+900])
