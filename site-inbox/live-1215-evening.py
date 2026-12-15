#!/usr/bin/env python3
import subprocess, re, time, json

SLUG = "20261215-mili-wellknown-crossclass"
URLS = [
    "https://najieip.com/mili/blog/" + SLUG + ".html",
    "https://najieip.com/img/" + SLUG + ".png",
    "https://najieip.com/mili/blog/",
    "https://najieip.com/blog/",
]
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
FAIL = []

def get(url, binary=False, tries=3):
    for i in range(tries):
        r = subprocess.run(["curl", "-s", "-A", UA, "--max-time", "60", "-w", "\n%{http_code}", url],
                           capture_output=True)
        body = r.stdout
        if binary:
            code = body.rsplit(b"\n", 1)[-1].decode()
            if code == "200": return code, body
        else:
            s = body.decode("utf-8", "ignore")
            code = s.rsplit("\n", 1)[-1]
            if code == "200": return code, s
        time.sleep(8)
    return code, (body if binary else body.decode("utf-8", "ignore"))

# actions run status
r = subprocess.run(["curl", "-s", "--max-time", "30",
                    "https://api.github.com/repos/ipfancy/najieip.com/actions/runs?per_page=3"],
                   capture_output=True, text=True).stdout
try:
    runs = json.loads(r)["workflow_runs"][:3]
    for x in runs:
        print("RUN", x["head_sha"][:7], x["status"], x["conclusion"], x["created_at"])
except Exception as e:
    print("run api err", e)

for attempt in range(6):
    code, body = get(URLS[0])
    ok = code == "200" and "application/ld+json" in body and "og:image" in body and "<strong>" in body
    print("attempt", attempt, "page", code, len(body), "ld", body.count("application/ld+json"))
    if ok: break
    time.sleep(25)

code, body = get(URLS[0])
checks = {
    "page_200": code == "200",
    "ld==2": body.count("application/ld+json") == 2,
    "og:image": "og:image" in body,
    "desc_long": len(re.search(r'<meta name="description" content="([^"]*)"', body).group(1)) > 150,
    "schema.org==2": body.count("https://schema.org") == 2,
    "strong2": body.count("<strong>") == 2,
    "h1==1": len(re.findall(r"<h1[ >]", body)) == 1,
    "stars0": body.count("**") == 0,
}
for k, v in checks.items():
    print(("OK  " if v else "FAIL"), k)
    if not v: FAIL.append(k)

code, _ = get(URLS[1], binary=True)
print(("OK  " if code == "200" else "FAIL"), "cover png", code)
if code != "200": FAIL.append("cover")

for u in URLS[2:]:
    code, b = get(u)
    hit = SLUG in b if u.endswith("/") else True
    print(("OK  " if code == "200" else "FAIL"), u, code, "card_hit" if hit else "NO_CARD")
    if code != "200": FAIL.append(u)
    if not hit: FAIL.append("card:" + u)

print("LIVE_FAILURES", FAIL if FAIL else "NONE")
