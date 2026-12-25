#!/usr/bin/env python3
"""SiteOps GEO 第52周 元宝批量检测 — CDP 9227（chrome-profile-geo），编辑器就绪轮询 + 稳定轮询 + 品牌命中 DOM 定位验伪"""
import json, os, time, urllib.request, websocket

PORT = 9227
BRANDS = ["najieip.com", "纳杰觅理", "何自刚", "爱普纳杰", "觅理", "纳杰"]
QUOTA_WORDS = ("对话次数上限", "请登录", "登录后继续")
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
FULLDIR = os.path.join(SI, "geo-full-20261226")
os.makedirs(FULLDIR, exist_ok=True)
OUT = os.path.join(SI, "geo-yuanbao-1226.json")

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

DOM_PROBE = """(() => {
  const brands = %s;
  const res = {};
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let n;
  while ((n = walker.nextNode())) {
    const s = n.nodeValue || "";
    for (const b of brands) {
      if (s.indexOf(b) !== -1) {
        let el = n.parentElement, name = '', x = null, y = null;
        if (el) {
          el = el.closest('[class]') || el;
          name = el.className || '';
          const r = el.getBoundingClientRect();
          x = Math.round(r.x); y = Math.round(r.y);
        }
        if (!res[b] || (res[b].x < 200 && x >= 200)) {
          res[b] = {cls: String(name).slice(0, 60), x: x, y: y,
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
        return {"error": "CDP %d 无页面" % PORT}
    ws = websocket.create_connection(tab["webSocketDebuggerUrl"], timeout=90)
    m = 1
    try:
        cdp(ws, m, "Page.navigate", {"url": "https://yuanbao.tencent.com/chat"}); m += 1
        ready = False
        for _ in range(14):
            time.sleep(2)
            ok = ev(ws, m, "!!document.querySelector('[contenteditable=\"true\"]')"); m += 1
            if ok:
                ready = True
                break
        time.sleep(2)
        ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\\\"true\\\"]'); if(!ed) return 'no'; ed.focus(); document.execCommand('insertText', false, %s); return 'typed'; })()" % json.dumps(query)); m += 1
        time.sleep(1.5)
        typed = ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\\\"true\\\"]'); return ed ? (ed.innerText||'').slice(0,60) : 'no'; })()"); m += 1
        ev(ws, m, "(() => { const ed=document.querySelector('[contenteditable=\\\"true\\\"]'); if(!ed) return 'no'; ed.focus(); ed.dispatchEvent(new KeyboardEvent('keydown',{key:'Enter',code:'Enter',keyCode:13,which:13,bubbles:true,cancelable:true})); return 'enter'; })()"); m += 1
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
            if len(t) < 160 and any(w in t for w in QUOTA_WORDS):
                break
        quota = len(t) < 160 and any(w in t for w in QUOTA_WORDS)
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
                "editor_ready": ready, "typed": typed, "quota_exceeded": quota,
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
                      "blen": r.get("body_len"), "quota": r.get("quota_exceeded"),
                      "ready": r.get("editor_ready"),
                      "hits": list((r.get("body_hits") or {}).keys()),
                      "dom": r.get("dom_locate"), "err": r.get("error")}, ensure_ascii=False), flush=True)
    if r.get("quota_exceeded"):
        for j, (aid2, q2) in enumerate(QUERIES[i:], i + 1):
            results.append({"article_id": aid2, "platform": "yuanbao", "query": q2,
                            "quota_exceeded": True, "body_hits": {}, "body_len": 0,
                            "note": "未执行：前序撞匿名配额上限"})
        break
    time.sleep(2)

with open(OUT, "w") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)
print("WROTE", OUT, len(results))
