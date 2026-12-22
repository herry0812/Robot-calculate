# OKS-4W Deliverables Site · 交付物站点 · 成果物サイト

Static portal for the OKS-4W web deliverables. `site/publish.py` aggregates the two source
manifests, copies every artifact byte for byte, keeps one stable `latest` URL per document family,
and builds the deliverables download page plus a full ZIP package.
本目录是 OKS-4W 网页交付物的静态站点：`site/publish.py` 聚合两个源 manifest、按原字节复制全部
交付件、为每个文档族生成稳定 `latest` 入口，并生成交付资料下载页与完整 ZIP 包。
本ディレクトリは OKS-4W ウェブ成果物の静的サイトです。`site/publish.py` が 2 つのソースマニフェストを
集約し、全成果物をバイト単位で複製し、文書ファミリーごとに安定した `latest` 入口と成果物
ダウンロードページ・ZIP パッケージを生成します。

Published on Trae (一键部署), not GitHub Pages.
发布平台为 Trae「一键部署」，不再使用 GitHub Pages。
公開先は Trae「一键デプロイ」で、GitHub Pages は使用しません。

| 项 | 值 |
| --- | --- |
| 公开地址 / URL | https://37r7xjii1uozqpa5wls.traesite.cn |
| Site ID | `37r7xjii1uozqpa5wls` |
| 最近部署 Deployment ID | `dep_6b29daa1d92c2a4f427e1e1c` |
| 可见性 | 所有人可见（public）：页面含内部目标与成本口径，如需收回请改为「仅自己可见」 |

---

## 1. Layout / 目录结构 / 構成

```
site/
  index.html                       入口页（产品 / 系统分组，latest 链接，右上角三语切换）
  deliverables.html                交付资料页（逐项下载 + 缺口说明）
  deliverables-bundle.zip          全部交付资料打包（本页与 manifest 为打包前状态）
  manifest.json                    站点清单：latest 映射、版本历史、交付件清单、包哈希
  publish.py                       幂等发布脚本（唯一入口）
  README.md                        本文件
  favicon.ico                      站点图标
  .nojekyll                        GitHub Pages 兼容残留，上传 Trae 时剔除
  product/<日期>/<版本文件>.html    产品文档版本副本（原字节，不改内容）
  product/<family-slug>/latest.html 产品文档族 latest 重定向
  system/<日期>/<版本文件>.html     系统工具版本副本（含 demo JSON/CSV）
  system/<family-slug>/latest.html  系统工具 latest 重定向
  deliverables/shared/<批次>/<子目录>/<文件>   共享盘交换件原字节副本
  deliverables/source-manifests/   两份源 manifest 副本
```

中文：`product/`、`system/` 保留源文件的日期目录结构，因此 HTML 之间的相对链接（如
`../2026-12-19/产品需求表_v0.1_2026-12-19.html`）在部署后仍可打开。
日本語：`product/`、`system/` はソースの日付ディレクトリ構造を保つため、HTML 間の相対リンク
（例：`../2026-12-19/...`）も公開後そのまま解決されます。

---

## 2. Stable `latest` URLs / 稳定入口 / 安定 URL

`<category>/<family-slug>/latest.html` → `../../<category>/<date>/<filename>`。

| Family | Latest URL |
| --- | --- |
| 客户关注点清单 | `/product/customer-focus-checklist/latest.html` |
| 产品方案评估架构 | `/product/solution-evaluation-framework/latest.html` |
| 产品需求表 | `/product/product-requirements/latest.html` |
| 参考需求评估报告 | `/product/reference-requirements-assessment/latest.html` |
| 系统仿真工具 | `/system/system-simulator/latest.html` |
| 机器人方案评分工具 | `/system/scheme-scoring-tool/latest.html` |

中文：slug、三语名称与一句话说明维护在 `publish.py` 的 `FAMILY_META`；新增文档族请先补该表。
日本語：スラッグ・三言語名・一行説明は `publish.py` の `FAMILY_META` にあります。

---

## 3. Publish a new iteration / 迭代发布 / 反復公開

Step 1 — 重新生成站点（幂等）：
Step 1 — regenerate the site (idempotent):

```bash
cd /workspace/Robot-calculate-a781e9qg
python3 site/publish.py \
  --source-root /home/trae/deploy/2026-12-22 \
  --shared-root /trae/shared/agv2_0648a9aa9a7f9228b0616823444431c06161e3d8/exchange-2026-12-20 \
  --base-url https://37r7xjii1uozqpa5wls.traesite.cn
```

