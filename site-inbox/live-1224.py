import subprocess, os, re, json, time
R = "/Users/ziganghe/wiki/najieip-verify"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"

def curl(url, binary=False, retries=3, timeout=60):
    for i in range(retries):
        if binary:
            p = subprocess.run(["curl","-sI","-o","/dev/null","-w","%{http_code}","-A",UA,"--max-time","40",url],capture_output=True,text=True)
            code = p.stdout.strip()
            if code == "200": return "200"
        else:
            p = subprocess.run(["curl","-s","-A",UA,"--max-time",str(timeout),url],capture_output=True,text=True)
            if p.stdout and len(p.stdout) > 200: return p.stdout
        time.sleep(4)
    return code if binary else ""

fails = []
def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name, extra)
    if not cond: fails.append(name)

# wait for Pages
for i in range(14):
    t = curl("https://najieip.com/najie/blog/faq-annual-fee-overdue.html?cb=%d" % int(time.time()))
    if "og:image" in t and "twitter:card" in t:
        break
    time.sleep(20)

for slug in ["faq-trademark-renewal","faq-annual-fee-overdue","faq-overseas-search"]:
    t = curl("https://najieip.com/najie/blog/%s.html?cb=%d" % (slug, int(time.time())))
    check(slug+" og:image", 'property="og:image" content=' in t, str(len(t)))
    check(slug+" twitter", 'twitter:card' in t and 'twitter:image' in t)
    check(slug+" h1/ld", t.count("<h1") == 1 and t.count("application/ld+json") == 2, "ld=%d" % t.count("application/ld+json"))
    check(slug+" img 200", curl("https://najieip.com/img/%s.png" % slug, binary=True) == "200")

t = curl("https://najieip.com/mili/blog/20261224-mili-employee-loan-5000w.html?cb=%d" % int(time.time()))
loc = open(os.path.join(R,"mili/blog/20261224-mili-employee-loan-5000w.html"),encoding="utf-8").read()
check("today page", "og:image" in t and t.count("application/ld+json") == 2, "%d chars vs local %d" % (len(t), len(loc)))
check("today page bytes-ish", abs(len(t.encode())-len(loc.encode())) < 500, "%d vs %d" % (len(t.encode()), len(loc.encode())))

for u, name in [("https://najieip.com/mili/blog/", "mili idx"), ("https://najieip.com/blog/", "main idx")]:
    t2 = curl(u + "?cb=%d" % int(time.time()))
    check(name + " today card", t2.count("20261224-mili-employee-loan-5000w") >= 1, "%d chars" % len(t2))

aj = curl("https://najieip.com/articles.json?cb=%d" % int(time.time()))
try:
    d = json.loads(aj); arts = d if isinstance(d, list) else d["articles"]
    check("live articles.json", len(arts) == 336, str(len(arts)))
except Exception as e:
    check("live articles.json", False, str(e))

print("FAILURES N=" + str(len(fails)) + " " + ",".join(fails))
