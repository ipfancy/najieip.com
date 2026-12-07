import subprocess, time, re, os
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
TMP = "/Users/ziganghe/.hermes/cache/scratch"
os.makedirs(TMP, exist_ok=True)
ts = str(int(time.time()))

def get(url, out=None):
    cmd = ["curl", "-s", "-A", UA, "--max-time", "60"]
    if out:
        cmd += ["-o", out]
    else:
        cmd += ["-o", os.path.join(TMP, "live_%s.html" % ts)]
        out = os.path.join(TMP, "live_%s.html" % ts)
    cmd.append(url + ("?cb=" + ts if "?" not in url else "&cb=" + ts))
    subprocess.run(cmd)
    return open(out, encoding="utf-8", errors="ignore").read()

def code(url):
    r = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA, "--max-time", "30", url],
                       capture_output=True, text=True)
    return r.stdout.strip()

slug_a = "20261207-najie-antitrust-damages-burden"
slug_b = "20261207-mili-trademark-malicious-application-penalty"
fails = []

# wait for pages build
for attempt in range(6):
    t = get("https://najieip.com/blog/")
    if slug_a in t:
        break
    time.sleep(20)
print("main index has antitrust card:", slug_a in t, "| attempts:", attempt + 1)
if slug_a not in t: fails.append("main index card missing live")

f = get("https://najieip.com/feed.xml")
print("feed has antitrust:", slug_a in f)
if slug_a not in f: fails.append("feed missing live")

for s in (slug_a, slug_b):
    for attempt in range(3):
        t2 = get("https://najieip.com/najie/blog/%s.html" % s)
        if "og:image" in t2 and len(t2) > 8000:
            break
        time.sleep(20)
    ld = t2.count("application/ld+json")
    h1 = len(re.findall(r"<h1[\s>]", t2))
    print(s, "len=", len(t2), "ld=", ld, "h1=", h1, "ogimg=", "og:image" in t2)
    if ld < 2 or h1 != 1 or "og:image" not in t2:
        fails.append("page six-item fail: " + s)
    m = re.search(r'og:image" content="([^"]+)"', t2)
    if m:
        c = code(m.group(1))
        print("  og:image", c, m.group(1))

for u in ["https://najieip.com/", "https://najieip.com/najie/", "https://najieip.com/najie/blog/"]:
    print(code(u), u)
print("FAILS:", fails if fails else "NONE")
