# OKS-4W Deliverables Site · 交付物站点 · 成果物サイト

Static publishing layer for the OKS-4W web deliverables. It aggregates the `product` and `system`
manifests into one entry page plus one stable `latest` URL per document family. Source HTML is copied
byte for byte and never edited here.
本目录是 OKS-4W 网页交付物的静态发布层：把 `product` / `system` 两个源 manifest 聚合为一个入口页，
并为每个文档族生成稳定的 `latest` 入口。源 HTML 按原字节复制，本目录不做任何内容修改。
本ディレクトリは OKS-4W ウェブ成果物の静的公開レイヤーです。`product` / `system` の 2 つの
マニフェストを 1 つの入口ページに集約し、文書ファミリーごとに安定した `latest` URL を生成します。
ソース HTML はバイト単位で複製し、内容は変更しません。

Published from the `gh-pages` branch; the site root is this `site/` directory.
发布分支为 `gh-pages`，站点根目录即本 `site/` 目录内容。
公開ブランチは `gh-pages`、サイトルートは本 `site/` ディレクトリです。

---

## 1. Layout / 目录结构 / 構成

```
site/
  index.html                       入口页（产品 / 系统分组，右上角三语切换）
  manifest.json                    站点清单：latest 映射、版本历史、标题、日期、路径、SHA-256
  publish.py                       幂等发布脚本（唯一入口）
  README.md                        本文件
  .nojekyll                        关闭 Jekyll，按原样提供静态文件
  favicon.ico                      站点图标（避免工具页 favicon 404）
  product/<日期>/<版本文件>.html    产品文档版本副本（原字节，不改内容）
  product/<family-slug>/latest.html 产品文档族 latest 重定向
  system/<日期>/<版本文件>.html     系统工具版本副本（含 demo JSON/CSV）
  system/<family-slug>/latest.html  系统工具 latest 重定向
```

中文：`product/`、`system/` 下按源文件的日期目录原样保留，因此 HTML 之间的相对链接
（例如产品需求表 v0.2 里的 `../2026-12-19/产品需求表_v0.1_2026-12-19.html`）在 Pages 上仍可打开。
日本語：`product/`、`system/` はソースの日付ディレクトリ構造をそのまま保持するため、HTML 間の
相対リンク（例：`../2026-12-19/...`）も Pages 上で解決できます。

---

## 2. Stable `latest` URLs / 稳定入口 / 安定 URL

Pattern: `<category>/<family-slug>/latest.html` → `../../<category>/<date>/<filename>`。
中文：每个文档族一个固定路径，`latest.html` 用 meta refresh + JS + 可见链接三重跳转到当前最新版；
新版本发布后只改写这一个指针，历史版本文件永不覆盖。
日本語：ファミリーごとに固定パスを 1 つ用意し、`latest.html` から最新版へ転送します。新版の公開時は
このポインタのみ更新し、旧版ファイルは上書きしません。

| Family | Latest URL |
| --- | --- |
| 客户关注点清单 | `product/customer-focus-checklist/latest.html` |
| 产品方案评估架构 | `product/solution-evaluation-framework/latest.html` |
| 产品需求表 | `product/product-requirements/latest.html` |
| 参考需求评估报告 | `product/reference-requirements-assessment/latest.html` |
| 系统仿真工具 | `system/system-simulator/latest.html` |
| 机器人方案评分工具 | `system/scheme-scoring-tool/latest.html` |

Family slug, tri-lingual name and one-line summary live in `FAMILY_META` in `publish.py`.
中文：族的 slug、三语名称与一句话说明维护在 `publish.py` 的 `FAMILY_META` 中；未登记的新族会回退为
`family-<hash>` 路径，且入口页只有中文原文，因此新增文档族时请先补 `FAMILY_META`。
日本語：スラッグ・三言語名・一行説明は `publish.py` の `FAMILY_META` にあります。未登録の新ファミリーは
`family-<hash>` にフォールバックし、入口ページは中国語のみになります。

---

## 3. Publish a new iteration / 迭代发布 / 反復公開

One command, idempotent — safe to run any number of times:
一条命令，幂等，可重复执行：
1 コマンドで冪等、何度実行しても安全です。

```bash
cd /workspace/Robot-calculate-a781e9qg
python3 site/publish.py                                   # 默认源目录 /home/trae/deploy/2026-12-22
python3 site/publish.py --source-root /path/to/deploy/YYYY-MM-DD   # 指定其他源目录
```

