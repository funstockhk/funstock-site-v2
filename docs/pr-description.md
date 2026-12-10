③④⑤通过；
①②内容级通过、结构级不通过；
结构问题见 docs/structure-diff.md。

# B1 脚手架 + B2 后台配置化（第 1–2 步）

不合并。不开线上。不改 CNAME、DNS、GitHub Pages 设置，不部署 Apps Script，不填 formEndpoint，不改客户数据，不删旧文件。天鼎仓只读，没有推送。

分支：`feat/template-config`  
基线：`742381aa6275144279c914ab6481b0d37bf1b3d3`（开工时的 origin/main）

## 做了什么

- `docs/config-diff.csv`：趣仓与天鼎的差异，28 行数据，每行有是否配置化和理由。取值来自 2026-12-10 抓取的线上首页、sitemap、robots、admin。未知写未知。
- `docs/config.schema.json`：必填项、类型、默认值。`form.endpoint` 允许空字符串。
- `config/funstock.json`、`config/tianding.json`：品牌、域名、导航、页脚、语言、meta、sitemap、图片标注、表单端点、看板入口，以及各语言首页可见文本行（来自线上 HTML 的可见文本，不含 script/style）。
- `scripts/build.py --config`：按配置把三语首页写到 `dist/<id>/`。不改仓库根目录已发布页面。
- `scripts/check_config.py`：缺任一 schema 必填项则 exit 1。

## 自检（不是验收）

文本对照使用同一套抽取：去掉 script/style/noscript，按块收集可见文本，再逐行比较。日期没有被排除，因为两边日期也相同。

- funstock `/`、`/zh-hans/`、`/en/`：与 https://funstock.org/ 对应页 163 行全部一致。
- tianding `/`、`/zh-hans/`、`/en/`：与 https://tianding.asia/ 对应页分别 42、57、56 行全部一致。
- 繁体天鼎首页的导航和页脚在线上由 `assets/global.js` 注入，不在静态 HTML 里。本次对照的是 HTTP 响应正文，不是浏览器执行脚本之后的 DOM。
- `python3 scripts/check_config.py config/funstock.json` 与 tianding 配置均为 PASS（exit 0）。
- 删掉 `brand.legalName` 后，`check_config.py` 非零退出。

## 不在本次

天鼎图片原图、全站改造、部署、合并、改根目录已发布 HTML。

rollback: git revert <本分支头提交>
