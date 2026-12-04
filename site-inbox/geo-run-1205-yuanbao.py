#!/usr/bin/env python3
"""SiteOps GEO 第49周 元宝批量检测 v2 — 轮询直到回答稳定，全文落盘"""
import json, os, time, urllib.request, websocket

PORT = 9224
BRANDS = ["najieip.com", "纳杰觅理", "何自刚", "爱普纳杰", "觅理", "纳杰"]
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
FULLDIR = os.path.join(SI, "geo-full-20261205")
os.makedirs(FULLDIR, exist_ok=True)
OUT = os.path.join(SI, "geo-yuanbao-1205.json")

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


def get_page():
    tabs = [t for t in json.loads(urllib.request.urlopen(f"http://localhost:{PORT}/json").read())
            if t.get("type") == "page"]
    return tabs[0] if tabs else None


def cdp(ws, msg, method, params=None):
    ws.send(json.dumps({"id": msg, "method": method, "params": params or {}}))
    while True:
        r = json.loads(ws.recv())
        if r.get("id") == msg:
            return r


def ev(ws, msg, expr):
    r = cdp(ws, msg, "Runtime.evaluate", {"expression": expr, "returnByValue": True})
    return r.get("result", {}).get("result", {}).get("value")


def check(query):
    tab = get_page()
    if not tab:
        return {"error": "CDP 9224 无页面"}
    ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=90)
    m = 1
    try:
        cdp(ws, m, "Page.navigate", {"url": "https://yuanbao.tencent.com/chat"}); m += 1
        time.sleep(7)
        ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\"true\"]'); if(!ed) return 'no'; ed.focus(); document.execCommand('insertText', false, %s); return 'typed'; })()" % json.dumps(query)); m += 1
        time.sleep(1)
        ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\"true\"]'); if(!ed) return 'no'; ed.focus(); ed.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true,cancelable:true})); return 'enter'; })()"); m += 1
        prev, stable, t = "", 0, ""
        for _ in range(24):
            time.sleep(5)
            t = ev(ws, m, "document.body ? document.body.innerText : ''") or ""
            m += 1
            if len(t) > 500 and t == prev:
                stable += 1
            else:
                stable = 0
            prev = t
            if stable >= 2:
                break
        qpos = t.rfind(query)
        body = t[qpos + len(query):] if qpos != -1 else t
        cut = body.find("\n快速回答\n")
        if cut != -1:
            body = body[:cut]
        hits = {}
        for b in BRANDS:
            c = body.count(b)
            if c:
                i = body.find(b)
                hits[b] = {"count": c, "ctx": body[max(0, i - 60):i + 60].replace("\n", " | ")}
        return {"query": query, "answer_len": len(t), "body_len": len(body),
                "body_hits": hits, "body_head": body[:300].replace("\n", " | "), "full": t}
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
        with open(os.path.join(FULLDIR, f"{aid}-q{i}-yb.txt"), "w") as f:
            f.write(full)
    r.update({"article_id": aid, "platform": "yuanbao"})
    results.append(r)
    print(json.dumps({"i": i, "art": aid, "q": q, "alen": r.get("answer_len"),
                      "blen": r.get("body_len"), "hits": list((r.get("body_hits") or {}).keys()),
                      "err": r.get("error")}, ensure_ascii=False), flush=True)
    time.sleep(2)

with open(OUT, "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("WROTE", OUT, len(results))