What it does:
中文：读取 `product/manifest.json` 与 `system/manifest.json` → 按字节复制新增版本 → 重写各族
`latest.html` 指针 → 重写 `site/manifest.json` → 把数据注入 `site/index.html` 的 `SITE_DATA` 区块。
日本語：2 つのソースマニフェストを読み、新規バージョンを複製し、`latest.html` ポインタと
`site/manifest.json` を更新、`site/index.html` の `SITE_DATA` を差し替えます。

Iteration checklist:
中文：新版本文件必须以新文件名（含新版本号）交付；若同名文件内容变化，脚本会报错退出并
**拒绝覆盖历史版本**，此时应提升版本号再发布，不修改已发布文件。
日本語：新版は新しいファイル名（新しいバージョン番号）で納品してください。同名で内容が変わっている
場合、スクリプトはエラー終了し**旧版を上書きしません**。バージョンを上げて再公開してください。

---

## 4. Deploy / 发布到 GitHub Pages / 公開

Pages serves the `gh-pages` branch, which contains exactly this directory at its root.
`main` is never touched and history is never force-pushed.
中文：`gh-pages` 分支根目录即本站点内容；不改 `main`，不强推，不覆盖历史。
日本語：`gh-pages` ブランチのルートが本サイトです。`main` は変更せず、強制プッシュもしません。

```bash
# 1) 生成站点
python3 site/publish.py

# 2) 用 site/ 内容更新本地 gh-pages 分支（工作树不变，仅更新分支引用）
#    首次或后续迭代都可用同一段脚本，提交历史线性追加，不 force push
python3 - <<'PY'
import subprocess
site, br = "site", "gh-pages"
head = subprocess.run(["git","rev-parse","--verify","-q",f"refs/heads/{br}"],capture_output=True,text=True).stdout.strip()
head = head or subprocess.run(["git","rev-parse","--verify","-q","refs/remotes/origin/"+br],capture_output=True,text=True).stdout.strip()
subprocess.run(f'GIT_INDEX_FILE=/tmp/ghpages.idx git read-tree --empty',shell=True,check=True)
if head:
    subprocess.run(f'GIT_INDEX_FILE=/tmp/ghpages.idx git read-tree {head}',shell=True,check=True)
subprocess.run(f'GIT_INDEX_FILE=/tmp/ghpages.idx git --work-tree={site} add -A .',shell=True,check=True)
tree = subprocess.run('GIT_INDEX_FILE=/tmp/ghpages.idx git write-tree',shell=True,check=True,capture_output=True,text=True).stdout.strip()
args = ["git","commit-tree",tree,"-m","site: publish OKS-4W deliverables"]
if head:
    args[3:3] = ["-p", head]
commit = subprocess.run(args,check=True,capture_output=True,text=True).stdout.strip()
subprocess.run(["git","branch","-f",br,commit],check=True)
print("gh-pages ->", commit)
PY

# 3) 推送（新建分支或快进更新，均非强推）
git push origin gh-pages
```

中文：若环境没有 GitHub 写凭证，`git push` 会提示 `could not read Username`，此时站点已生成、
`gh-pages` 分支已在本地就绪，补凭证后执行 `git push origin gh-pages` 即可。
日本語：書き込み認証情報がない場合 `git push` は `could not read Username` で失敗します。サイト生成と
ローカル `gh-pages` ブランチは完了しているため、認証情報を用意して `git push origin gh-pages` を実行してください。

Then enable Pages: repository **Settings → Pages → Source: Deploy from a branch → Branch: `gh-pages` / `(root)`**.
Site URL: `https://herry0812.github.io/Robot-calculate/`
中文：若 Pages 尚未启用，在仓库 Settings → Pages 选择 `gh-pages` 分支根目录；启用后即为上述 URL。
日本語：Pages が未設定の場合は Settings → Pages で `gh-pages` のルートを指定してください。

---

## 5. Local preview and checks / 本地预览与校验 / ローカル確認

```bash
cd /workspace/Robot-calculate-a781e9qg/site
python3 -m http.server 8123 --bind 127.0.0.1
# 打开 http://127.0.0.1:8123/index.html
```

Checks performed before hand-off:
中文：站点全文件 HTTP 200、HTML 相对链接可解析、6 个 latest 目标存在、入口页三语文案齐全、
无 JS 异常、无 4xx 资源、站点文件与 manifest 中无凭证。
日本語：全ファイル 200、相対リンク解決、6 つの latest 遷移先、三言語テキスト、JS 例外なし、
4xx なし、認証情報の混入なしを確認します。