中文：脚本读两份源 manifest 与共享盘批次 → 复制新版本（同名不同内容则拒绝覆盖）→ 重写各族
`latest.html` → 重建 `deliverables.html`、`manifest.json` 与 `deliverables-bundle.zip`。
日本語：2 つのマニフェストと共有バッチを読み、新規版を複製（同名で内容が違う場合は上書き拒否）し、
`latest.html`、`deliverables.html`、`manifest.json`、ZIP を再生成します。

Step 2 — 部署到同一个 Trae 站点（复用 Site ID，地址不变）：
Step 2 — deploy to the same Trae Site (same Site ID, stable URL):

```bash
temp_root="${TMPDIR:-/tmp}"
src="$(mktemp -d "${temp_root%/}/trae-deploy.XXXXXX")"
mkdir -p "$src/public"
cp -a /workspace/Robot-calculate-a781e9qg/site/. "$src/public/"
rm -f "$src/public/.nojekyll"
echo '{}' > /tmp/exec.json

sh "/data/user/plugins/trae-remote-official/deployment/0.0.58/skills/deployment/scripts/trae-deploy" \
  deployments create --site-id 37r7xjii1uozqpa5wls \
  --title "OKS-4W 交付物站点 · <本次改动>" \
  --description "site/ 重新发布：<本次新增或变更的文档族与版本>" \
  --type static-web --source-dir "$src" --execution-config /tmp/exec.json --app-tags 123,289

sh "/data/user/plugins/trae-remote-official/deployment/0.0.58/skills/deployment/scripts/trae-deploy" \
  deployments wait --deployment-id <上一步返回的 deployment_id>
```

中文：`--site-id` 保持不变即复用同一应用与域名；`deployments wait` 返回 `status: 9`（终态成功）
即上线完成。历史版本文件一旦发布不再覆盖，新版本一律以新文件名进入 `<category>/<新日期>/`。
日本語：`--site-id` を変えなければ同一アプリ・同一ドメインで更新されます。`deployments wait` が
`status: 9`（終端成功）を返せば公開完了です。旧版ファイルは上書きせず、新版は新しいファイル名で
`<category>/<新しい日付>/` に追加します。

注意 / Note：
- 单次上传上限为 99 个文件、50 MiB；当前 56 个文件、约 4.4 MB，仍在静态站上限内。
  中文：一旦超过 99 个文件或 50 MiB，需要改用函数型部署或拆分站点。
- 同一 Site 同时只能有一个进行中的部署；上一次结束后再发起。
  中文：部署进行中再次发起会被拒绝，先 `deployments list --site-id ...` 确认已结束。

---

## 4. Deliverables page / 交付资料页 / 成果物ページ

`/deliverables.html` 分区列出：网页交付物（产品 / 系统全部版本）、共享盘交换件（按批次与子目录）、
站点与发布件、已知缺口；每行提供「打开」与「下载」，顶部按钮一次下载
`deliverables-bundle.zip`。
The page lists web deliverables, shared exchange files, site artifacts and verified gaps, with
per-row open/download actions and a full ZIP at the top.
本ページはウェブ成果物・共有フォルダ交換ファイル・サイト公開物・既知の不足を区分表示し、各行に
「開く／ダウンロード」、上部に ZIP 一括ダウンロードを用意します。

中文：ZIP 内的 `deliverables.html` 与 `manifest.json` 是打包前状态（避免包自身哈希自引用）；
页面显示的大小与 SHA-256 对应可下载 ZIP 的实际字节。缺口区只写已核实的缺失项。
日本語：ZIP 内の `deliverables.html` と `manifest.json` は梱包直前の状態です（自己ハッシュ参照の回避）。
表示するサイズと SHA-256 は実際の ZIP のバイト数に対応します。

---

## 5. Local preview / 本地预览 / ローカル確認

```bash
cd /workspace/Robot-calculate-a781e9qg/site
python3 -m http.server 8123 --bind 127.0.0.1
# http://127.0.0.1:8123/index.html
```

中文：本地预览仅用于改动自检，不代表已上线；上线状态以 Trae 部署结果与线上 URL 为准。
日本語：ローカルプレビューは変更確認用であり、公開状態を示すものではありません。公開状態は
Trae のデプロイ結果と公開 URL で確認します。
