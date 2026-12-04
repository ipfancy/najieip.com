#!/usr/bin/env python3
"""2026-12-05 多语言同步 — 中医药传统知识保护条例（ART-2026-0140）→ EN / FR（逐语言单独请求）"""
import json, os, re, sys, urllib.request

MD = "/Users/ziganghe/wiki/digital-employees/articles/20261128-mili-tcm-folk-prescription.md"
TAG = "1205"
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
   中医药传统知识保护条例 = Regulations on the Protection of Traditional Knowledge of Traditional Chinese Medicine / Règlement sur la protection des savoirs traditionnels de la médecine traditionnelle chinoise ;
   国务院令第850号 = State Council Decree No. 850 / décret du Conseil des affaires d'État n° 850 ;
   国务院中医药主管部门 = the competent department of traditional Chinese medicine under the State Council / le département compétent de la médecine traditionnelle chinoise du Conseil des affaires d'État ;
   省级中医药主管部门 = provincial competent department of traditional Chinese medicine / département provincial compétent de la médecine traditionnelle chinoise ;
   持有人 = holder / détenteur ;
   知情同意 = prior informed consent / consentement préalable en connaissance de cause ;
   利益分享 = benefit-sharing / partage des avantages ;
   申报 = declare (file a declaration) / déclarer ;
   保护数据库 = protection database / base de données de protection ;
   保护名录 = protection list / liste de protection ;
   经典名方 = classical famous formulae / formules classiques célèbres ;
   验方 = empirical formulae / formules empiriques ;
   院内制剂 = hospital-prepared preparation / préparation hospitalière ;
   传承脉络 = lineage of transmission / chaîne de transmission ;
   中医药法 = Law on Traditional Chinese Medicine / loi sur la médecine traditionnelle chinoise ;
   民事责任 = civil liability / responsabilité civile ;
   行政处罚 = administrative penalty / sanction administrative ;
   外商投资 = foreign investment / investissement étranger ;
   技术出口 = technology export / exportation de technologie.
2. Keep ALL numbers and dates EXACTLY, converting Chinese magnitudes properly:
   3万首 = 30,000 / 30 000 ; 2.5万首 = 25,000 / 25 000 ; 32条 = 32 articles / 32 articles ;
   5万到50万 = CNY 50,000 to 500,000 / de 50 000 à 500 000 yuans ;
   2027年1月1日 = January 1, 2027 / 1er janvier 2027 ; 2017年7月1日 = July 1, 2017 / 1er juillet 2017 ;
   2023年 = 2023 ; 第16条 = Article 16 ; 第18条第2款 = Article 18(2) ; 第29条 = Article 29 ;
   第30条 = Article 30 ; 第43条 = Article 43 ; 第8条 = Article 8 ; 第14条第3款 = Article 14(3) ;
   上世纪五十年代 = the 1950s / les années 1950.
3. Preserve every argument; do not add or drop any.
4. Output HTML fragments only: <p>, <h2>, <strong>, <table class="data"> with <thead>/<tbody>/<tr>/<td>/<th>, <ul>/<li>, <ol>/<li>.
5. NEVER output an <h1>. Do not output any Chinese characters.
6. Do not include the "关注公众号"/"下一篇"/disclaimer/byline lines — the site adds those.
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
                  f"h1={'<h1' in r.get('html_body','')}", file=sys.stderr)
            best = r
            if n < 30 and "<h1" not in r.get("html_body", "") and len(r.get("html_body", "")) > 1200:
                break
        json.dump(best, open(out, "w"), ensure_ascii=False, indent=1)
        print("WROTE", out, file=sys.stderr)
