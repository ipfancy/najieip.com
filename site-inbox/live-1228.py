#!/usr/bin/env python3
import subprocess, os, re, time, json
REPO = os.path.expanduser("~/wiki/najieip-verify")
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
SLUG = "20261228-mili-expired-patent-marking"
fails = []

def fetch(url, tries=3, out=None):
    for i in range(tries):
        cmd = ["curl", "-s", "--max-time", "60", "-A", UA, url]
        if out: cmd += ["-o", out, "-w", "%{http_code}"]
        r = subprocess.run(cmd, capture_output=True, text=out is not None)
        if out:
            code = (r.stdout.decode() if isinstance(r.stdout, bytes) else r.stdout).strip()
            ok = code == "200" and os.path.exists(out) and os.path.getsize(out) > 0
            if ok: return code, open(out, "rb").read()
        else:
            body = r.stdout
            if body: return "200", body
        time.sleep(4)
    return "FAIL", b""

tmp = "/Users/ziganghe/.hermes/cache/scratch/live_page_1228.html"
code, live = fetch(f"https://najieip.com/mili/blog/{SLUG}.html?cb={int(time.time())}", out=tmp)
local = open(os.path.join(REPO, "mili/blog", SLUG + ".html"), "rb").read()
same = live == local
print(f"page {code} live={len(live)} local={len(local)} identical={same}")
if not same: fails.append("page bytes diff")

for f, label in [("mili/blog/index.html", "mili index"), ("blog/index.html", "main index")]:
    t = open(os.path.join(REPO, f), encoding="utf-8").read()
    n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + SLUG, t))
    print(f"{label} local cards={n}")
    if n != 1: fails.append(label + " card count " + str(n))

# live index card hit
for path in ["mili/blog/index.html", "blog/index.html"]:
    out = "/Users/ziganghe/.hermes/cache/scratch/live_idx_1228_%s.html" % path.replace("/", "_")
    c, b = fetch(f"https://najieip.com/{path}?cb={int(time.time())}", out=out)
    hit = SLUG.encode() in b
    print(f"live {path} code={c} bytes={len(b)} slug_hit={hit}")
    if not hit: fails.append("live index miss " + path)

# cover image
c = subprocess.run(["curl", "-sI", "-o", "/dev/null", "-w", "%{http_code}", "--max-time", "40", "-A", UA,
                    f"https://najieip.com/img/{SLUG}.png"], capture_output=True, text=True).stdout.strip()
print("og:image", c, "local_exists", os.path.exists(os.path.join(REPO, "img", SLUG + ".png")))
if c != "200": fails.append("cover " + c)

# sitemap live
c, b = fetch(f"https://najieip.com/sitemap.xml?cb={int(time.time())}")
print("sitemap live bytes", len(b), "slug_hit", SLUG.encode() in b, "loc", b.count(b"<loc>"))
if SLUG.encode() not in b: fails.append("sitemap miss live")

print("FAILURES=0" if not fails else "FAILURES=" + json.dumps(fails))
