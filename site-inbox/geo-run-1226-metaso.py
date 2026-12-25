#!/usr/bin/env python3
"""SiteOps GEO 第52周 秘塔批量检测 — 本地 CDP 9232（chrome-profile-metaso），9 查询，JSON + 全文落盘"""
import json, os, time, urllib.request, urllib.parse, websocket

PORT = 9232
BRANDS = ["najieip.com", "纳杰觅理", "何自刚", "爱普纳杰", "觅理", "纳杰"]
WALL_WORDS = ("微信扫码", "登录后继续", "手机验证", "账号密码")
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
FULLDIR = os.path.join(SI, "geo-full-20261226")
os.makedirs(FULLDIR, exist_ok=True)

QUERIES = [
    ("ART-2026-0149", "有真实业务 发票多开了 算虚开吗"),
    ("ART-2026-0149", "虚开增值税专用发票 追不回税款 30万 300万 判几年"),
    ("ART-2026-0149", "法释2024 4号 第十条 有实际应抵扣业务 虚开"),
    ("ART-2026-0150", "答复审查意见 多加一句话 专利授权后被无效"),
    ("ART-2026-0150", "专利法第33条 修改不得超出原说明书 怎么算超范围"),
    ("ART-2026-0150", "专利 主动修改 两个窗口 细则第五十七条"),
    ("ART-2026-0151", "编造专利 申请人 会被罚款吗 罚多少"),
    ("ART-2026-0151", "专利法实施细则 第十一条 诚实信用 弄虚作假 处罚"),
    ("ART-2026-0151", "非正常申请专利 罚代理机构还是罚申请人 双处罚"),
]

OUT = os.path.join(SI, "geo-metaso-1226.json")


def get_page():
    kids = json.loads(urllib.request.urlopen(f"http://localhost:{PORT}/json").read())
    tabs = [t for t in kids if t.get("type") == "page"]
    for t in tabs:
        if "metaso" in t.get("url", ""):
            return t
    urllib.request.urlopen(urllib.request.Request(
        "http://localhost:%d/json/new?https://metaso.cn" % PORT, method="PUT"))
    time.sleep(4)
    kids = json.loads(urllib.request.urlopen(f"http://localhost:{PORT}/json").read())
    tabs = [t for t in kids if t.get("type") == "page"]
    for t in tabs:
        if "metaso" in t.get("url", ""):
            return t
    return tabs[0] if tabs else None


def cdp(ws, msg, method, params=None):
    ws.send(json.dumps({"id": msg, "method": method, "params": params or {}}))
    while True:
        resp = json.loads(ws.recv())
        if resp.get("id") == msg:
            return resp


def ev(ws, msg, expr):
    r = cdp(ws, msg, "Runtime.evaluate", {"expression": expr, "returnByValue": True})
    return r.get("result", {}).get("result", {}).get("value")


def check(query):
    tab = get_page()
    if not tab:
        return {"error": "CDP %d 无页面" % PORT}
    ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=60)
    mid = 1
    try:
        url = "https://metaso.cn/?q=" + urllib.parse.quote(query)
        cdp(ws, mid, "Page.navigate", {"url": url})
        mid += 1
        prev, stable, t = "", 0, ""
        for _ in range(16):
            time.sleep(5)
            t = ev(ws, mid, "document.body ? document.body.innerText : ''") or ""
            mid += 1
            if len(t) > 300 and t == prev:
                stable += 1
            else:
                stable = 0
            prev = t
            if stable >= 2:
                break
            if len(t) < 130 and any(w in t for w in WALL_WORDS):
                break
        wall = len(t) < 130 and any(w in t for w in WALL_WORDS)
        body_start = t.rfind(query)
        body = t[body_start + len(query):] if body_start != -1 else t
        hits = {}
        for b in BRANDS:
            c = body.count(b)
            if c:
                i = body.find(b)
                hits[b] = {"count": c, "ctx": body[max(0, i - 60):i + 60].replace("\n", " | ")}
        src = ""
        k = t.rfind("来源")
        if k != -1:
            src = t[k:k + 1500].replace("\n", " | ")
        return {"query": query, "answer_len": len(t), "body_len": len(body),
                "body_hits": hits, "body_head": body[:300], "sources_tail": src,
                "login_wall": wall, "full": t}
    except Exception as e:
        return {"query": query, "error": f"EXC: {e}"}
    finally:
        try:
            ws.close()
        except Exception:
            pass


results = []
for i, (aid, q) in enumerate(QUERIES, 1):
    r = check(q)
    full = r.pop("full", "")
    if full:
        with open(os.path.join(FULLDIR, f"{aid}-q{i}.txt"), "w") as f:
            f.write(full)
    r.update({"article_id": aid, "platform": "metaso"})
    results.append(r)
    print(json.dumps({"i": i, "art": aid, "q": q, "len": r.get("answer_len"),
                      "wall": r.get("login_wall"), "hits": list((r.get("body_hits") or {}).keys()),
                      "err": r.get("error")}, ensure_ascii=False), flush=True)
    if r.get("login_wall"):
        for j, (aid2, q2) in enumerate(QUERIES[i:], i + 1):
            results.append({"article_id": aid2, "platform": "metaso", "query": q2,
                            "login_wall": True, "body_hits": {}, "body_len": 0,
                            "note": "未执行：前序撞登录墙"})
        break
    time.sleep(3)

with open(OUT, "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("WROTE", OUT, len(results))
