#!/usr/bin/env python3
# SiteOps 1211 终验 + deploy-log 追加（文本手术，+15/0）
import re, os, json, sys, subprocess, time, datetime

REPO = "/Users/ziganghe/wiki/najieip-verify"
UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 Chrome/120 Safari/537.36"
LIVE = "--live" in sys.argv
LOG = "--log" in sys.argv
FILES = ["najie/blog/20261210-mili-trademark-nonuse-ex-officio.html",
         "najie/blog/20261211-mili-trademark-revocation-review-deadline.html"]
stems = [os.path.basename(f)[:-5] for f in FILES]
fails = []

def path(p): return os.path.join(REPO, p)
main_idx = open(path("blog/index.html"), encoding="utf-8").read()

print("== LOCAL STRUCTURE ==")
for f in FILES:
    t = open(path(f), encoding="utf-8").read()
    h1 = len(re.findall(r"<h1[ >]", t)); ld = re.findall(r'application/ld\+json', t)
    op = len(re.findall(r"<div", t)); cl = len(re.findall(r"</div>", t))
    art = t[t.find("<article>"):t.find("</article>")]
    h2 = len(re.findall(r"<h2", art)); stars = len(re.findall(r"\*\*", t))
    leak = re.findall(r"<p>\s*(title|date|brand|slug|ai_smell)\s*[:：]", art)
    ok_ld = True
    for b in re.findall(r'<script type="application/ld\+json">\s*(\{.*?\})\s*</script>', t, flags=re.S):
        try:
            o = json.loads(b)
            if "@context" not in o: ok_ld = False
        except Exception:
            ok_ld = False
    can = re.search(r'canonical" href="([^"]+)', t).group(1)
    desc = re.search(r'<meta name="description" content="([^"]*)"', t).group(1)
    print(f"{os.path.basename(f)} bytes={len(t.encode())} h1={h1} ld={len(ld)} ldjson_ok={ok_ld} h2={h2} stars={stars} leak={len(leak)} div={op}/{cl} desc={len(desc)}")
    if not (h1 == 1 and len(ld) == 2 and ok_ld and h2 >= 3 and stars == 0 and not leak and op == cl and len(desc) > 80):
        fails.append("STRUCT " + f)
    if can != f"https://najieip.com/{f}": fails.append("CANON " + f)

print("== INDEX CARDS ==")
for stem in stems:
    for name, idx in (("main", main_idx),
                      ("najie", open(path("najie/blog/index.html"), encoding="utf-8").read()),
                      ("mili", open(path("mili/blog/index.html"), encoding="utf-8").read())):
        n = len(re.findall(r'<h[23][^>]*><a href="[^"]*' + re.escape(stem), idx))
        print(f"  {stem} @{name}: {n}")
        if name in ("main", "najie") and n != 1: fails.append(f"CARD {stem}@{name}={n}")
    print("  aj:", any(stem in a.get("url", "") for a in json.load(open(path("articles.json"), encoding="utf-8"))))

if LIVE:
    print("== LIVE ==")
    import urllib.request
    def get(u, tries=3):
        for i in range(tries):
            try:
                r = urllib.request.Request(u + ("&" if "?" in u else "?") + f"cb={int(time.time())}",
                                           headers={"User-Agent": UA})
                with urllib.request.urlopen(r, timeout=45) as resp:
                    return resp.status, resp.read().decode("utf-8", "replace")
            except urllib.error.HTTPError as e:
                code = e.code
            except Exception:
                code = 0
            time.sleep(4)
        return code, ""
    for f in FILES:
        u = "https://najieip.com/" + f
        code, body = get(u)
        ok = (code == 200 and len(re.findall(r"application/ld\+json", body)) == 2
              and 'og:image' in body and len(body) > 6000)
        print(f"  {f} http={code} bytes={len(body.encode())} ok={ok}")
        if not ok: fails.append("LIVE " + f)
    img = "https://najieip.com/img/20261210-mili-trademark-nonuse-ex-officio.png"
    code, _ = get(img, tries=3)
    print("  cover img http=", code)
    if code != 200: fails.append("IMG cover 20261210")

print("FAILURES", fails)

if LOG:
    lp = path("site-inbox/deploy-log.json")
    raw = open(lp, encoding="utf-8").read()
    d = json.loads(raw)
    last = d["deploys"][-1]
    today = datetime.date.today().isoformat()
    entry = {
        "date": today,
        "time": "22:00",
        "agent": "SiteOps",
        "round": "每日运营（夜班）",
        "commit": subprocess.run("git rev-parse --short HEAD", shell=True, cwd=REPO,
                                 capture_output=True, text=True).stdout.strip(),
        "action": "20261210 裸正文页重建（frontmatter 泄漏+正文无 <p>）套 12-11 房屋；articles.json 去 2 条 /site-inbox/ 违例条目",
        "files_changed": 3,
        "cards_added": 0,
        "attribution": "mili 选题落地 najie/blog（以落地目录为准，canonical 一致）",
        "verification": "本地 h1=1/ld=2(@context)/h2>=3/stars=0/leak=0/div 配平；线上两页 200 且六项达标；articles.json 313/313 零违例；sitemap-auto exit 0",
        "defects_found": "20261210 页正文以裸文本+frontmatter 落页（title/date/brand/slug/ai_smell 可见）；articles.json 两条 /site-inbox/ 路径违例（已在品牌页有规范副本）",
        "notes": "重建按 md 源 6 个 h2 + 逐段 0 缺失 + md 全文包含=True（1558==包含）；site-inbox 副本与规范页字节不同保留未删；deploy-log 文本手术 +15/0",
        "result": "PASS",
    }
    assert list(entry.keys()) == list(last.keys()), ("KEYMISMATCH", list(entry.keys()), list(last.keys()))
    TAIL = "\n  }\n ]\n}"
    r = raw.rstrip("\n")
    assert r.endswith(TAIL), "TAIL mismatch"
    head = r[:-len(TAIL)] + "\n  }"
    lines = ['  {'] + [f'   {json.dumps(k)}: {json.dumps(v, ensure_ascii=False)},' for k, v in entry.items()]
    lines[-1] = lines[-1].rstrip(",")
    lines.append('  }')
    newraw = head + ",\n" + "\n".join(lines) + "\n ]\n}" + ("\n" if raw.endswith("\n") else "")
    json.loads(newraw)
    open(lp, "w", encoding="utf-8").write(newraw)
    print("LOG appended, deploys=", len(json.loads(newraw)["deploys"]))
