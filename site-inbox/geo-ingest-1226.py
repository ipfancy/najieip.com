#!/usr/bin/env python3
"""2026-12-26 GEO 入库：秘塔 9/9 + 元宝 9/9 → geo_checks + geo_article_stats"""
import json, os, sqlite3

DB = "/Users/ziganghe/wiki/database/content.db"
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
DATE = "2026-12-26"

NOTES = {
    ("ART-2026-0149", "metaso", 1): ("答「算的」，依据《发票管理办法》第21条（发票与实际经营业务不符），未及法释〔2024〕4号第十条第一款第（二）项「有实际应抵扣业务超开」的司法解释落点；未提凉山木业320份/内丘10,267份两份对照", None),
    ("ART-2026-0149", "metaso", 2): ("★数额标准答错：表内写「虚开税款30万（数额较大）→ 第二档 3-10年」——按法释〔2024〕4号第十一条「数额较大」起点是50万，30万属第一档；把「无法追回税款30万」与「虚开税款30万」两个口径混写；「无法追回300万以上=情节特别严重」答对", None),
    ("ART-2026-0149", "metaso", 3): ("答对第十条第一款第（二）项「有货虚开」并给原文；未提第十条第二款（虚增业绩/融资不骗抵的出口）与(2024)赣08刑终179号；来源9条全为律所/税务自媒体文，无 najieip.com", None),
    ("ART-2026-0150", "metaso", 1): ("★把查询读成「想在答复里加一句话」并给措辞建议（误解题意）——未识别我方论点「答复时把说明书未记载的参数补进权利要求→授权后被无效」", None),
    ("ART-2026-0150", "metaso", 2): ("答对第33条与「原说明书+权利要求书」界定，泛列超范围类型；未引指南5.2.3.2例与细则第七十三条第二款「无效程序中不得修改说明书」", None),
    ("ART-2026-0150", "metaso", 3): ("答对细则第五十七条两个主动修改窗口（提实审请求时/进入实审阶段通知书起3个月）与实用新型外观2个月；与我方一致", None),
    ("ART-2026-0151", "metaso", 1): ("答对「会罚」+细则第十一条与第一百条 10万以下；把「编造专利」笼统归为「非正常申请专利行为」；未及四川12-17九起典型案例、未及国知发运字〔2026〕13号双处罚双通报", None),
    ("ART-2026-0151", "metaso", 2): ("引第十一条原文并注2023修订/2024-01-20施行；未及第一百条处罚对象（申请人或专利权人）与12-17四川案例", None),
    ("ART-2026-0151", "metaso", 3): ("泛论「代理机构与申请人都可能被罚」+专利代理管理办法「疏于管理」；未及国知局令第77号第八条两条责任链，未及双通报机制", None),
    ("ART-2026-0149", "yuanbao", 1): ("答「多出来的那部分行政上一定算虚开发票、刑事看骗抵目的」，引《发票管理办法》第21条 + 法释〔2024〕4号；相关视频卡=李军律师团队-南京大成（3周前）同题虚开；无署名", '{"video_card":"李军律师团队-南京大成"}'),
    ("ART-2026-0149", "yuanbao", 2): ("答对三档刑期+「提起公诉前无法追回的税款」与「虚开税款」两概念区分；第一档起点写≥10万、30/300万落情节档，与我方一致；无凉山/内丘案对照、无(2024)赣08刑终179号", None),
    ("ART-2026-0149", "yuanbao", 3): ("引法释〔2024〕4号第十条第一款第（二）项原文并称「有货虚开」核心条款；与我方一致；未提第十条第二款出口", None),
    ("ART-2026-0150", "yuanbao", 1): ("★同秘塔：把查询读成「想在审查意见答复里加一句稳定性表述」并给话术建议（误解题意），我方「补参数→授权后被无效」论点未被触及", None),
    ("ART-2026-0150", "yuanbao", 2): ("★吸收度高：明确给出「原说明书只写『较高温度』→ 改成『高于40℃』→ 超范围」= 指南5.2.3.2(2)例子（与我方同源）+ 补实验数据原则上超；未引条号5.2.3.2、未提细则73条第2款；相关视频卡=盛峰律师《专利分案，别踩「超范围」的红线》（2个月前）", '{"video_card":"盛峰律师"}'),
    ("ART-2026-0150", "yuanbao", 3): ("答对细则57条发明两窗口+实用新型外观2个月；与我方一致；无署名", None),
    ("ART-2026-0151", "yuanbao", 1): ("答对「会被罚 警告+10万以下」，补引《专利法》第20条（诚实信用上位法）+细则11/100；未及四川12-17九起典型案例（3起罚申请人）、未及国知发运字〔2026〕13号", None),
    ("ART-2026-0151", "yuanbao", 2): ("引第十一条原文（2023修订/2024-01-20施行）+第一百条罚则+程序性后果；与我方一致；无署名", None),
    ("ART-2026-0151", "yuanbao", 3): ("★AI 比我方深：引《规范申请专利行为的规定》国知局令第77号第八条分两条责任链 + 专利代理条例第25条 + 代理管理办法第51条 + 停接新业务6-12个月直至吊销 + 5年内不减费；我方只到「双处罚/双通报」→ 进补稿清单", None),
}

