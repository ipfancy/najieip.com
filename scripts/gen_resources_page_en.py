#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 en/resources.html — Global IP Resources (English version)

数据: data/ip_resources_en.json ；状态: data/ip_resources_status.json
用法: python3 scripts/gen_resources_page_en.py
"""
import json
import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = "https://najieip.com/en/resources.html"

CATS = [
    ("国际组织与全球数据库", "International organizations & global databases",
     "Treaties, international registrations and worldwide search."),
    ("主要国家／地区专利与商标局", "National and regional IP offices",
     "Official registers — status, gazettes and fees are governed by these sites."),
    ("聚合检索与免费工具", "Aggregated search & free tools",
     "One search across many offices — good for screening; confirm with the office."),
    ("法规、判例与政策", "Laws, case law & policy",
     "Primary sources; check the current version before citing."),
    ("商业数据平台（需订阅）", "Commercial platforms (subscription)",
     "Paid platforms listed for comparison only; no endorsement."),
]


def main():
    items = json.load(open(os.path.join(ROOT, "data/ip_resources_en.json"), encoding="utf-8"))
    st_path = os.path.join(ROOT, "data/ip_resources_status.json")
    st = json.load(open(st_path, encoding="utf-8")) if os.path.exists(st_path) else {}
    smap = {x["url"]: x for x in st.get("items", [])}
    by = {}
    for it in items:
        by.setdefault(it["cat"], []).append(it)

    secs = []
    for key, title, note in CATS:
        rows = by.get(key, [])
        if not rows:
            continue
        trs = []
        for it in rows:
            s = smap.get(it["url"], {})
            stt = s.get("status", "")
            mark = {"ok": "●", "blocked": "◐", "unverified": "○", "bad": "✕"}.get(stt, "")
            color = {"ok": "#2e7d32", "blocked": "#b26a00", "unverified": "#888", "bad": "#c62828"}.get(stt, "#bbb")
            trs.append(
                f'<tr><td><a href="{html.escape(it["url"])}" target="_blank" rel="noopener">{html.escape(it["name"])}</a>'
                f'<div class="u">{html.escape(it["url"].replace("https://", "").rstrip("/"))}</div></td>'
                f'<td>{html.escape(it["note"])}</td><td class="st"><span style="color:{color}" title="{stt or "not checked"}">{mark}</span></td></tr>'
            )
        secs.append(
            f'<h2>{html.escape(title)}</h2>\n<p class="catnote">{html.escape(note)}</p>\n'
            '<table class="res">\n<thead><tr><th>Name / URL</th><th>What it is for</th><th>Status</th></tr></thead>\n<tbody>\n'
            + "\n".join(trs) + "\n</tbody>\n</table>"
        )

    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "Global IP Resources — Najie · AipNajie · Mili",
        "url": CANON,
        "inLanguage": "en",
        "description": "Official IP databases and search entry points: WIPO, CNIPA, USPTO, EPO, EUIPO, JPO, KIPO and more — grouped by category, links checked automatically every week.",
        "publisher": {"@type": "Organization", "name": "Najie IP Group (Najie · AipNajie · Mili)", "url": "https://najieip.com/"},
        "mainEntity": {"@type": "ItemList", "numberOfItems": len(items),
                       "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": it["name"], "url": it["url"]}
                                           for i, it in enumerate(items)]},
    }
    checked = st.get("checked_at", "—")
    total = st.get("total", len(items))

    doc = f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="Global IP resources: {total} official databases and search entry points — WIPO, CNIPA, USPTO, EPO, EUIPO, JPO, KIPO and more. Grouped by category; links checked automatically every week.">
<title>Global IP Resources — Najie · AipNajie · Mili</title>
<link rel="canonical" href="{CANON}">
<link rel="alternate" hreflang="zh-CN" href="https://najieip.com/resources.html">
<link rel="alternate" hreflang="en" href="{CANON}">
<link rel="alternate" hreflang="x-default" href="https://najieip.com/resources.html">
<meta property="og:title" content="Global IP Resources — Najie · AipNajie · Mili">
<meta property="og:description" content="{total} official IP databases and search entry points, grouped by category, links checked weekly.">
<meta property="og:image" content="https://najieip.com/assets/og-najie.png">
<meta property="og:url" content="{CANON}">
<meta property="og:type" content="website">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
<style>
:root {{ --primary:#1F4E79; --accent:#C0A060; --text:#333; --text-light:#666; --bg:#F8F9FA; --white:#fff; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,"Helvetica Neue",Arial,"PingFang SC",sans-serif; color:var(--text); line-height:1.8; background:var(--bg); }}
header {{ background:var(--primary); padding:20px 48px; text-align:center; }}
header a {{ color:var(--white); text-decoration:none; font-size:22px; font-weight:800; letter-spacing:1px; }}
.container {{ max-width:1040px; margin:0 auto; padding:40px 24px; }}
h1 {{ font-size:30px; color:var(--primary); text-align:center; margin-bottom:6px; }}
.subtitle {{ text-align:center; color:var(--text-light); font-size:15px; margin-bottom:26px; }}
h2 {{ font-size:20px; color:var(--primary); margin:38px 0 4px; padding-left:12px; border-left:4px solid var(--accent); }}
.catnote {{ color:var(--text-light); font-size:13px; margin:0 0 10px 16px; }}
.card {{ background:var(--white); border-radius:12px; padding:20px 24px; box-shadow:0 2px 14px rgba(0,0,0,0.06); margin:18px 0; font-size:14px; }}
table.res {{ width:100%; border-collapse:collapse; background:var(--white); font-size:14px; border-radius:10px; overflow:hidden; }}
table.res th {{ background:#eef3f8; color:var(--primary); text-align:left; padding:8px 12px; font-weight:700; }}
table.res td {{ padding:8px 12px; border-bottom:1px solid #eef1f5; vertical-align:top; }}
table.res td a {{ color:var(--primary); font-weight:600; text-decoration:none; }}
table.res td a:hover {{ text-decoration:underline; }}
.u {{ color:#98a2ad; font-size:11px; word-break:break-all; }}
.st {{ text-align:center; white-space:nowrap; }}
.legend {{ font-size:12px; color:var(--text-light); }}
footer {{ background:#1a1a2e; color:rgba(255,255,255,0.6); padding:32px; text-align:center; font-size:13px; margin-top:60px; line-height:2; }}
footer a {{ color:var(--accent); text-decoration:none; }}
@media (max-width:640px) {{ header {{ padding:16px 20px; }} .container {{ padding:26px 14px; }} h1 {{ font-size:24px; }} table.res {{ font-size:13px; }} }}
</style>
</head>
<body>
<header><a href="/en/">Najie · AipNajie · Mili</a></header>

<div class="container">
  <h1>Global IP Resources</h1>
  <p class="subtitle">{total} official and commonly used entry points · grouped by category · checked weekly</p>

  <div class="card">
    <p style="margin-bottom:8px;">Where to look first: WIPO and the national/regional IP offices, then aggregated search and primary-law sources. This page collects them in one place for clients and our own team.</p>
    <p style="margin-bottom:8px;"><strong>Last checked</strong>: {html.escape(str(checked))} · {total} links · checked by our own weekly script.</p>
    <p class="legend">Legend: <span style="color:#2e7d32">●</span> reachable　<span style="color:#b26a00">◐</span> automated access restricted (open in browser)　<span style="color:#888">○</span> not reachable from our test network　<span style="color:#c62828">✕</span> problem</p>
  </div>

  {(chr(10) + "  ").join(secs).replace(chr(10), chr(10) + "  ")}

  <div class="card" style="margin-top:34px;">
    <h2 style="margin-top:0;font-size:17px;border-left-width:3px;">Notes</h2>
    <ul style="margin:6px 0 0 1.2em;">
      <li>All links point to third-party official or commercial sites; their content governs. We do not endorse commercial platforms.</li>
      <li>Links marked subscription are listed for comparison only.</li>
      <li>Link health is checked by <code>scripts/check_ip_resources.py</code>; the result is <code>data/ip_resources_status.json</code>. Report a problem to <a href="mailto:collection@najieip.com">collection@najieip.com</a>.</li>
      <li>Chinese version: <a href="/resources.html">najieip.com/resources.html</a></li>
    </ul>
  </div>
</div>

<footer>
  <p>Beijing Najie IP Agency · AipNajie Patent Firm · Beijing Mili Law Firm</p>
  <p><a href="/en/">Home</a> · <a href="/resources.html">中文版</a> · <a href="/en/najie/">Najie</a> · <a href="/en/aipunajie/">AipNajie</a> · <a href="/en/mili/">Mili</a></p>
  <p>collection@najieip.com · 010-65150974</p>
</footer>
<script defer src="https://licta.bjnajie.com/pixel.js"></script>
</body>
</html>
"""
    out = os.path.join(ROOT, "en/resources.html")
    open(out, "w", encoding="utf-8").write(doc)
    print("wrote", out, len(doc))


if __name__ == "__main__":
    main()
