#!/usr/bin/env python3
"""2027-01-02 多语言同步 — 法释〔2026〕22号 商标法时间效力（20261231-mili-trademark-law-version）→ EN / FR（逐语言单独请求）"""
import json, os, re, sys, urllib.request

ZH_HTML = "/Users/ziganghe/wiki/najieip-verify/mili/blog/20261231-mili-trademark-law-version.html"
TAG = "0102"
OUT_EN = f"/Users/ziganghe/wiki/digital-employees/reports/_i18n_en_{TAG}.json"
OUT_FR = f"/Users/ziganghe/wiki/digital-employees/reports/_i18n_fr_{TAG}.json"
MODEL = "deepseek-chat"


def load_source():
    t = open(ZH_HTML, encoding="utf-8").read()
    m = re.search(r"<article.*?</article>", t, re.S)
    art = m.group(0) if m else t
    art = re.sub(r"<h1[^>]*>.*?</h1>", "", art, flags=re.S)
    art = re.sub(r'<div class="meta">.*?</div>', "", art, flags=re.S)
    drop = []
    for p in re.findall(r"<p[^>]*>.*?</p>", art, re.S):
        plain = re.sub(r"<[^>]+>", "", p).strip()
        if ("关注公众号" in plain or "何自刚" in plain or "AI 辅助生成" in plain
                or "不构成法律意见" in plain or "执业证号" in plain or plain.startswith("---")
                or "本文仅代表" in plain):
            drop.append(p)
    for p in drop:
        art = art.replace(p, "", 1)
    txt = art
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
   最高人民法院 = the Supreme People's Court (SPC) / la Cour populaire suprême ;
   法释〔2026〕22号 = Judicial Interpretation No. 22 [2026] of the Supreme People's Court / l'interprétation judiciaire n° 22 [2026] de la Cour populaire suprême ;
   《最高人民法院关于适用〈中华人民共和国商标法〉时间效力的若干规定》 = the SPC Provisions on Several Issues Concerning the Temporal Application of the Trademark Law / les dispositions de la Cour populaire suprême sur l'application dans le temps de la loi sur les marques ;
   商标法 = the Trademark Law / la loi sur les marques ;
   时间效力 = temporal application / application dans le temps ;
   异议期 = opposition period / délai d'opposition ;
   初审公告 = preliminary approval publication / publication de l'approbation préliminaire ;
   初审公告日 = the date of publication of the preliminary approval / la date de publication de l'approbation préliminaire ;
   驳回复审 = review of a refusal (re-examination of a rejection) / réexamen d'un refus ;
   无效宣告 = declaration of invalidity / déclaration de nullité ;
   撤三 / 撤销复审 = revocation for non-use / réexamen d'une révocation ;
   连续三年不使用 = non-use for three consecutive years / non-usage pendant trois années consécutives ;
   从旧兼从轻 = the lex mitior principle (the old law applies unless the new law is more lenient) / le principe de la loi plus douce ;
   法不溯及既往 = non-retroactivity / non-rétroactivité ;
   国家知识产权局 = the China National Intellectual Property Administration (CNIPA) / l'Administration nationale chinoise de la propriété intellectuelle (CNIPA) ;
   国知局第 712 号 = CNIPA Announcement No. 712 / l'annonce n° 712 de la CNIPA ;
   《施行修订后的商标法相关业务处理办法》 = the Measures for Handling Business Related to the Implementation of the Revised Trademark Law / les mesures relatives au traitement des affaires liées à l'entrée en vigueur de la loi sur les marques révisée ;
   实体从新 = the new law governs substantive matters / la loi nouvelle régit le fond ;
   商标网上服务系统 = the online trademark service system / le système de services en ligne des marques ;
   代理词 = the attorney's argument brief / le mémoire de l'avocat ; 起诉状 = the complaint / l'acte introductif d'instance.
2. Keep ALL numbers, dates and article numbers EXACTLY, transliterating article references in the local convention: 第 8 条 / Article 8 / article 8 ; 第二条 / Article 2 / article 2 ; 第三十三条 / Article 33 / article 33 ; 第五十七条第三款 / Article 57(3) / article 57, troisième alinéa ; 2027 年 1 月 1 日 / January 1, 2027 / 1er janvier 2027 ; 2026 年 12 月 28 日 / December 28, 2026 / 28 décembre 2026 ; 2026 年 12 月 30 日 / December 30, 2026 / 30 décembre 2026 ; 2001 年 / 2001 / 2001 ; 三个月 / three months / trois mois ; 两个月 / two months / deux mois ; 五年 / five years / cinq ans ; 十条 / ten articles / dix articles ; 第七一二号 (712) / No. 712 / n° 712 ; 2026 年修订的商标法 / the Trademark Law as revised in 2026 / la loi sur les marques révisée en 2026 ; 2019 年修正的商标法 / the Trademark Law as amended in 2019 / la loi sur les marques modifiée en 2019 ; 法释〔2002〕1 号 / Judicial Interpretation No. 1 [2002] / l'interprétation judiciaire n° 1 [2002] ; 法释〔2014〕4 号 / Judicial Interpretation No. 4 [2014] / l'interprétation judiciaire n° 4 [2014].
3. Preserve every argument and every paragraph; do not add or drop any. Keep the closing paragraph.
4. Output HTML fragments only: <p> and <strong>. Do NOT add <h2>, <h1> or tables.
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
    print(body[:200], file=sys.stderr)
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
            if n < 30 and "<h1" not in r.get("html_body", "") and len(r.get("html_body", "")) > 1500 \
                    and r.get("html_body", "").count("<h2") == 0 and r.get("html_body", "").count("<table") == 0:
                break
        json.dump(best, open(out, "w"), ensure_ascii=False, indent=1)
        print("WROTE", out, file=sys.stderr)
