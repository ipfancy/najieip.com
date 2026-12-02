import json, re, subprocess, time, urllib.request, os

SLUG = "20261202-mili-tcm-investigation-ban"
URL = "https://najieip.com/najie/blog/%s.html?cb=%d" % (SLUG, int(time.time()))
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def curl(url, head=False, tries=3):
    for i in range(tries):
        cmd = ["curl", "-s", "-A", UA, "--max-time", "40"]
        cmd += ["-I"] if head else []
        cmd += ["-w", "\n__CODE__%{http_code}"]
        r = subprocess.run(cmd + [url], capture_output=True, text=True, errors="replace")
        out = r.stdout or ""
        code = ""
        m = re.search(r"__CODE__(\d{3})", out)
        if m: code = m.group(1)
        body = out[:m.start()] if m else out
        if code == "200":
            return code, body
        time.sleep(4)
    return code, body

fails = []
# 1) Actions run status
try:
    req = urllib.request.Request("https://api.github.com/repos/ipfancy/najieip.com/actions/runs?per_page=3",
                                 headers={"User-Agent": UA})
    runs = json.load(urllib.request.urlopen(req, timeout=30))["workflow_runs"]
    print("runs:", [(r["head_sha"][:7], r["status"], r.get("conclusion")) for r in runs])
except Exception as e:
    print("actions api:", e)

code, body = curl(URL)
print("page:", code, len(body))
for k in ["<h1", "application/ld+json", "og:image", "og:site_name", "canonical", "twitter:image"]:
    c = body.count(k)
    print(("PASS " if c >= 1 else "FAIL ") + k, c)
    if c < 1: fails.append(k)
print("PASS ld==2" if body.count("application/ld+json") == 2 else "FAIL ld count", body.count("application/ld+json"))
print("PASS no **" if body.count("**") == 0 else "FAIL stars", body.count("**"))
print("PASS tables>=" if body.count('<table class="data"') == 2 else "FAIL tables", body.count('<table class="data"'))
print("PASS h2" if body.count("<h2") == 3 else "FAIL h2", body.count("<h2"))

# 2) cover image
c2, _ = curl("https://najieip.com/img/%s.png?cb=%d" % (SLUG, int(time.time())), head=True)
print("cover:", c2)
if c2 != "200": fails.append("cover")

# 3) index cards
for name, u in [("najie_idx", "https://najieip.com/najie/blog/index.html"),
                ("main_idx", "https://najieip.com/blog/index.html")]:
    c, b = curl(u + "?cb=%d" % int(time.time()))
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(SLUG), b))
    print(name, c, len(b), "cards=", n)
    if n != 1: fails.append(name)

# 4) articles.json
c, b = curl("https://najieip.com/articles.json?cb=%d" % int(time.time()))
try:
    d = json.loads(b)
    n = len(d) if isinstance(d, list) else len(d["articles"])
    print("articles.json:", c, n)
    if n != 294: fails.append("articles.json count %d" % n)
except Exception as e:
    print("articles.json parse fail", e); fails.append("articles.json")

print("FAILURES:", fails if fails else "NONE")
