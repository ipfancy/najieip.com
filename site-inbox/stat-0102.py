import sqlite3
con = sqlite3.connect("/Users/ziganghe/wiki/database/content.db")
cur = con.cursor()
cur.execute("""SELECT check_date, platform, count(*), coalesce(sum(found),0)
               FROM geo_checks WHERE platform IN ('metaso','yuanbao') AND check_date >= '2026-12-05'
               GROUP BY check_date, platform ORDER BY check_date""")
for r in cur.fetchall():
    print(r)
cur.execute("SELECT count(*), coalesce(sum(found),0) FROM geo_checks WHERE platform IN ('metaso','yuanbao')")
print("cum:", cur.fetchone())
cur.execute("SELECT count(*) FROM geo_checks WHERE platform IN ('metaso','yuanbao') AND check_date < '2027-01-02'")
print("before this week:", cur.fetchone())
cur.execute("""SELECT a.article_id, a.title FROM geo_article_stats s JOIN articles a ON a.article_id=s.article_id
               WHERE s.article_id IN ('ART-2026-0152','ART-2026-0153','ART-2026-0154')""")
print(cur.fetchall())
con.close()
