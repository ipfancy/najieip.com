#!/usr/bin/env python3
import json
p = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(p, encoding="utf-8").read()
print("LEN", len(raw), "ends_with_nl", raw.endswith("\n"))
print("TAIL:", repr(raw[-260:]))
d = json.loads(raw)
print("deploys", len(d["deploys"]))
for e in d["deploys"][-3:]:
    print(" entry keys:", list(e.keys()), "| date", e.get("date"))
