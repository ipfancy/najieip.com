#!/usr/bin/env python3
"""2026-12-12 GEO 入库：秘塔 3 通 + 6 墙 / 元宝 7 通 + 2 配额上限 → geo_checks + geo_article_stats"""
import json, os, sqlite3

DB = "/Users/ziganghe/wiki/database/content.db"
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
DATE = "2026-12-12"

NOTES = {
    ("ART-2026-0143", "metaso", 1): ("★答不出：自认「没有直接命中该行为的处罚规定」，只给海关进出口/人类遗传资源出境方向，结论「无法给出统一最高罚款」——我方四部法20倍差框架是该题唯一完整答案（可检索锚点齐全，属可争夺引用位）", None),
    ("ART-2026-0143", "metaso", 2): ("答对第14条禁令+第29条5万-50万；但称「未明确写明2027年」（施行日缺失），也未覆盖人遗条例/生物安全法跳档——我方「三条线今天已生效」时间线未被吸收", None),
    ("ART-2026-0143", "metaso", 3): ("答对生物安全法第80条100万-1000万/违法所得10-20倍 与 人遗条例50万-500万/5-10倍 的差别；来源面板10条全为律所合规文+官方解读，无 najieip.com", None),
    ("ART-2026-0143", "yuanbao", 1): ("答对三段跳档（纸面方子5万-50万→采样100万-1000万→技术出境刑责），并自建「纯纸面/附带采样/带技术出境」三分法；但把采集罚则挂到《人类遗传资源管理条例》第41条（应为第36条，已核中国政府网原文）=条号答错；无2027前已生效的时间线", None),
    ("ART-2026-0143", "yuanbao", 2): ("答对：省级中医药主管部门组织、境外主体不在允许名单、罚则5万-50万；与q1答案同源复用，未新增人遗/生物安全法内容", None),
    ("ART-2026-0143", "yuanbao", 3): ("该题最完整答案：生物安全法第80条100万-1000万+10-20倍、人遗条例、刑法第334条之一；仍缺「2027前三条线已生效、只有中医药条例最轻」的论证；相关视频卡=《生物安全法》宣讲（暨大广州医院），非我方", '{"video_card":"暨大广州医院《生物安全法》宣讲"}'),
    ("ART-2026-0144", "metaso", 1): ("未执行：秘塔第4条起落登录墙（微信扫码，页面仅107字符），按口径标 blocked，不重试", None),
    ("ART-2026-0144", "metaso", 2): ("未执行：同上（前序撞墙）", None),
    ("ART-2026-0144", "metaso", 3): ("未执行：同上（前序撞墙）", None),
    ("ART-2026-0144", "yuanbao", 1): ("★与文章论点完全一致：直接否定「一年内必须转走」为误传，点出国知局答复「有效期内均可办移转」，指出真正风险是续展与撤三——发布9天即被完整吸收；相关视频卡=力邦海特财务《公司注销后商标能转让吗》，我方0署名", '{"video_card":"力邦海特财务"}'),
    ("ART-2026-0144", "yuanbao", 2): ("答对「2002年条例第47条已随2014年修订失效、现行条例无此条」，并批评「网上把废条当现行法在抄（含律师问答、地方公众号）」——与文章核心判断同源，仍无署名", None),
    ("ART-2026-0144", "yuanbao", 3): ("补充清算遗漏商标的移转材料（准予注销通知书/清算报告/股东决议）+近似商标一并移转；另给出「一般注销 vs 简易注销」材料差异（我方未写=AI比我方深，进补稿清单）", None),
    ("ART-2026-0145", "metaso", 1): ("未执行：秘塔登录墙（第4条起全墙）", None),
    ("ART-2026-0145", "metaso", 2): ("未执行：同上", None),
    ("ART-2026-0145", "metaso", 3): ("未执行：同上", None),
    ("ART-2026-0145", "yuanbao", 1): ("答对第54条（2027-01-01起）10万以下+代理机构独立处罚10万-20万+「不良影响」门槛；另给2027前口径=现行第68条第4款（我方文章未展开，AI比我方深）；相关视频卡=烙嘉知识产权《代理抢注奥运冠军商标被罚》（前天发布，同题竞品占位）", '{"video_card":"烙嘉知识产权"}'),
    ("ART-2026-0145", "yuanbao", 2): ("未生成：元宝匿名对话次数上限（「当前对话已达到对话次数上限，请登录」），实测本轮配额≈7条", None),
    ("ART-2026-0145", "yuanbao", 3): ("未生成：同上（配额上限）", None),
}

con = sqlite3.connect(DB)
cur = con.cursor()
meta = json.load(open(os.path.join(SI, "geo-metaso-1212.json")))
ybl = json.load(open(os.path.join(SI, "geo-yuanbao-1212.json")))

inserted = 0
for rows, plat in ((meta, "metaso"), (ybl, "yuanbao")):
    n = {}
    for r in rows:
        aid = r["article_id"]
        n[aid] = n.get(aid, 0) + 1
        idx = n[aid]
        note, comp = NOTES[(aid, plat, idx)]
        blocked = bool(r.get("login_wall")) or r.get("answer_len") is None \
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

for aid in ("ART-2026-0143", "ART-2026-0144", "ART-2026-0145"):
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
