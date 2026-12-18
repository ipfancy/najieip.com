#!/usr/bin/env python3
"""修 12-19 元宝 q1 误入：原记录是首页（未生成回答，hits=侧边栏登录名），换为重试结果并重算 stats"""
import json, os, sqlite3

DB = "/Users/ziganghe/wiki/database/content.db"
SI = "/Users/ziganghe/wiki/najieip-verify/site-inbox"
retry = json.load(open(SI + "/geo-yuanbao-1219-q1retry.json"))
con = sqlite3.connect(DB)
cur = con.cursor()

cur.execute("""SELECT id FROM geo_checks WHERE article_id='ART-2026-0146'
               AND platform='yuanbao' AND query_text=? AND check_date='2026-12-19'""", (retry["query"],))
row = cur.fetchone()
print("old row id:", row)
cur.execute("""DELETE FROM geo_checks WHERE article_id='ART-2026-0146' AND platform='yuanbao'
               AND query_text=? AND check_date='2026-12-19'""", (retry["query"],))
note = ("答对第24条四种情形并把宽限期称「窄口子」；额外指出例外只救中国案子、救不了欧洲/海外（我方文章未覆盖=补稿清单）；无署名")
cur.execute("""INSERT INTO geo_checks (article_id, platform, query_text, check_date, found,
               source_url, rank_position, snippet, citation_level, competitor_found, notes)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            ("ART-2026-0146", "yuanbao", retry["query"], "2026-12-19", 0, None, None,
             retry["body_head"][:400], "none", None, note))

for aid in ("ART-2026-0146", "ART-2026-0147", "ART-2026-0148"):
    cur.execute("SELECT count(*), coalesce(sum(found),0) FROM geo_checks WHERE article_id=?", (aid,))
    tot, fd = cur.fetchone()
    rate = round(fd / tot, 4) if tot else 0.0
    cur.execute("""UPDATE geo_article_stats SET total_checks=?, total_found=?, citation_rate=?,
                   last_check_date='2026-12-19', trend=? WHERE article_id=?""",
                (tot, fd, rate, "stable" if tot > 6 else "new", aid))
    print(aid, tot, fd, rate)

con.commit()
cur.execute("SELECT count(*), coalesce(sum(found),0) FROM geo_checks WHERE platform IN ('metaso','yuanbao')")
print("累计:", cur.fetchone())
cur.execute("SELECT article_id, platform, count(*), sum(found) FROM geo_checks WHERE check_date='2026-12-19' GROUP BY 1,2")
for r in cur.fetchall():
    print(r)
con.close()
