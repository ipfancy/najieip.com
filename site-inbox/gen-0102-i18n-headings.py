#!/usr/bin/env python3
"""2027-01-02 给 EN/FR 译文插入描述性 <h2> 路标；断言去掉 h2 后正文逐字不变"""
import json, os, re, urllib.request

ENV = os.path.expanduser("~/.hermes/.env")
KEY = None
for line in open(ENV):
    if line.startswith("DEEPSEEK_API_KEY"):
        KEY = line.split("=", 1)[1].strip().strip('"').strip("'")

PATHS = {"en": "/Users/ziganghe/wiki/digital-employees/reports/_i18n_en_0102.json",
         "fr": "/Users/ziganghe/wiki/digital-employees/reports/_i18n_fr_0102.json"}
D = {k: json.load(open(p, encoding="utf-8")) for k, p in PATHS.items()}

PROMPT = """You are a senior legal editor. The HTML article below is a finished, publication-ready @@LANG@@ text.

Task: insert 4 to 5 descriptive <h2> section headings into it so readers can scan it. The headings must be SHORT (4-8 words) and purely descriptive signposts derived from the text that follows them.

STRICT RULES
- Do NOT change, add, delete, reorder or reword a single character of any existing text, tag, number or attribute.
- Only INSERT `<h2>...</h2>` immediately before a chosen `<p>` (never inside a tag).
- Keep the heading text in @@LANG@@.
- Return a JSON object with exactly two keys: "published_title" (the headline itself) and "html_body" (the full modified HTML).

Current title: @@TITLE@@

HTML:
@@BODY@@"""


def call(prompt):
    req = urllib.request.Request(
        "https://api.deepseek.com/chat/completions",
        data=json.dumps({
            "model": "deepseek-chat",
            "messages": [{"role": "user", "content": prompt}],
            "temperature": 0.2, "max_tokens": 9000,
            "response_format": {"type": "json_object"},
        }).encode(),
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {KEY}"},
    )
    return json.loads(urllib.request.urlopen(req, timeout=300).read())["choices"][0]["message"]["content"]


for lang, lang_name in (("en", "English"), ("fr", "French")):
    old = D[lang]["html_body"]
    ok = False
    for attempt in range(3):
        pr = (PROMPT.replace("@@TITLE@@", D[lang]["title"]).replace("@@BODY@@", old)
              .replace("@@LANG@@", lang_name))
        txt = re.sub(r"^```(?:json)?|```$", "", call(pr).strip(), flags=re.M).strip()
        try:
            d = json.loads(txt)
            new = d.get("html_body", "")
        except Exception as e:
            print(lang, "JSON FAIL", e)
            continue
        stripped = re.sub(r"\s*<h2>.*?</h2>", "", new, flags=re.S)
        if stripped == old:
            ok = True
            break
        norm_a = re.sub(r"\s+", " ", stripped).strip()
        norm_b = re.sub(r"\s+", " ", old).strip()
        if norm_a == norm_b:
            new = stripped
            ok = True
            print(lang, "note: whitespace-normalised equality accepted")
            break
        for i, (a, b) in enumerate(zip(stripped, old)):
            if a != b:
                print(lang, "attempt", attempt, "first diff @", i,
                      repr(stripped[i-60:i+60]), "VS", repr(old[i-60:i+60]))
                break
        print("   lengths:", len(stripped), len(old))
    print(f"[{lang}] text_unchanged={ok}")
    if not ok:
        continue
    assert "<h1" not in new and "**" not in new
    D[lang]["html_body"] = new
    print("   headings:", re.findall(r"<h2>(.*?)</h2>", new))

for k, p in PATHS.items():
    json.dump(D[k], open(p, "w"), ensure_ascii=False, indent=1)
print("SAVED")
