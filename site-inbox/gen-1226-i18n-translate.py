#!/usr/bin/env python3
"""2026-12-26 多语言同步 — 最高检知识产权检察工作会议·三张救济牌（20261221-mili-ip-enforcement-supervision-three-cards）→ EN / FR（逐语言单独请求）"""
import json, os, re, sys, urllib.request

ZH_HTML = "/Users/ziganghe/wiki/najieip-verify/mili/blog/20261221-mili-ip-enforcement-supervision-three-cards.html"
TAG = "1226"
OUT_EN = f"/Users/ziganghe/wiki/digital-employees/reports/_i18n_en_{TAG}.json"
OUT_FR = f"/Users/ziganghe/wiki/digital-employees/reports/_i18n_fr_{TAG}.json"
MODEL = "deepseek-chat"


def load_source():
    t = open(ZH_HTML, encoding="utf-8").read()
    m = re.search(r"<article.*?</article>", t, re.S)
    art = m.group(0) if m else t
    art = re.sub(r"<h1[^>]*>.*?</h1>", "", art, flags=re.S)
    art = re.sub(r'<div class="meta">.*?</div>', "", art, flags=re.S)
    # table -> markdown-ish pipe rows so the model keeps structure
    def tbl(mo):
        rows = re.findall(r"<tr>(.*?)</tr>", mo.group(0), re.S)
        out = []
        for i, r in enumerate(rows):
            cells = [re.sub(r"<[^>]+>", "", c).strip() for c in re.findall(r"<t[hd][^>]*>(.*?)</t[hd]>", r, re.S)]
            out.append("| " + " | ".join(cells) + " |")
            if i == 0:
                out.append("|" + "---|" * len(cells))
        return "\n\n" + "\n".join(out) + "\n\n"
    art = re.sub(r"<table.*?</table>", tbl, art, flags=re.S)
    drop = []
    for p in re.findall(r"<p[^>]*>.*?</p>", art, re.S):
        plain = re.sub(r"<[^>]+>", "", p).strip()
        if ("关注公众号" in plain or "何自刚" in plain or "AI 辅助生成" in plain
                or "不构成法律意见" in plain):
            drop.append(p)
    for p in drop:
        art = art.replace(p, "", 1)
    txt = art
    txt = re.sub(r"<h2[^>]*>(.*?)</h2>", lambda m: "\n\n## " + re.sub(r"<[^>]+>", "", m.group(1)) + "\n\n", txt, flags=re.S)
    txt = re.sub(r"</p>", "\n\n", txt)
    txt = re.sub(r"<br\s*/?>", "\n", txt)
    txt = re.sub(r"<strong[^>]*>", "**", txt)
    txt = re.sub(r"</strong>", "**", txt)
    txt = re.sub(r"<[^>]+>", "", txt)
    txt = re.sub(r"\n{3,}", "\n\n", txt).strip()
    title = re.search(r"<h1[^>]*>(.*?)</h1>", t, re.S)
    title = re.sub(r"<[^>]+>", "", title.group(1)).strip() if title else ""
    return title, txt


SYSTEM = """You are a professional legal translator for a Chinese law firm's bilingual website.
Translate the Chinese article into {lang_name} ({lang_code}). Rules:
1. Legal terminology must be exact. Use these mappings:
   最高人民检察院 = the Supreme People's Procuratorate (SPP) / le Parquet populaire suprême ;
   最高检 = the SPP / le SPP ;
   知识产权检察工作会议 = the national conference on intellectual property procuratorial work / la conférence nationale sur le travail de parquet en propriété intellectuelle ;
   违规异地办案 = unlawfully handling a case outside the competent jurisdiction / instruction irrégulière d'une affaire hors du ressort compétent ;
   趋利性执法 = profit-driven law enforcement / application de la loi à but lucratif ;
   违法「查扣冻」财物 = unlawful sealing, seizure and freezing of property / mise sous scellés, saisie et gel illégales de biens ;
   以刑事手段干预经济纠纷 = using criminal means to intervene in economic disputes / recours à des moyens pénaux pour intervenir dans des litiges économiques ;
   12309检察服务热线 = the 12309 procuratorial service hotline / la ligne de service du parquet 12309 ;
   控告申诉检察部门 = the complaints and appeals division of the procuratorate / le service des plaintes et recours du parquet ;
   违法立案 = unlawful case filing / ouverture irrégulière d'une procédure ;
   立案监督 = supervision over case filing / contrôle de l'ouverture des procédures ;
   侦查活动监督 = supervision over investigative activities / contrôle des activités d'enquête ;
   移送 = transfer the case to the competent authority / renvoi de l'affaire à l'autorité compétente ;
   提前介入 = early intervention (of the procuratorate) / intervention anticipée (du parquet) ;
   《人民检察院刑事诉讼规则》 = the Rules of Criminal Procedure for the People's Procuratorates / le Règlement de procédure pénale des parquets populaires ;
   《刑事诉讼法》 = the Criminal Procedure Law / la loi de procédure pénale ;
   侵犯商业秘密 = infringing trade secrets / atteinte au secret des affaires ; 假冒注册商标 = counterfeiting a registered trademark / contrefaçon de marque enregistrée ;
   查封、扣押、冻结 = sealing, seizure and freezing / mise sous scellés, saisie et gel ;
   利害关系人 = interested parties / parties intéressées ; 申诉、控告 = petition and complaint / pétition et plainte.
2. Keep ALL numbers, dates and article numbers EXACTLY: 12月16日 / December 16 / 16 décembre; 西安 / Xi'an / Xi'an; 12309; 第557条 / Article 557 / article 557; 第559条第2款 / Article 559(2) / article 559, deuxième alinéa; 第113条 / Article 113 / article 113; 第110条第3款 / Article 110(3) / article 110, troisième alinéa; 第8条 / Article 8 / article 8; 第117条 / Article 117 / article 117; 第141条 / Article 141 / article 141; 第145条 / Article 145 / article 145; 三日以内 / within three days / dans un délai de trois jours; 九个月 / nine months / neuf mois; 2026年10月底 / the end of October 2026 / fin octobre 2026; 10个专业化办案基地 / 10 specialised case-handling bases / 10 bases spécialisées; 80个办案联系点 / 80 case-handling liaison points / 80 points de liaison; 132人 / 132 people / 132 personnes; 2021年1月到2026年11月 / January 2021 to November 2026 / janvier 2021 à novembre 2026; 「四大检察」 / the "four major procuratorial functions" / les « quatre grands domaines » du parquet.
3. Preserve every argument and every paragraph; do not add or drop any. Keep the final paragraph that previews the next article.
4. Output HTML fragments only: <p>, <h2>, <strong>, <ul>/<li>, <ol>/<li>, <table> with <thead>/<tbody>. Convert the markdown table into a real HTML table with <table><thead><tr><th>... and <tbody><tr><td>...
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
    title, body = load_source()
    print("TITLE:", title, "| body chars:", len(body), file=sys.stderr)
    print(body[:300], file=sys.stderr)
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
            if n < 30 and "<h1" not in r.get("html_body", "") and len(r.get("html_body", "")) > 1200 \
                    and r.get("html_body", "").count("<h2") == 5 and r.get("html_body", "").count("<table") == 1:
                break
        json.dump(best, open(out, "w"), ensure_ascii=False, indent=1)
        print("WROTE", out, file=sys.stderr)
