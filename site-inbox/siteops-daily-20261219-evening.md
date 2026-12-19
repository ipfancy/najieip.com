# SiteOps 每日运营日报 — 2026-12-19（周六夜班）

## 1. 核心页面 HTTP
✅ 6/6 = 200（首页 / mili / najie / blog / sitemap.xml / llms.txt）— 零瞬断、零重试

## 2. 当日新文（上游 527b2ed 已落页面）
- `mili/blog/20261219-mili-fabricated-patent-applicant-penalty.html`（专利法实施细则第11条：编造专利的罚单开始寄给申请人）
- ✅ 六项判据：h1=1 / ld+json=2（Article+BreadcrumbList）/ og:image 有 / description 208 字非标题复读 / `**`=0 / 裸表=0
- ✅ md 全文完整包含（页面未截断）
- ⚠️ 两类泄漏标记 → 已修：`<p>---</p>` 裸 hr 残渣（md 第57/70行 `---`）→ `<hr>`；`<p>&gt; …` 转义 blockquote 前缀（md 第35行 `> `）→ 去前缀。正文其余一字未改
- ✅ site-inbox 字节相同上游副本已按「已接管」删除

## 3. 索引 / 数据源（零补卡）
- mili 品牌卡 1 张、主索引卡 1 张（上游已同步）→ 逐 slug `<h[23]><a href>` 判据均命中 1
- articles.json 325 条、**0 违例**，首页 top1 = 本文（曝光最高位）
- feed.xml 命中、sitemap.xml 命中（502 loc，efd5391 自动纳入 1 条）
- hreflang 缺席属未译文章常态（12-17/12-18 同为 0）

## 4. 部署验证
✅ Pages run 50496368511 completed/success → 线上文章页 11,328B **与本地字节严格一致**（cmp BYTES_IDENTICAL）
✅ 线上：has_hr=True / `&gt;`=0 / ld=2 / h1=1 / og:image 有；索引两页 + feed + sitemap + 封面 PNG(img 200) + articles.json top1 全命中 → **FAILURES=NONE**（首轮「len short」为我脚本字符 vs 字节口径误报）

## 5. 缺陷量化（只记录，不批量改）
全站既有遗留：9 个 mili 页含 `<p>&gt; ` 前缀、16 个含 `<p>---</p>` —— 同一 md→HTML 转换器的老问题，随页面下次改动顺带清，不做批量改写。

Result: PASS（1 处缺陷发现并已修）
