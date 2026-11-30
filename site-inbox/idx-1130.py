import subprocess, re
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
base = "https://najieip.com"
slug = "20261130-mili-layoff-recording-evidence"

for p in ["/blog/", "/mili/blog/", "/feed.xml"]:
    r = subprocess.run(["curl", "-s", "--max-time", "60", "-A", UA, base + p + "?cb=1130b"],
                       capture_output=True, text=True)
    t = r.stdout
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))
    print(p, "bytes=%d card=%d slug=%d" % (len(t.encode()), n, t.count(slug)))

# 本地也核一遍
REPO = "/Users/ziganghe/wiki/najieip-verify"
for p in ["blog/index.html", "mili/blog/index.html", "feed.xml"]:
    t = open(REPO + "/" + p, encoding="utf-8", errors="replace").read()
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(slug), t))
    print("LOCAL", p, "card=%d slug=%d" % (n, t.count(slug)))
