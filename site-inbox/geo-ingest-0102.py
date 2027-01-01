#!/usr/bin/env python3
"""2027-01-02 GEO 入库：秘塔 9/9 + 元宝 9/9 → geo_checks + geo_article_stats"""
import json, os, sqlite3

DB = "/Users/ziganghe/wiki/database/content.db"
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
DATE = "2027-01-02"

NOTES = {
    ("ART-2026-0152", "metaso", 1): "答对：新法异议期2个月（第三十六条）+ 公告日衔接边界（2027-01-01 前公告仍3个月）；与我方法释22号第8条同结论但未给第8条条号；来源8条全为自媒体解读，0 najieip.com",
    ("ART-2026-0152", "metaso", 2): "答对：法释22号 2026-09 征求意见（截止10-28）、12-21 审委会第1990次会议通过、2027-01-01 施行、废止法释〔2002〕1号与〔2014〕4号；来源首条为最高法发布稿 → 权威来源挤压（官方原文占位）",
    ("ART-2026-0152", "metaso", 3): "★答错（两处）：把无效宣告锚点说成「无效宣告申请或行政行为发生时」，且称旧法是「2013年修订版，2014-05-01施行」（应为2019年修正）；法释22号第3条口径是「作出决定时施行的商标法」并分四种情形（初审公告/驳回复审决定/准予注册决定/核准注册决定）→ 来源含2013年新旧衔接通知，属串旧规则",
    ("ART-2026-0153", "metaso", 1): "★★答旧法（最强可争夺位）：称「自商标局收到注销申请之日起终止」并断言『官方权威口径（商标法实施条例及指南）明确…应以此为准』——2027-01-01 起新法第48条改为「自注销公告之日起终止」；来源全为旧指南/旧问答/注销公告页",
    ("ART-2026-0153", "metaso", 2): "答对且细：旧法第50条三种情形 → 新法第49条只留主动申请注销；并提「商标局曾答复旧法不适用主动注销」；与我方核心论点同，无署名",
    ("ART-2026-0153", "metaso", 3): "答对：区分现行（仍1年）与新法（取消期满不续展那一档）；与我方一致",
    ("ART-2026-0154", "metaso", 1): "★条号答旧：引《专利法实施细则》第八十四条（2010版旧编号），现行 2023 修订细则是第一百零一条；结论与「终止后继续标注=假冒专利」一致；来源为实施细则页+国知局办案指南（官方文本占位）",
    ("ART-2026-0154", "metaso", 2): "答对：第68条两档（违法所得5倍以下 / 无违法所得或不足5万时25万以下），说明是「可以处」非必罚；与我方一致",
    ("ART-2026-0154", "metaso", 3): "答对但条号旧：引「实施细则第八十四条第二款」库存销售豁免（现行为第一百零一条第二款）；与我方一致",
    ("ART-2026-0152", "yuanbao", 1): "答对：二个月 + 公告日边界（2027-01-01 前公告按旧法3个月），补起算点与节假日顺延；与我方一致，无署名",
    ("ART-2026-0152", "yuanbao", 2): "答对且细：12-21 审委会第1990次会议通过、12-28 公布、2027-01-01 施行、同时废止法释〔2002〕1号/〔2014〕4号；无署名",
    ("ART-2026-0152", "yuanbao", 3): "★吸收度高且更准：给「实体从旧（看核准注册时）、程序从新（看裁定/决定作出时）」+ CNIPA 第712号办法第2条分情形 + 举例（2020年核准注册→实体审2019版）；比秘塔答对（秘塔答错）→ 平台分化：行政端口径被 AI 讲得比我方更细（我方只讲法院端法释22号第3条四情形）",
    ("ART-2026-0153", "yuanbao", 1): "答对并给新旧对照表：旧条例口径「收到申请之日起终止」vs 新法第48条「注销公告之日起终止」；与我方核心论点一致（与秘塔同题答旧法形成对照）",
    ("ART-2026-0153", "yuanbao", 2): "答对：引第49条原文 + 仅限主动申请注销（部分注销按被注销核定商品定隔离范围）；与我方一致",
    ("ART-2026-0153", "yuanbao", 3): "答对：按 2027-01-02 已生效新法，期满不续展不再有1年隔离；并区分旧法时期已注销的适用旧法第50条",
    ("ART-2026-0154", "yuanbao", 1): "答对：引细则第一百零一条（2023修订）+ 明确「过期前合法印好的库存货过期后继续卖」不按假冒专利；与我方一致，无署名",
    ("ART-2026-0154", "yuanbao", 2): "答对：第68条原文两档，25万是无违法所得/违法所得≤5万时的上限；来源含全国人大常委会公报；与我方一致",
    ("ART-2026-0154", "yuanbao", 3): "答对：引细则第一百零一条第二款库存销售豁免；与我方一致",
}

con = sqlite3.connect(DB)
cur = con.cursor()
meta = json.load(open(os.path.join(SI, "geo-metaso-0102.json")))
ybl = json.load(open(os.path.join(SI, "geo-yuanbao-0102.json")))

inserted = 0
for rows, plat in ((meta, "metaso"), (ybl, "yuanbao")):
    n = {}
    for r in rows:
        aid = r["article_id"]
        n[aid] = n.get(aid, 0) + 1
        idx = n[aid]
        note = NOTES[(aid, plat, idx)]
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
            (aid, plat, r["query"], DATE, found, None, None, snippet, level, None, note))
        inserted += 1

for aid in ("ART-2026-0152", "ART-2026-0153", "ART-2026-0154"):
    cur.execute("SELECT count(*), coalesce(sum(found),0) FROM geo_checks WHERE article_id=? AND platform IN ('metaso','yuanbao')", (aid,))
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

# mark pending placeholders as executed (annotate notes only, keep as historical placeholder rows)
cur.execute("UPDATE geo_checks SET notes = notes || ' | 已执行 2027-01-02' WHERE platform='pending' AND check_date='2027-01-02'")

con.commit()
cur.execute("SELECT count(*), coalesce(sum(found),0) FROM geo_checks WHERE platform IN ('metaso','yuanbao')")
print("累计(metaso+yuanbao):", cur.fetchone())
cur.execute("SELECT platform, count(*), coalesce(sum(found),0) FROM geo_checks WHERE check_date=? GROUP BY platform", (DATE,))
print("本日:", cur.fetchall())
con.close()
print("INSERTED", inserted)
