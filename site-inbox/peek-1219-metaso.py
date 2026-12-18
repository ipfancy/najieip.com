import json, re
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox/"
d = json.load(open(SI + "geo-metaso-1219.json"))
for i, r in enumerate(d, 1):
    print("=" * 70)
    print(i, r["article_id"], r["query"], "len", r.get("answer_len"), "body", r.get("body_len"))
    print("HEAD:", (r.get("body_head") or "").replace("\n", " | ")[:300])
    print("SRC:", (r.get("sources_tail") or "")[:500])
