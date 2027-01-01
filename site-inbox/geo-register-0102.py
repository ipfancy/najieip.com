#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""注册 2027-01-02 周追踪文章 + 查询词到 geo 表。幂等。"""
import sqlite3, os

DB = os.path.expanduser("~/wiki/database/content.db")
TODAY = "2027-01-02"

ARTICLES = [
    ("ART-2026-0152", "2026-12-31", "法释〔2026〕22号：商标法引错一版，答辩意见整篇重写", [
        "2027年1月1日 新商标法 施行 商标异议期 几个月",
        "法释〔2026〕22号 商标法 时间效力 司法解释",
        "商标无效宣告 按哪一版商标法审 2027",
    ], "mili"),
    ("ART-2026-0153", "2027-01-01", "商标法第49条：主动注销闲置商标，白拿一年隔离期", [
        "商标注销多久生效 注销公告日",
        "商标法第49条 主动注销 一年隔离期",
        "期满不续展 商标 还有一年隔离期吗",
    ], "mili"),
    ("ART-2026-0154", "2026-12-28", "专利过期还印在包装上，就是假冒专利：专利法第68条", [
        "专利过期了 包装上还印专利号 假冒专利",
        "假冒专利 罚款多少 专利法第68条 25万",
        "专利权终止后 库存产品销售 属于假冒专利吗",
    ], "mili"),
]

con = sqlite3.connect(DB)
cur = con.cursor()

for aid, pub, title, queries, brand in ARTICLES:
    cur.execute("SELECT count(*) FROM geo_article_stats WHERE article_id=?", (aid,))
    if cur.fetchone()[0] == 0:
        cur.execute("""INSERT INTO geo_article_stats
            (article_id, total_checks, total_found, citation_rate, best_platform,
             best_query, last_check_date, trend)
            VALUES (?,0,0,0.0,NULL,NULL,NULL,'new')""", (aid,))
        print("[stats] added", aid)
    else:
        print("[stats] exists", aid)

for aid, pub, title, queries, brand in ARTICLES:
    for q in queries:
        cur.execute("""SELECT count(*) FROM geo_checks
            WHERE article_id=? AND query_text=? AND platform='pending'""", (aid, q))
        if cur.fetchone()[0] == 0:
            cur.execute("""INSERT INTO geo_checks
                (article_id, platform, query_text, check_date, found, citation_level, notes)
                VALUES (?,?,?,?,0,'none','待执行')""", (aid, 'pending', q, TODAY))
            print("[pending]", aid, "|", q)

con.commit()
cur.execute("SELECT count(*) FROM geo_checks WHERE platform='pending'")
print("pending rows total:", cur.fetchone()[0])
con.close()
