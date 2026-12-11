#!/usr/bin/env python3
"""2026-12-12 多语言同步 — 中医药条例第14条 vs 生物安全法罚则（ART-2026-0143）→ EN / FR（逐语言单独请求）"""
import json, os, re, sys, urllib.request

MD = "/Users/ziganghe/wiki/digital-employees/articles/20261202-mili-tcm-investigation-ban.md"
TAG = "1212"
OUT_EN = f"/Users/ziganghe/wiki/digital-employees/reports/_i18n_en_{TAG}.json"
OUT_FR = f"/Users/ziganghe/wiki/digital-employees/reports/_i18n_fr_{TAG}.json"
MODEL = "deepseek-chat"


def load_md():
    raw = open(MD, encoding="utf-8").read()
    fm_title = ""
    if raw.startswith("---"):
        parts = raw.split("---", 2)
        fm = parts[1]
        for ln in fm.split("\n"):
            if ln.startswith("title:"):
                fm_title = ln.split(":", 1)[1].strip()
        raw = parts[2]
    title, body_lines = fm_title, []
    for ln in raw.split("\n"):
        if not title and ln.startswith("# "):
            title = ln[2:].strip()
            continue
        body_lines.append(ln)
    return title, "\n".join(body_lines).strip()


SYSTEM = """You are a professional legal translator for a Chinese IP law firm's bilingual website.
Translate the Chinese article into {lang_name} ({lang_code}). Rules:
1. Legal terminology must be exact. Use these mappings:
   中医药传统知识 = traditional knowledge of traditional Chinese medicine (TCM) / savoirs traditionnels de la médecine traditionnelle chinoise (MTC) ;
   中医药传统知识保护条例 = Regulations on the Protection of Traditional Chinese Medicine Traditional Knowledge / Règlement sur la protection des savoirs traditionnels de la médecine traditionnelle chinoise ;
   人类遗传资源管理条例 = Regulations on the Administration of Human Genetic Resources / Règlement sur l'administration des ressources génétiques humaines ;
   生物安全法 = Biosecurity Law / loi sur la biosécurité ;
   技术进出口管理条例 = Regulations on the Administration of Technology Import and Export / Règlement sur l'administration de l'importation et de l'exportation de technologies ;
   禁止出口 = prohibited from export / exportation interdite ;
   中药饮片炮制技术 = processing technology for Chinese herbal decoction pieces / technologie de préparation des tranches de plantes médicinales chinoises ;
   违法所得 = illegal gains / gains illicites ;
   并处 = imposed cumulatively (in addition) / cumulativement ;
   没收 = confiscation / confiscation ;
   省级中医药主管部门 = provincial-level TCM administration department / autorité provinciale de la MTC ;
   国务院卫生健康主管部门 = health commission under the State Council / commission de la santé du Conseil des affaires d'État ;
   走私罪 = smuggling / contrebande ; 非法经营罪 = illegal business operation / exercice illégal d'une activité commerciale ;
   全过程、实质性参与 = substantive participation throughout the process / participation substantielle tout au long du processus ;
   权益分享 = benefit-sharing / partage des bénéfices ;
   民间验方 = folk remedies and empirical formulas / recettes populaires et formules empiriques ;
   调查主体 = the entity conducting the investigation / l'entité qui mène l'enquête.
2. Keep ALL numbers, dates, article numbers and amounts EXACTLY: 2027年1月1日 / January 1, 2027 / 1er janvier 2027; 2019年7月1日 / July 1, 2019 / 1er juillet 2019; 2021年4月15日 / April 15, 2021 / 15 avril 2021; 2023年12月21日 / December 21, 2023 / 21 décembre 2023; 50万 / 500,000 / 500 000; 500万 / 5 million / 5 millions; 100万 / 1 million / 1 million; 1000万 / 10 million / 10 millions; 20倍 / twenty-fold / vingt fois; 10到20倍 / 10 to 20 times / 10 à 20 fois; 5万 / 50,000 / 50 000; 第14条第3款 / Article 14(3) / article 14, paragraphe 3; 第29条 / Article 29 / article 29; 第7条, 第36条, 第56条第4款, 第80条, 第59条第2款, 第8条; 082702J; 2023年第57号目录 / Catalogue No. 57 of 2023 / catalogue n° 57 de 2023; 53个项目 / 53 projects / 53 projets; 20支调查队 / 20 investigation teams / 20 équipes d'enquête; 7年 / seven years / sept ans; 5年 / five years / cinq ans.
3. Preserve every argument and every paragraph; do not add or drop any.
4. Output HTML fragments only: <p>, <h2>, <strong>, <table class="data"> with <thead>/<tbody>/<tr>/<td>/<th>, <ul>/<li>, <ol>/<li>.
5. NEVER output an <h1>. Do not output any Chinese characters.
6. Do not include the "关注公众号"/"评论区"/disclaimer/byline lines — the site adds those.
7. Output valid JSON with exactly four keys: "title", "description", "keywords", "html_body".
   - title: translated headline (no site suffix).
   - description: 140-220 characters of plain text summarising the article (do NOT repeat the title verbatim).
   - keywords: 6-8 comma-separated keywords.
   - html_body: the article body as HTML fragments.
Respond with the JSON object only, no markdown fence."""


def call(lang_name, lang_code, title, body):
    key = None
    for ln in open(os.path.expanduser("~/.hermes/.env"), encoding="utf-8"):
        if ln.startswith("DEEPSEEK_API_KEY"):
            key = ln.split("=", 1)[1].strip().strip('"').strip("'")
    if not key:
        sys.exit("no DEEPSEEK_API_KEY")
    payload = {
        "model": MODEL,
        "messages": [
            {"role": "system", "content": SYSTEM.format(lang_name=lang_name, lang_code=lang_code)},
            {"role": "user", "content": f"TITLE:\n{title}\n\nBODY (Chinese markdown):\n{body}"},
        ],
        "temperature": 0.2,
        "max_tokens": 8000,
        "response_format": {"type": "json_object"},
    }
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {key}"},
    )
    with urllib.request.urlopen(req, timeout=300) as r:
        d = json.load(r)
    return json.loads(d["choices"][0]["message"]["content"])


def cjk(s):
    return len(re.findall(r"[\u4e00-\u9fff]", s))


if __name__ == "__main__":
    title, body = load_md()
    print("TITLE:", title, "| body chars:", len(body), file=sys.stderr)
    for lang_name, lang_code, out in [("English", "en", OUT_EN), ("French", "fr", OUT_FR)]:
        best = None
        for attempt in range(3):
            try:
                r = call(lang_name, lang_code, title, body)
            except Exception as e:
                print(f"{lang_code} attempt{attempt} EXC {e}", file=sys.stderr)
                continue
            n = cjk(r.get("html_body", "")) + cjk(r.get("title", ""))
            print(f"{lang_code} attempt{attempt}: body={len(r.get('html_body',''))} cjk={n} "
                  f"h1={'<h1' in r.get('html_body','')} h2={r.get('html_body','').count('<h2')} "
                  f"tables={r.get('html_body','').count('<table')}", file=sys.stderr)
            best = r
            if n < 30 and "<h1" not in r.get("html_body", "") and len(r.get("html_body", "")) > 1200:
                break
        json.dump(best, open(out, "w"), ensure_ascii=False, indent=1)
        print("WROTE", out, file=sys.stderr)
