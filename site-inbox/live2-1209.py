import subprocess, re, time
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
cb = "?cb=%d" % int(time.time())
url = "https://najieip.com/blog/" + cb
best = ""
for i in range(4):
    p = subprocess.run(["curl", "-s", "-A", UA, "--max-time", "60", url], capture_output=True, text=True)
    best = p.stdout
    if len(best) > 200000 and "ai-law-charter" in best:
        break
    time.sleep(20)
n_cards = best.count('class="article-card"')
hit = len(re.findall(r'<h[23][^>]*><a href="[^"]*20261209-ai-law-charter[^"]*"', best))
print("main index live bytes=%d cards=%d charter_cards=%d" % (len(best.encode()), n_cards, hit))
for slug in ("20261209-mili-trademark-agency-verify-706", "20261209-najie-shanghai-data-product-ip-registration"):
    print(" ", slug, len(re.findall(r'<h[23][^>]*><a href="[^"]*' + slug + '[^"]*"', best)))
p = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA, "--max-time", "30",
                    "https://najieip.com/mili/blog/20261209-ai-law-charter.html"], capture_output=True, text=True)
print("charter page", p.stdout.strip())
print("local cards", open("/Users/ziganghe/wiki/najieip-verify/blog/index.html", encoding="utf-8").read().count('class="article-card"'))
