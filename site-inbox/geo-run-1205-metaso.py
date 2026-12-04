#!/usr/bin/env python3
"""SiteOps GEO 第49周 秘塔批量检测 — 本地 CDP 9225，9 查询，结果落 JSON + 全文落盘"""
import json, os, time, urllib.request, urllib.parse, websocket

PORT = 9225
BRANDS = ["najieip.com", "纳杰觅理", "何自刚", "爱普纳杰", "觅理", "纳杰"]
WALL_WORDS = ("微信扫码", "登录后继续", "手机验证", "账号密码")
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
FULLDIR = os.path.join(SI, "geo-full-20261205")
os.makedirs(FULLDIR, exist_ok=True)

QUERIES = [
    ("ART-2026-0140", "祖传秘方被药企用了 后人能分钱吗"),
    ("ART-2026-0140", "中医药传统知识保护条例 2027年怎么申报"),
    ("ART-2026-0140", "经典名方 是不是谁都能用不用付费"),
    ("ART-2026-0141", "跟HR谈话录音全是白噪音 还能当证据吗"),
    ("ART-2026-0141", "公司掌握证据却不提交 劳动仲裁算谁输"),
    ("ART-2026-0141", "手机录音被干扰 仲裁怎么让公司交监控"),
    ("ART-2026-0142", "动态Logo 2027年能申请注册商标吗"),
    ("ART-2026-0142", "动态商标申请 视频图样文字要交什么"),
    ("ART-2026-0142", "开机动画注册商标 显著性不够怎么办"),
]

OUT = os.path.join(SI, "geo-metaso-1205.json")


def get_page():
    tabs = [t for t in json.loads(urllib.request.urlopen(f"http://localhost:{PORT}/json").read())
            if t.get("type") == "page"]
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
        return {"error": "CDP 9225 无页面"}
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
        # 撞墙后余下全部标 blocked，不重试（IP 级配额）
        for j, (aid2, q2) in enumerate(QUERIES[i:], i + 1):
            results.append({"article_id": aid2, "platform": "metaso", "query": q2,
                            "login_wall": True, "body_hits": {}, "body_len": 0,
                            "note": "未执行：前序撞登录墙"})
        break
    time.sleep(3)

with open(OUT, "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("WROTE", OUT, len(results))
