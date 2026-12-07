import re
REPO = "/Users/ziganghe/wiki/najieip-verify"
feed = open(REPO + "/feed.xml", encoding="utf-8").read()
i = feed.find("20261207-mili-trademark-malicious-application-penalty")
s = feed.rfind("<item>", 0, i)
e = feed.find("</item>", i) + len("</item>")
print(feed[s:e])
print("===FEED HEAD===")
print(feed[:400])
