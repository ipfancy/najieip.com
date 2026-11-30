import subprocess, re
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def get(u):
    r = subprocess.run(["curl", "-s", "--max-time", "60", "-A", UA, u], capture_output=True, text=True)
    return r.stdout

base = "https://najieip.com"
slugs = ["mili/blog/20261130-mili-layoff-recording-evidence.html",
         "mili/blog/20261128-mili-tcm-folk-prescription.html"]
for slug in slugs:
    t = get(base + "/" + slug + "?cb=1130a")
    m = re.search(r'<meta name="description" content="([^"]*)"', t)
    print(slug.split('/')[-1], "bytes=%d h1=%d ld=%d ogimg=%s stars=%d desc_len=%s" % (
        len(t.encode()), len(re.findall(r"<h1[\s>]", t)), len(re.findall(r"application/ld\+json", t)),
        "og:image" in t, t.count("**"), len(m.group(1)) if m else -1))

code = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA,
                       base + "/img/20261130-mili-layoff-recording-evidence.png"], capture_output=True, text=True).stdout
print("cover_img:", code)
for u in ["/", "/mili/", "/najie/", "/blog/", "/sitemap.xml", "/llms.txt"]:
    c = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "-A", UA, base + u],
                       capture_output=True, text=True).stdout
    print("core", u, c)
