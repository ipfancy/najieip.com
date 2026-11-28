import subprocess, json, time, os
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
REPO = os.path.expanduser("~/wiki/najieip-verify")
ts = int(time.time())

# tcm byte compare
url = "https://najieip.com/mili/blog/20261128-mili-tcm-folk-prescription.html?cb=%d" % ts
out = "/tmp/tcm_1128_%d.html" % ts
subprocess.run(["curl", "-s", "--max-time", "60", "-A", UA, "-o", out, url], check=False)
local = os.path.join(REPO, "mili/blog/20261128-mili-tcm-folk-prescription.html")
lb, local_b = os.path.getsize(out), os.path.getsize(local)
same = subprocess.run(["cmp", "-s", out, local]).returncode == 0
print("tcm live=%dB local=%dB identical=%s delta=%d" % (lb, local_b, same, lb - local_b))

# articles.json
for k in range(5):
    aj = subprocess.run(["curl", "-s", "--max-time", "40", "-A", UA,
                         "https://najieip.com/articles.json?cb=%d" % (ts + k)],
                        capture_output=True, text=True).stdout
    if aj.strip().startswith("{"):
        break
    time.sleep(8)
try:
    arts = json.loads(aj)["articles"]
    print("live articles.json total=%d top1=%s" % (len(arts), arts[0].get("url")))
    miss = [a["url"] for a in arts[:6] if not os.path.exists(os.path.join(REPO, a["url"].lstrip("/")))]
    print("top6_missing=%d %s" % (len(miss), miss))
except Exception as e:
    print("articles.json parse fail:", e, "len=", len(aj), repr(aj[:120]))
