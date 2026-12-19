# Deliverables Archive / 交付物归档 / 成果物アーカイブ

Single archiving convention for all roles of the OKS four-way shuttle project.
<sub>四方穿梭车（OKS）项目各角色统一的交付物归档规范。<br></sub>
<sub>四方向シャトル（OKS）プロジェクト全ロール共通の成果物アーカイブ規約。</sub>

## 1. Directory layout / 目录结构 / ディレクトリ構成

```
deliverables/
└── <role>/<project-or-model>/<YYYY-MM-DD>/
```

- `<role>` is one of the six fixed role directories listed below. Do not invent new role directories.
  <sub>角色目录固定为下方六个，不得新增其他角色目录。<br></sub>
  <sub>ロールディレクトリは下記 6 種類で固定。新規のロールディレクトリは作成しない。</sub>
- `<project-or-model>` is the project or machine model name, e.g. `OKS-4W`, `cam-lifter`.
  <sub>`<project-or-model>` 为项目或机型名称，例如 `OKS-4W`、`cam-lifter`。<br></sub>
  <sub>`<project-or-model>` はプロジェクトまたは機種名（例：`OKS-4W`、`cam-lifter`）。</sub>
- `<YYYY-MM-DD>` is the delivery date, one directory per delivery batch.
  <sub>`<YYYY-MM-DD>` 为交付日期，一个批次一个目录。<br></sub>
  <sub>`<YYYY-MM-DD>` は納品日。1 バッチにつき 1 ディレクトリ。</sub>
- Names use lowercase ASCII with hyphens; no spaces, no Chinese/Japanese characters in paths.
  <sub>目录名使用小写 ASCII 与连字符，不使用空格及中英日文字符。<br></sub>
  <sub>ディレクトリ名は小文字 ASCII とハイフンのみ。空白・日本語文字は使用しない。</sub>

Example / 示例 / 例:

```
deliverables/mechanical/OKS-4W/2026-12-19/
deliverables/fullstack/OKS-4W/2026-12-19/
```

## 2. Fixed role directories / 固定角色目录 / 固定ロールディレクトリ

| Role | Directory | Scope |
| --- | --- | --- |
| Product | `product/` | Requirements, roadmap, product definition / 需求、路标、产品定义 / 要件・ロードマップ・製品定義 |
| System | `system/` | System architecture, system requirements, module interfaces / 系统架构、系统需求与接口 / システム構成・システム要件・インタフェース |
| Mechanical | `mechanical/` | Calculation sheets, BOM, drawings, CAD references / 机械计算书、BOM、图纸、CAD 引用 / 機械計算書・BOM・図面・CAD 参照 |
| Electrical | `electrical/` | Electrical schematics, harness, battery and drive selection / 电气原理图、线束、电池与驱动选型 / 電気回路図・ハーネス・バッテリと駆動選定 |
| Testing | `testing/` | Test plans, test cases, test reports / 测试计划、用例、测试报告 / 試験計画・試験ケース・試験報告 |
| Full-stack | `fullstack/` | Tool front-end/back-end delivery, API docs, calculation verification / 工具前后端交付、接口文档、计算验证 / ツール前後端納品・API 仕様・計算検証 |

Each role directory contains its own `README.md` describing what that role must archive.
<sub>每个角色目录下的 `README.md` 说明该角色应归档的交付物类型。<br></sub>
<sub>各ロールディレクトリの `README.md` に、そのロールが格納すべき成果物の種類を記載する。</sub>

## 3. What is committed directly / 直接入库的内容 / 直接コミットする内容

Documents, BOM, reports and drawing PDFs are committed to this repository as-is.
<sub>文档、BOM、报告、图纸 PDF 直接提交入库。<br></sub>
<sub>文書・BOM・報告書・図面 PDF はそのままリポジトリにコミットする。</sub>

- Markdown / Word / Excel / PowerPoint / PDF deliverables
  <sub>Markdown / Word / Excel / PowerPoint / PDF 交付物<br></sub>
  <sub>Markdown / Word / Excel / PowerPoint / PDF の成果物</sub>
- Drawing and schematic PDFs exported from CAD or EDA tools
  <sub>由 CAD / EDA 导出的图纸与原理图 PDF<br></sub>
  <sub>CAD / EDA から出力した図面・回路図 PDF</sub>
