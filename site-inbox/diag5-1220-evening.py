#!/usr/bin/env python3
import re, os, json
P = os.path.expanduser("~/wiki/najieip-verify/site-inbox/deploy-log.json")
raw = open(P, encoding="utf-8").read()
body = raw.rstrip("\n")
print("ENDS_WITH_NEWLINE", raw.endswith("\n"))
print("TAIL_REPR", repr(raw[-120:]))
m = re.search(r"\n  \}\n\s*\]\n\}$", body)
print("MATCH_AT", m.start() if m else None, "LEN", len(body))
print("CTX", repr(body[m.start()-200:m.start()+10]) if m else "")
