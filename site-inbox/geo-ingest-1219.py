#!/usr/bin/env python3
"""2026-12-19 GEO 入库：秘塔 9/9 + 元宝 9/9（q1 重试补齐）→ geo_checks + geo_article_stats"""
import json, os, sqlite3

DB = "/Users/ziganghe/wiki/database/content.db"
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
DATE = "2026-12-19"

NOTES = {
    ("ART-2026-0146", "metaso", 1): ("答对第24条并给出三种情形（漏「紧急状态」条款=旧法口径）；未提「申请时声明+自申请日起2个月提交展出证明」，未提国际展览局注册/认可标准", None),
    ("ART-2026-0146", "metaso", 2): ("答全四种情形（含2021年新增紧急状态），注明六个月从申请日/优先权日往前推；未及声明与展出证明时限", None),
    ("ART-2026-0146", "metaso", 3): ("★自认答不出：原话「搜索结果提供了相关参考，但并未完全对应『两个月』这一具体时限」，只给进博会惯例/欧洲专利4个月/补贴参展证明，并反问用户出处——我方「申请时声明+2个月内提交展出证明」正是该空位", None),
    ("ART-2026-0147", "metaso", 1): ("现行法（2019修正）口径：第13条第2款未注册驰名不能跨类；仅在「修法变化」段提到2026修法删去「已经在中国注册」，未给第21条条号与2027-01-01施行日（施行日仍空）", None),
    ("ART-2026-0147", "metaso", 2): ("★条号答错/答旧：明确称「第21条主要涉及商标注册申请的分割、变更等程序性规定」，把未注册驰名商标只挂第13条第2款——完全不知新法第21条；又称司法实践已倾向判赔但未引任何案例", None),
    ("ART-2026-0147", "metaso", 3): ("跨类保护条件答得泛（驰名认定因素+复制摹仿翻译+误导公众），未区分新旧法，未给「先注册才有钱赔」的判断；来源14条全为律所/学术文，无 najieip.com", None),
    ("ART-2026-0148", "metaso", 1): ("答得浅：只谈「正当举证一般不算泄密」+仲裁不公开质证；全程未提《商业秘密保护规定》第15条，未提四道门/上海思某100万驳回/穗海613号仲裁", None),
    ("ART-2026-0148", "metaso", 2): ("引第15条第(四)项原文并解为「免责（豁免）情形」；但未指出第(四)项射程不含劳动仲裁举证（≠向国家机关依法披露）", None),
    ("ART-2026-0148", "metaso", 3): ("泛论原告举证不足（秘密性/价值性/保密性/接触）；未及四道门，也未提穗海仲裁驳回违约金10万+保密津贴1.2万+渠道成本1288元三样", None),
    ("ART-2026-0146", "yuanbao", 1): ("答对第24条四种情形并把宽限期称「窄口子」；额外指出例外只救中国案子、救不了欧洲/海外（我方文章未覆盖=补稿清单）；无署名", None),
    ("ART-2026-0146", "yuanbao", 2): ("答全四种情形+指出旧法（2008版）只有三种；与文章一致", None),
    ("ART-2026-0146", "yuanbao", 3): ("★答对全链条：申请时声明+自申请日起2个月内提交展会组织单位出具的展出证明+国际展览局注册或认可标准+进博会；秘塔同题自认答不出=本周最强平台分化", None),
    ("ART-2026-0147", "yuanbao", 1): ("现行法不能跨类→2027-01-01新法生效后可跨类，时间点与施行日均答对（施行日已被追平）", None),
    ("ART-2026-0147", "yuanbao", 2): ("★答对新法第21条两款+与旧法第13条第2款对照+只写「不予注册并禁止使用」；但反证我方标题：称「不是赢了也拿不到钱」，引最高法入库案例奔富/Penfolds案+深圳中院判赔1250万+第63条；相关视频卡=四川商标注册王春林《商标法第二十一条》（3个月前）", '{"video_card":"四川商标注册王春林"}'),
    ("ART-2026-0147", "yuanbao", 3): ("跨类保护称「适度跨类」+要件；相关视频卡=道可特知产（1周前）；另q4挂智信禾（1周前）同题新法视频→同题视频卡位已被竞品按周跟进", '{"video_card":"道可特知产;智信禾知识产权"}'),
    ("ART-2026-0148", "yuanbao", 1): ("答「通常不算泄密」但理由=法定举证义务+仲裁委非第三方+劳动合同法限违约金——未引第15条（与文章「第15条不是护身符」判断一致）；相关视频卡=北京霍晓辰律师（5个月前）", '{"video_card":"北京霍晓辰律师"}'),
    ("ART-2026-0148", "yuanbao", 2): ("★答对第15条第(四)项全文并称「吹哨人条款」，强调不是「交给政府就免责」有严格前提——吸收准确；但未点明劳动仲裁举证不落入该项", None),
    ("ART-2026-0148", "yuanbao", 3): ("答对三要件+原告举证垮点；相关视频卡=黄继保律师《两个运营离职…索赔100万为什么一分没拿到》（5天前）——同题竞品5天跟进", '{"video_card":"黄继保律师"}'),
}

con = sqlite3.connect(DB)
cur = con.cursor()
meta = json.load(open(os.path.join(SI, "geo-metaso-1219.json")))
ybl = json.load(open(os.path.join(SI, "geo-yuanbao-1219.json")))
# 元宝 q1 首次未生成回答，用重试结果替换
retry = json.load(open(os.path.join(SI, "geo-yuanbao-1219-q1retry.json")))
if ybl[0].get("body_len", 0) < 100 or ybl[0].get("answer_len", 0) < 900:
    retry.update({"article_id": "ART-2026-0146", "platform": "yuanbao"})
    ybl[0] = retry
    print("replaced yb q1 with retry: alen", retry["answer_len"])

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

for aid in ("ART-2026-0146", "ART-2026-0147", "ART-2026-0148"):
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