- Source files of calculation tools that belong to the tool deliverable (HTML / JS / CSS / Python)
  <sub>属工具交付物的计算工具源码（HTML / JS / CSS / Python）<br></sub>
  <sub>ツール成果物に含まれる計算ツールのソース（HTML / JS / CSS / Python）</sub>

## 4. What is NOT committed / 不入库的内容 / コミットしない内容

Any single binary file larger than 50 MB (STEP, STP, CAD, 3D scan, video, archive) must not be committed.
<sub>单个超过 50 MB 的二进制文件（STEP / STP / CAD / 扫描 / 视频 / 压缩包）不得入库。<br></sub>
<sub>単一 50 MB を超えるバイナリ（STEP / STP / CAD / スキャン・動画・アーカイブ）はコミットしない。</sub>

Instead, record a cloud link in the `index.md` of the corresponding delivery directory:
<sub>改为在对应交付目录的 `index.md` 中记录云端链接：<br></sub>
<sub>代わりに、該当納品ディレクトリの `index.md` にクラウドリンクを記録する：</sub>

```markdown
| File | Size | Cloud link | Note |
| --- | --- | --- | --- |
| OKS-4W-frame.step | 128 MB | https://... | Released 2026-12-19 |
```

Rules for `index.md`:
<sub>`index.md` 规则：<br></sub>
<sub>`index.md` のルール：</sub>

1. Every directory that references an external binary must contain an `index.md`.
   <sub>凡引用外部二进制文件的目录，必须包含 `index.md`。<br></sub>
   <sub>外部バイナリを参照するディレクトリには必ず `index.md` を置く。</sub>
2. Record file name, file size, cloud link and a one-line note for each external file.
   <sub>每个外部文件记录文件名、大小、云端链接与一行说明。<br></sub>
   <sub>外部ファイルごとにファイル名・サイズ・クラウドリンク・一言説明を記録する。</sub>
3. Links must be accessible to the team; do not record credentials or tokens in the repository.
   <sub>链接须团队可访问；不得在仓库中记录账号或令牌。<br></sub>
   <sub>リンクはチームがアクセス可能であること。認証情報やトークンは記録しない。</sub>

## 5. Delivery directory checklist / 交付目录检查项 / 納品ディレクトリのチェック項目

- [ ] Path follows `<role>/<project-or-model>/<YYYY-MM-DD>/`
      <sub>路径符合 `<role>/<project-or-model>/<YYYY-MM-DD>/`<br></sub>
      <sub>パスが `<role>/<project-or-model>/<YYYY-MM-DD>/` に従っている</sub>
- [ ] A short `index.md` lists the contents of the directory
      <sub>目录内附 `index.md` 简要列出内容清单<br></sub>
      <sub>ディレクトリ内に `index.md` で内容一覧を記載</sub>
- [ ] No binary file larger than 50 MB is committed
      <sub>未提交超过 50 MB 的二进制文件<br></sub>
      <sub>50 MB を超えるバイナリをコミットしていない</sub>
- [ ] File names are unique and carry a version or date suffix when revised
      <sub>文件命名唯一，修订版附带版本或日期后缀<br></sub>
      <sub>ファイル名は一意。改訂版にはバージョンまたは日付を付与</sub>

## 6. Repository boundaries / 仓库边界 / リポジトリ境界

- Do not modify or overwrite `.uploads/`, `*.step`, `cam_preview.png`; these are original inputs and CAD artefacts.
  <sub>不要修改或覆盖 `.uploads/`、`*.step`、`cam_preview.png`，它们是原始输入与 CAD 产物。<br></sub>
  <sub>`.uploads/`、`*.step`、`cam_preview.png` は変更・上書きしない（原本入力と CAD 成果物）。</sub>
- Deliverables live only under `deliverables/`; keep tool source code in its own branch/root directory.
  <sub>交付物只放在 `deliverables/` 下；工具源码保留在其所属分支或根目录。<br></sub>
  <sub>成果物は `deliverables/` 配下のみ。ツールのソースは所属ブランチ／ルートに置く。</sub>
- The working copy in the cloud workspace is temporary; the repository archive is the source of truth.
  <sub>云端工作区仅保留工作副本，最终以仓库归档为准。<br></sub>
  <sub>クラウド作業領域は作業コピーのみ。最終的な正はリポジトリのアーカイブ。</sub>
