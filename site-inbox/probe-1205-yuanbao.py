#!/usr/bin/env python3
"""元宝单条探测：轮询直到回答稳定，打印结构与尾部"""
import json, time, urllib.request, websocket

PORT = 9224
Q = "祖传秘方被药企用了 后人能分钱吗"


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


tab = get_page()
print("TAB", tab["url"])
ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=60)
m = 1
cdp(ws, m, "Page.navigate", {"url": "https://yuanbao.tencent.com/chat"}); m += 1
time.sleep(7)
print("TITLE", ev(ws, m, "document.title")); m += 1
print("EDIT", ev(ws, m, "document.querySelector('[contenteditable=\"true\"]') ? 'yes' : 'no'")); m += 1
ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\"true\"]'); if(!ed) return 'no'; ed.focus(); document.execCommand('insertText', false, %s); return 'typed'; })()" % json.dumps(Q)); m += 1
time.sleep(1)
ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\"true\"]'); ed.focus(); ed.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true,cancelable:true})); return 'enter'; })()"); m += 1

prev, stable = "", 0
for i in range(24):
    time.sleep(5)
    t = ev(ws, m, "document.body ? document.body.innerText : ''") or ""
    m += 1
    print(f"[{i}] len={len(t)} stable={stable}")
    if len(t) > 500 and t == prev:
        stable += 1
    else:
        stable = 0
    prev = t
    if stable >= 2:
        break

print("=== ANSWER LEN", len(t))
print("=== TAIL 1500 ===")
print(t[-1500:])
ws.close()
