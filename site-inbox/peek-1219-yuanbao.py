import json
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox/"
d = json.load(open(SI + "geo-yuanbao-1219.json"))
for i, r in enumerate(d, 1):
    print("=" * 70)
    print(i, r["article_id"], r["query"], "alen", r.get("answer_len"), "blen", r.get("body_len"))
    print("HEAD:", (r.get("body_head") or "")[:420])
