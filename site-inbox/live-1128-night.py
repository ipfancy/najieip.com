import json, subprocess, time, re, os, urllib.request

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def curl(url, timeout=60):
    r = subprocess.run(["curl", "-s", "--max-time", str(timeout), "-A", UA, url],
                       capture_output=True, text=True)
    return r.stdout or ""

def code(url):
    r = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "30",
                        "-A", UA, url], capture_output=True, text=True)
    return r.stdout.strip()

# 1. Pages run status
sha = subprocess.run(["git", "rev-parse", "HEAD"], cwd=os.path.expanduser("~/wiki/najieip-verify"),
                     capture_output=True, text=True).stdout.strip()[:40]
for i in range(10):
    api = curl("https://api.github.com/repos/ipfancy/najieip.com/actions/runs?per_page=4")
    try:
        runs = json.loads(api).get("workflow_runs", [])
    except Exception:
        runs = []
    hit = [r for r in runs if r.get("head_sha") == sha]
    st = (hit[0]["status"], hit[0]["conclusion"]) if hit else ("none", "none")
    print("run[%d] sha=%s %s" % (i, sha[:7], st))
    if st[0] == "completed":
        break
    time.sleep(20)
time.sleep(45)

F = []
def chk(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond: F.append(msg)

# 2. tcm page
u = "https://najieip.com/mili/blog/20261128-mili-tcm-folk-prescription.html?cb=%d" % int(time.time())
live = ""
for k in range(4):
    live = curl(u)
    if "og:image" in live and len(live) > 6000:
        break
    time.sleep(20)
chk(len(live) > 6000, "tcm page size=%d" % len(live))
chk(len(re.findall(r"<h1[ >]", live)) == 1, "tcm h1=1 got %d" % len(re.findall(r"<h1[ >]", live)))
chk(live.count("application/ld+json") == 2, "tcm ld=2 got %d" % live.count("application/ld+json"))
chk("og:image" in live, "tcm og:image present")
chk(len(re.findall(r"[^0-9*]\*\*", live)) == 0, "tcm stars=0 got %d" % len(re.findall(r"[^0-9*]\*\*", live)))
chk("<p>---</p>" not in live, "tcm no bare --- paragraph")

# 3. indexes
idx = curl("https://najieip.com/mili/blog/?cb=%d" % int(time.time()), 90)
chk("20261128-mili-tcm-folk-prescription" in idx, "mili index has tcm card (size=%d)" % len(idx))
chk("20261128-mili-ip-asset-securitization-15plan" in idx, "mili index has ip-asset card")
nj = curl("https://najieip.com/najie/blog/?cb=%d" % int(time.time()), 90)
chk("20261128-najie-crossborder-data-ip-registration" in nj, "najie index has crossborder card (size=%d)" % len(nj))
mn = curl("https://najieip.com/blog/?cb=%d" % int(time.time()), 90)
chk("20261128-mili-tcm-folk-prescription" in mn, "main index has tcm card (size=%d)" % len(mn))
chk("20261128-mili-ip-asset-securitization-15plan" in mn, "main index has ip-asset card")
chk("20261128-najie-crossborder-data-ip-registration" in mn, "main index has crossborder card")

# 4. cover
c = code("https://najieip.com/img/20261128-tcm-folk-prescription.png?cb=%d" % int(time.time()))
if c != "200":
    time.sleep(15); c = code("https://najieip.com/img/20261128-tcm-folk-prescription.png")
chk(c == "200", "cover png http=%s" % c)

# 5. core pages + other articles
for p in ["https://najieip.com/", "https://najieip.com/mili/", "https://najieip.com/najie/",
          "https://najieip.com/blog/", "https://najieip.com/sitemap.xml", "https://najieip.com/llms.txt",
          "https://najieip.com/mili/blog/20261128-mili-ip-asset-securitization-15plan.html",
          "https://najieip.com/najie/blog/20261128-najie-crossborder-data-ip-registration.html"]:
    c = code(p)
    if c != "200":
        time.sleep(3); c = code(p)
    chk(c == "200", "http %s = %s" % (p.replace("https://najieip.com", ""), c))

# 6. articles.json live
aj = ""
for k in range(4):
    aj = curl("https://najieip.com/articles.json?cb=%d" % int(time.time()))
    if aj.strip().startswith("{") and len(aj) > 1000:
        break
    time.sleep(10)
try:
    n = len(json.loads(aj)["articles"])
except Exception as e:
    n = -1
chk(n == 288, "live articles.json=%d (expect 288)" % n)
print("FAILURES=%s (%d)" % ("NONE" if not F else F, len(F)))
