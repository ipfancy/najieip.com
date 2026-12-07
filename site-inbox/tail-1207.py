P = "/Users/ziganghe/wiki/najieip-verify/site-inbox/deploy-log.json"
raw = open(P, encoding="utf-8").read()
print(repr(raw[-320:]))
print("len", len(raw))
