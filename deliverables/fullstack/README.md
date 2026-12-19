# Full-stack Deliverables / 全栈交付物 / フルスタック成果物

Archiving directory for the full-stack role: `deliverables/fullstack/<project-or-model>/<YYYY-MM-DD>/`
<sub>全栈角色归档目录：`deliverables/fullstack/<项目或机型>/<YYYY-MM-DD>/`<br></sub>
<sub>フルスタックロールの格納先：`deliverables/fullstack/<プロジェクトまたは機種>/<YYYY-MM-DD>/`</sub>

## What to archive / 应归档的交付物 / 格納すべき成果物

| Type | Examples |
| --- | --- |
| Tool front-end delivery | Calculation tool pages, dashboard and report pages, UI style guide compliance notes / 计算工具页面、看板与报告页、UI 规范符合性说明 / 計算ツール画面・ダッシュボード・レポート画面・UI 規約適合メモ |
| Tool back-end delivery | API design, data storage, calculation service packaging, permission and log design / API 设计、数据存储、计算服务封装、权限与日志设计 / API 設計・データ保存・計算サービス実装・権限・ログ設計 |
| Interface documentation | JSON Schema usage notes, request/response examples, field and unit conventions / JSON Schema 使用说明、请求响应示例、字段与单位约定 / JSON Schema 利用メモ・リクエスト／レスポンス例・項目と単位の規約 |
| Calculation verification | Independent re-check of tool outputs and mechanical calculation models, unit and rounding review / 工具输出与机械计算模型的独立复核、单位与舍入检查 / ツール出力と機械計算モデルの独立検証・単位・丸め確認 |
| Test evidence | pytest API test cases and results, cross-browser consistency check (Chrome / Edge / Firefox) / pytest 接口用例与结果、跨浏览器一致性检查 / pytest API テストと結果・ブラウザ間整合確認 |
| Deployment notes | Static hosting instructions, service start-up and environment variable description / 静态托管说明、服务启动与环境变量说明 / 静的ホスティング手順・サービス起動・環境変数説明 |

## Notes / 说明 / 補足

- Tool source code stays in its own branch or root directory; this folder archives delivery documents, verification reports and exported artefacts.
  <sub>工具源码保留在其所属分支或根目录；本目录归档交付文档、验证报告与导出产物。<br></sub>
  <sub>ツールのソースは所属ブランチ／ルートに置く。本ディレクトリは納品文書・検証報告・出力物を格納する。</sub>
- Real credentials must never be committed; only `.env.example` is archived.
  <sub>真实凭证不得入库，仅归档 `.env.example`。<br></sub>
  <sub>実認証情報はコミットしない。`.env.example` のみ格納する。</sub>
- Verification reports must record the checked values, tolerances, rounding rule and the data interface version used.
  <sub>验证报告须记录核对值、公差、舍入规则与所用接口版本。<br></sub>
  <sub>検証報告には確認値・公差・丸め規則・使用したインタフェース版を記録する。</sub>
- Each delivery directory carries an `index.md` listing its contents.
  <sub>每个交付目录附 `index.md` 列出内容清单。<br></sub>
  <sub>各納品ディレクトリに `index.md` で内容一覧を記載する。</sub>
- Files larger than 50 MB are not committed; log the cloud link in `index.md` instead.
  <sub>超过 50 MB 的文件不入库，改为在 `index.md` 记录云端链接。<br></sub>
  <sub>50 MB 超のファイルはコミットせず、`index.md` にクラウドリンクを記録する。</sub>
