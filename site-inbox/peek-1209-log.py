import json, subprocess, os

REPO = "/Users/ziganghe/wiki/najieip-verify"
P = os.path.join(REPO, "site-inbox/deploy-log.json")
raw = open(P, encoding="utf-8").read()
d = json.loads(raw)
entries = d["deploys"] if isinstance(d, dict) else d
last = entries[-1]
print("N=", len(entries))
print("LAST dict:", json.dumps(last, ensure_ascii=False)[:400])
print("KEYS:", list(last.keys()))
print("LASTDATE:", last.get("date"), last.get("time"))
print("TAILRAW:", repr(raw[-40:]))
