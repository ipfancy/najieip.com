import re, os, sys, html as _h

REPO = "/Users/ziganghe/wiki/najieip-verify"
SLUG = "20261207-najie-antitrust-damages-burden"
APPLY = "--apply" in sys.argv

main_p = os.path.join(REPO, "blog/index.html")
najie_p = os.path.join(REPO, "najie/blog/index.html")
feed_p = os.path.join(REPO, "feed.xml")

main = open(main_p, encoding="utf-8").read()
najie = open(najie_p, encoding="utf-8").read()
feed = open(feed_p, encoding="utf-8").read()

# --- extract card block via div depth pairing ---
m = re.search(r'<h2><a href="[^"]*' + re.escape(SLUG), najie)
assert m, "antitrust card not found in najie index"
start = najie.rfind('<div class="article-card">', 0, m.start())
assert start > 0
i, depth = start, 0
while True:
    nxt_o = najie.find("<div", i)
    nxt_c = najie.find("</div>", i)
    if nxt_c == -1:
        raise SystemExit("unbalanced div")
    if nxt_o != -1 and nxt_o < nxt_c:
        depth += 1
        i = nxt_o + 4
    else:
        depth -= 1
        i = nxt_c + 6
        if depth == 0:
            end = i
            break
card_src = najie[start:end]
print("CARD SRC:\n" + card_src)

card = card_src.replace('href="./', 'href="/najie/blog/')
assert 'href="./' not in card
assert card.startswith('<div class="article-card">') and card.rstrip().endswith("</div>")

maintxt = main
needle = '<div class="article-card">'
assert maintxt.count(SLUG) == 0, "already present in main index"

# insert as first card in body area
body_pos = maintxt.find("<body")
ins = maintxt.find(needle, body_pos)
assert ins > 0
t2 = maintxt[:ins] + card + "\n  " + maintxt[ins:]

# assertions
assert t2.count(SLUG) == 1
assert t2.replace(card + "\n  ", "", 1) == maintxt, "outside-block change"
op0, cl0 = maintxt.count("<div"), maintxt.count("</div>")
op1, cl1 = t2.count("<div"), t2.count("</div>")
print("div delta:", op1 - op0, cl1 - cl0)
assert (op1 - op0) == (cl1 - cl0) and (op1 - op0) >= 1
cards2 = re.findall(r'<div class="article-card">', t2[t2.find("<body"):])
print("cards:", len(re.findall(r'<div class="article-card">', maintxt[maintxt.find("<body"):])), "->", len(cards2))
# malformed / duplicate check on new card list
hrefs = re.findall(r'<div class="article-card">\s*<h2><a href="([^"]+)"', t2[t2.find("<body"):])
print("cards starting with h2:", len(hrefs), "of", len(cards2))
from collections import Counter
dups = [k for k, v in Counter(hrefs).items() if v > 1]
print("pre-existing duplicate hrefs:", len(dups))
assert SLUG not in dups, "new card duplicated"
assert t2.count("**") == 0

# --- feed ---
if SLUG not in feed:
    ttl = _h.unescape(re.search(r"<h2><a[^>]*>(.*?)</a></h2>", card, re.S).group(1))
    desc = _h.unescape(re.search(r"<p>(.*?)</p>", card, re.S).group(1))
    item = ("<item>\n<title>%s</title>\n<link>https://najieip.com/najie/blog/%s.html</link>\n"
            "<guid isPermaLink=\"true\">https://najieip.com/najie/blog/%s.html</guid>\n"
            "<pubDate>Mon, 07 Dec 2026 12:00:00 +0800</pubDate>\n<description>%s</description>\n</item>\n"
            % (ttl, SLUG, SLUG, desc))
    anchor = feed.find("<item>\n<title>商标被抢注")
    assert anchor > 0
    feed2 = feed[:anchor] + item + feed[anchor:]
    print("FEED ITEM:\n" + item)
else:
    feed2 = feed

if APPLY:
    open(main_p, "w", encoding="utf-8").write(t2)
    if feed2 != feed:
        open(feed_p, "w", encoding="utf-8").write(feed2)
    print("APPLIED")
else:
    print("DRY RUN OK")