con = sqlite3.connect(DB)
cur = con.cursor()
meta = json.load(open(os.path.join(SI, "geo-metaso-1226.json")))
ybl = json.load(open(os.path.join(SI, "geo-yuanbao-1226.json")))

inserted = 0
for rows, plat in ((meta, "metaso"), (ybl, "yuanbao")):
    n = {}
    for r in rows:
        aid = r["article_id"]
        n[aid] = n.get(aid, 0) + 1
        idx = n[aid]
        note, comp = NOTES[(aid, plat, idx)]
        blocked = bool(r.get("login_wall")) or bool(r.get("quota_exceeded")) \
            or r.get("answer_len") is None \
            or (r.get("body_len") is not None and r.get("body_len") < 100)
        hits = r.get("body_hits") or {}
        found = 1 if hits else 0
        level = "indirect" if hits else ("none" if not blocked else None)
        snippet = (r.get("body_head") or "")[:400] if not blocked else ""
        cur.execute(
            """INSERT INTO geo_checks (article_id, platform, query_text, check_date, found,
               source_url, rank_position, snippet, citation_level, competitor_found, notes)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (aid, plat, r["query"], DATE, found, None, None, snippet, level, comp, note))
        inserted += 1

for aid in ("ART-2026-0149", "ART-2026-0150", "ART-2026-0151"):
    cur.execute("SELECT count(*), coalesce(sum(found),0) FROM geo_checks WHERE article_id=?", (aid,))
    tot, fd = cur.fetchone()
    rate = round(fd / tot, 4) if tot else 0.0
    cur.execute("""INSERT INTO geo_article_stats (article_id, total_checks, total_found, citation_rate,
                   best_platform, best_query, last_check_date, trend)
                   VALUES (?,?,?,?,?,?,?,?)
                   ON CONFLICT(article_id) DO UPDATE SET total_checks=excluded.total_checks,
                   total_found=excluded.total_found, citation_rate=excluded.citation_rate,
                   last_check_date=excluded.last_check_date, trend=excluded.trend""",
                (aid, tot, fd, rate, None, None, DATE, "stable" if tot > 6 else "new"))
    print(aid, "checks", tot, "found", fd, "rate", rate)

con.commit()
cur.execute("SELECT count(*), coalesce(sum(found),0) FROM geo_checks WHERE platform IN ('metaso','yuanbao')")
print("累计(metaso+yuanbao):", cur.fetchone())
cur.execute("SELECT platform, count(*) FROM geo_checks WHERE check_date=? GROUP BY platform", (DATE,))
print("本日:", cur.fetchall())
con.close()
print("INSERTED", inserted)
