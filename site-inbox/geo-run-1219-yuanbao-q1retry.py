#!/usr/bin/env python3
"""重试元宝 q1（首次仅在首页未生成回答）：等编辑器就绪再输入"""
import json, time, urllib.request, websocket

PORT = 9227
BRANDS = ["najieip.com", "纳杰觅理", "何自刚", "爱普纳杰", "觅理", "纳杰"]
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
FULLDIR = SI + "/geo-full-20261219"
QUERY = "展会先公开再申请 专利 新颖性 还有吗"


def get_page():
    tabs = [t for t in json.loads(urllib.request.urlopen(f"http://localhost:{PORT}/json").read())
            if t.get("type") == "page"]
    for t in tabs:
        if "yuanbao" in t.get("url", ""):
            return t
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


tab = get_page()
ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=90)
m = 1
cdp(ws, m, "Page.navigate", {"url": "https://yuanbao.tencent.com/chat"}); m += 1
ready = False
for _ in range(12):
    time.sleep(2)
    ok = ev(ws, m, "!!document.querySelector('[contenteditable=\"true\"]')"); m += 1
    if ok:
        ready = True
        break
print("editor_ready", ready)
time.sleep(2)
ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\"true\"]'); if(!ed) return 'no'; ed.focus(); document.execCommand('insertText', false, %s); return 'typed'; })()" % json.dumps(QUERY)); m += 1
time.sleep(1.5)
# 确认输入框内确有文字
typed = ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\"true\"]'); return ed ? (ed.innerText||'').slice(0,80) : 'no'; })()"); m += 1
print("typed_text", typed)
ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\"true\"]'); if(!ed) return 'no'; ed.focus(); ed.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true,cancelable:true})); return 'enter'; })()"); m += 1
prev, stable, t = "", 0, ""
for _ in range(30):
    time.sleep(5)
    t = ev(ws, m, "document.body ? document.body.innerText : ''") or ""
    m += 1
    if len(t) > 900 and t == prev:
        stable += 1
    else:
        stable = 0
    prev = t
    if stable >= 2:
        break
qpos = t.rfind(QUERY)
body = t[qpos + len(QUERY):] if qpos != -1 else t
cut = body.find("\n快速回答\n")
if cut != -1:
    body = body[:cut]
hits = {}
for b in BRANDS:
    c = body.count(b)
    if c:
        i = body.find(b)
        hits[b] = {"count": c, "ctx": body[max(0, i - 60):i + 60].replace("\n", " | ")}
res = {"query": QUERY, "article_id": "ART-2026-0146", "platform": "yuanbao",
       "answer_len": len(t), "body_len": len(body), "body_hits": hits,
       "body_head": body[:300].replace("\n", " | "), "dom_locate": {}, "quota_exceeded": False}
with open(FULLDIR + "/ART-2026-0146-q1-yb.txt", "w") as f:
    f.write(t)
with open(SI + "/geo-yuanbao-1219-q1retry.json", "w") as f:
    json.dump(res, f, ensure_ascii=False, indent=2)
print(json.dumps({"alen": len(t), "blen": len(body), "hits": list(hits.keys()),
                  "head": res["body_head"][:200]}, ensure_ascii=False))
ws.close()
