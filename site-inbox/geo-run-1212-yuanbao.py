#!/usr/bin/env python3
"""SiteOps GEO 第50周 元宝批量检测 — CDP 9224 登录态，轮询稳定 + 品牌命中 DOM 定位验伪"""
import json, os, time, urllib.request, websocket

PORT = 9227  # 9224 被其他 agent（feiguanguan profile）占用，GEO 元宝改挂 9227
BRANDS = ["najieip.com", "纳杰觅理", "何自刚", "爱普纳杰", "觅理", "纳杰"]
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
FULLDIR = os.path.join(SI, "geo-full-20261212")
os.makedirs(FULLDIR, exist_ok=True)
OUT = os.path.join(SI, "geo-yuanbao-1212.json")

QUERIES = [
    ("ART-2026-0143", "境外机构来华收中药方子 最高罚多少"),
    ("ART-2026-0143", "中医药传统知识调查 境外组织 2027年禁止"),
    ("ART-2026-0143", "采集人类遗传资源 生物安全法 罚则 区别"),
    ("ART-2026-0144", "公司注销了 商标一年内要转走吗"),
    ("ART-2026-0144", "商标法实施条例第47条 还有效吗"),
    ("ART-2026-0144", "公司注销 清算报告没写商标 商标归谁"),
    ("ART-2026-0145", "商标被恶意抢注 能让对方被罚款吗"),
    ("ART-2026-0145", "商标法第54条 恶意申请商标 罚多少"),
    ("ART-2026-0145", "代理机构帮人抢注商标 罚多少钱"),
]

DOM_PROBE = """(() => {
  const brands = %s;
  const res = {};
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const s = n.nodeValue || "";
    for (const b of brands) {
      if (s.indexOf(b) !== -1) {
        let el = n.parentElement, name = '', x = null, y = null, w = 0;
        if (el) {
          el = el.closest('[class]') || el;
          name = el.className || '';
          const r = el.getBoundingClientRect();
          x = Math.round(r.x); y = Math.round(r.y); w = Math.round(r.width);
          if (window.innerWidth) w = Math.round(window.innerWidth);
        }
        if (!res[b] || (res[b].x < 200 && x >= 200)) {
          res[b] = {cls: String(name).slice(0, 60), x: x, y: y, vw: w,
                    ctx: s.slice(0, 120), tag: n.parentElement ? n.parentElement.tagName : ''};
        }
      }
    }
  }
  return JSON.stringify(res);
})()"""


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


def check(query):
    tab = get_page()
    if not tab:
        return {"error": "CDP 9224 无页面"}
    ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=90)
    m = 1
    try:
        if "yuanbao" not in (tab.get("url") or ""):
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
        dom = {}
        if hits:
            try:
                raw = ev(ws, m, DOM_PROBE % json.dumps(BRANDS, ensure_ascii=False)); m += 1
                dom = json.loads(raw) if raw else {}
            except Exception as e:
                dom = {"err": str(e)}
        return {"query": query, "answer_len": len(t), "body_len": len(body),
                "body_hits": hits, "body_head": body[:300].replace("\n", " | "),
                "dom_locate": dom, "full": t}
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
                      "dom": r.get("dom_locate"), "err": r.get("error")}, ensure_ascii=False), flush=True)
    time.sleep(2)

with open(OUT, "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("WROTE", OUT, len(results))
