#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 resources.html —— 全球知识产权官方资源导航

数据: data/ip_resources.json（手工维护条目）
      data/ip_resources_status.json（check_ip_resources.py 生成，可选）
用法: python3 scripts/gen_resources_page.py
"""
import json
import html
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CANON = "https://najieip.com/resources.html"

CAT_ORDER = [
    "国际组织与全球数据库",
    "主要国家／地区专利与商标局",
    "聚合检索与免费工具",
    "法规、判例与政策",
    "商业数据平台（需订阅）",
]

CAT_NOTE = {
    "国际组织与全球数据库": "条约、国际注册与全球检索的源头数据。",
    "主要国家／地区专利与商标局": "各国主管机关官网，查询案件状态、公告与官费以此为准。",
    "聚合检索与免费工具": "一次检索多国数据，适合初筛；正式核对仍回各国官网。",
    "法规、判例与政策": "法规原文与判例来源，撰写文书时引用前先核现行有效版本。",
    "商业数据平台（需订阅）": "付费平台，本站不代为背书；选择前先核数据来源与更新频率。",
}


def main():
    items = json.load(open(os.path.join(ROOT, "data/ip_resources.json"), encoding="utf-8"))
    st_path = os.path.join(ROOT, "data/ip_resources_status.json")
    st = json.load(open(st_path, encoding="utf-8")) if os.path.exists(st_path) else {}
    smap = {x["url"]: x for x in st.get("items", [])}

    by = {}
    for it in items:
        by.setdefault(it["cat"], []).append(it)

    sections = []
    for cat in CAT_ORDER:
        rows = by.get(cat, [])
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
                f'<td>{html.escape(it["org"])}</td><td>{html.escape(it["note"])}</td>'
                f'<td class="st"><span style="color:{color}" title="{stt or "未校验"}">{mark}</span></td></tr>'
            )
        sections.append(
            f'<h2>{html.escape(cat)}</h2>\n<p class="catnote">{html.escape(CAT_NOTE.get(cat, ""))}</p>\n'
            '<table class="res">\n<thead><tr><th>名称 / 地址</th><th>主办</th><th>用途</th><th>状态</th></tr></thead>\n<tbody>\n'
            + "\n".join(trs) + "\n</tbody>\n</table>"
        )

    ld = {
        "@context": "https://schema.org",
        "@type": "CollectionPage",
        "name": "全球知识产权官方资源导航 — 纳杰・爱普纳杰・觅理",
        "url": CANON,
        "description": "WIPO、CNIPA、USPTO、EPO、EUIPO、JPO、KIPO 等知识产权官方数据库与检索入口，按国际组织、各国专利商标局、聚合检索、法规判例、商业平台分类，每周自动校验链接。",
        "publisher": {"@type": "Organization", "name": "纳杰体系（纳杰・爱普纳杰・觅理）", "url": "https://najieip.com/"},
        "mainEntity": {
            "@type": "ItemList",
            "numberOfItems": len(items),
            "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": it["name"], "url": it["url"]}
                for i, it in enumerate(items)
            ],
        },
    }

    checked = st.get("checked_at", "—")
    total = st.get("total", len(items))
    ok = st.get("ok", "—")
    blocked = st.get("blocked", "—")
    unv = st.get("unverified", "—")

    doc = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="description" content="全球知识产权官方资源导航：WIPO、CNIPA、USPTO、EPO、EUIPO、JPO、KIPO 等 {total} 个官方数据库与检索入口，按国际组织、各国专利商标局、聚合检索、法规判例、商业平台分类，每周自动校验链接可用性。">
<title>全球知识产权官方资源导航 — 纳杰・爱普纳杰・觅理</title>
<link rel="canonical" href="{CANON}">
<link rel="alternate" hreflang="zh-CN" href="https://najieip.com/resources.html">
<link rel="alternate" hreflang="en" href="https://najieip.com/en/resources.html">
<link rel="alternate" hreflang="x-default" href="https://najieip.com/resources.html">
<meta property="og:title" content="全球知识产权官方资源导航 — 纳杰・爱普纳杰・觅理">
<meta property="og:description" content="WIPO、CNIPA、USPTO、EPO、EUIPO、JPO、KIPO 等 {total} 个官方数据库与检索入口，按类目整理，每周自动校验。">
<meta property="og:image" content="https://najieip.com/assets/og-najie.png">
<meta property="og:url" content="{CANON}">
<meta property="og:type" content="website">
<meta name="keywords" content="WIPO,PATENTSCOPE,Madrid Monitor,CNIPA,USPTO,EPO,Espacenet,EUIPO,JPO,KIPO,专利检索,商标查询,知识产权数据库,官方检索入口">
<script type="application/ld+json">
{json.dumps(ld, ensure_ascii=False, indent=1)}
</script>
<style>
:root {{ --primary:#1F4E79; --accent:#C0A060; --text:#333; --text-light:#666; --bg:#F8F9FA; --white:#fff; }}
* {{ margin:0; padding:0; box-sizing:border-box; }}
body {{ font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei","Noto Sans SC",sans-serif; color:var(--text); line-height:1.9; background:var(--bg); }}
header {{ background:var(--primary); padding:20px 48px; text-align:center; }}
header a {{ color:var(--white); text-decoration:none; font-size:24px; font-weight:900; letter-spacing:2px; }}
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
.st {{ text-align:center; white-space:nowrap; font-size:13px; }}
.legend {{ font-size:12px; color:var(--text-light); }}
footer {{ background:#1a1a2e; color:rgba(255,255,255,0.6); padding:32px; text-align:center; font-size:13px; margin-top:60px; line-height:2; }}
footer a {{ color:var(--accent); text-decoration:none; }}
@media (max-width:640px) {{ header {{ padding:16px 20px; }} .container {{ padding:26px 14px; }} h1 {{ font-size:24px; }} table.res {{ font-size:13px; }} table.res th:nth-child(2), table.res td:nth-child(2) {{ display:none; }} }}
</style>
<meta name="twitter:card" content="summary_large_image">
</head>
<body>
<header><a href="/">纳杰体系 — 纳杰・爱普纳杰・觅理</a></header>

<div class="container">
  <h1>全球知识产权官方资源导航</h1>
  <p class="subtitle">{total} 个官方与常用入口 · 按类目整理 · 每周自动校验</p>

  <div class="card">
    <p style="margin-bottom:8px;">查商标、查专利、核法律状态，第一步都是找对源头。本页把 WIPO 与主要国家／地区专利商标局、聚合检索与法规判例入口整理在一处，供客户与团队直接引用。</p>
    <p style="margin-bottom:8px;"><strong>最近校验</strong>：{html.escape(str(checked))} ｜ 共 {total} 条 ｜ 正常 {ok} ｜ 对自动访问受限 {blocked}（浏览器可正常打开）｜ 本机不可达 {unv}</p>
    <p class="legend">状态图例：<span style="color:#2e7d32">●</span> 正常　<span style="color:#b26a00">◐</span> 自动访问受限（需浏览器）　<span style="color:#888">○</span> 本机不可达　<span style="color:#c62828">✕</span> 异常</p>
  </div>

  {chr(10).join('  ' + s for s in sections).replace(chr(10), chr(10) + '  ')}

  <div class="card" style="margin-top:34px;">
    <h2 style="margin-top:0;font-size:17px;border-left-width:3px;">使用说明</h2>
    <ul style="margin:6px 0 0 1.2em;">
      <li>本页链接均指向第三方官方网站或平台，内容以该网站为准；本站不代为背书，亦不对其可用性承担责任。</li>
      <li>标注「需订阅」的为付费平台，收录仅为便于比对，不代表推荐。</li>
      <li>链接可用性由 <code>scripts/check_ip_resources.py</code> 每周自动探测并写入 <code>data/ip_resources_status.json</code>；发现异常请在 <a href="mailto:collection@najieip.com">collection@najieip.com</a> 告知，或 <a href="https://github.com/ipfancy/najieip.com/issues" target="_blank" rel="noopener">提交 issue</a>。</li>
      <li>最后生成：{html.escape(str(checked))}。</li>
    </ul>
  </div>
</div>

<footer>
  <p>北京纳杰知识产权代理有限公司 &nbsp;|&nbsp; 北京爱普纳杰专利代理事务所（特殊普通合伙） &nbsp;|&nbsp; 北京觅理律师事务所</p>
  <p><a href="/">首页</a> · <a href="/najie/">纳杰</a> · <a href="/aipunajie/">爱普纳杰</a> · <a href="/mili/">觅理</a> · <a href="/credentials.html">资质公示</a> · <a href="/about.html">机构介绍</a> · <a href="/facts.html">机构事实</a></p>
  <p>collection@najieip.com · 010-65150974 · 13911268604</p>
</footer>
<script defer src="https://licta.bjnajie.com/pixel.js"></script>
</body>
</html>
"""
    out = os.path.join(ROOT, "resources.html")
    open(out, "w", encoding="utf-8").write(doc)
    print("wrote", out, len(doc))


if __name__ == "__main__":
    main()
