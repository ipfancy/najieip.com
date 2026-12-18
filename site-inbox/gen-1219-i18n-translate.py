#!/usr/bin/env python3
"""2026-12-19 多语言同步 — 展会新颖性宽限期（20261214-mili-exhibition-novelty）→ EN / FR（逐语言单独请求）"""
import json, os, re, sys, urllib.request

ZH_HTML = "/Users/ziganghe/wiki/najieip-verify/mili/blog/20261214-mili-exhibition-novelty.html"
TAG = "1219"
OUT_EN = f"/Users/ziganghe/wiki/digital-employees/reports/_i18n_en_{TAG}.json"
OUT_FR = f"/Users/ziganghe/wiki/digital-employees/reports/_i18n_fr_{TAG}.json"
MODEL = "deepseek-chat"


def load_source():
    t = open(ZH_HTML, encoding="utf-8").read()
    m = re.search(r"<article.*?</article>", t, re.S)
    art = m.group(0) if m else t
    art = re.sub(r"<h1[^>]*>.*?</h1>", "", art, flags=re.S)
    art = re.sub(r'<div class="meta">.*?</div>', "", art, flags=re.S)
    # 删除尾部 byline/公众号/免责声明段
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


SYSTEM = """You are a professional legal translator for a Chinese IP law firm's bilingual website.
Translate the Chinese article into {lang_name} ({lang_code}). Rules:
1. Legal terminology must be exact. Use these mappings:
   新颖性 = novelty / nouveauté ; 不丧失新颖性 = does not lose novelty / ne pas perdre la nouveauté ;
   宽限期 = grace period / délai de grâce ;
   现有技术 = prior art / état de la technique ;
   对比文件 = cited prior-art document / document de l'état de la technique cité ;
   国际展览局 = the Bureau International des Expositions (BIE) / le Bureau international des expositions (BIE) ;
   中国政府主办或者承认的国际展览会 = an international exhibition sponsored or recognized by the Chinese Government / une exposition internationale patronnée ou reconnue par le gouvernement chinois ;
   《专利法》 = the Patent Law of the People's Republic of China / la loi sur les brevets de la République populaire de Chine ;
   《专利法实施细则》 = the Implementing Regulations of the Patent Law / le Règlement d'application de la loi sur les brevets ;
   申请日 = filing date / date de dépôt ; 优先权日 = priority date / date de priorité ;
   权利要求 = claims / revendications ; 实质审查 = substantive examination / examen quant au fond ;
   驳回 = rejection / rejet ; 宣告无效 = invalidation / déclaration d'invalidité ;
   学术会议或者技术会议 = academic or technical conference / congrès académique ou technique ;
   国务院有关主管部门 = the competent departments under the State Council / les départements compétents relevant du Conseil des affaires d'État ;
   全国性学术团体 = national academic organizations / organisations académiques nationales ;
   紧急状态或者非常情况 = a state of emergency or extraordinary circumstances / un état d'urgence ou des circonstances extraordinaires ;
   会刊 = exhibition catalogue / catalogue de l'exposition ;
   展位号 = booth number / numéro de stand ;
   专利权 = patent right / droit de brevet ; 保密协议 = confidentiality agreement / accord de confidentialité ;
   外观 = appearance (design) / apparence (dessin) ; 应用场景 = application scenarios / scénarios d'application.
2. Keep ALL numbers, dates, article numbers and amounts EXACTLY: 第二十二条 / Article 22 / article 22; 第二十四条 / Article 24 / article 24; 第三十三条 / Article 33 / article 33; 第三十八条 / Article 38 / article 38; 第四十五条 / Article 45 / article 45; 六个月 / six months / six mois; 两个月 / two months / deux mois; 三个月 / three months / trois mois; 三天 / three days / trois jours; 三月的展会 (March exhibition) / 九月中 (mid-September) / 九月二十号 / September 20 / 20 septembre; 九个平方 / nine square metres / neuf mètres carrés; 010-65150974.
3. Preserve every argument and every paragraph; do not add or drop any.
4. Output HTML fragments only: <p>, <h2>, <strong>, <ul>/<li>, <ol>/<li>.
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
    print(body[:400], file=sys.stderr)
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
