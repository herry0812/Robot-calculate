# Product Deliverables / 产品交付物 / 製品成果物

Archiving directory for the product role: `deliverables/product/<project-or-model>/<YYYY-MM-DD>/`
<sub>产品角色归档目录：`deliverables/product/<项目或机型>/<YYYY-MM-DD>/`<br></sub>
<sub>プロダクトロールの格納先：`deliverables/product/<プロジェクトまたは機種>/<YYYY-MM-DD>/`</sub>

## What to archive / 应归档的交付物 / 格納すべき成果物

| Type | Examples |
| --- | --- |
| Product requirements | PRD, requirement specification, user stories, acceptance criteria / PRD、需求规格、用户故事、验收标准 / PRD・要件仕様・ユーザーストーリー・受入基準 |
| Market and competitor analysis | Competitor comparison, market sizing, customer survey summary / 竞品对比、市场测算、客户调研结论 / 競合比較・市場規模・顧客調査まとめ |
| Product definition | Product concept, configuration matrix, option list / 产品定义、配置矩阵、选配清单 / 製品コンセプト・構成マトリクス・オプション一覧 |
| Roadmap and release plan | Roadmap, milestone plan, release notes / 路标、里程碑计划、版本说明 / ロードマップ・マイルストーン計画・リリースノート |
| Requirement change records | Change request, impact analysis, decision log / 需求变更单、影响分析、决策记录 / 要件変更票・影響分析・意思決定記録 |
| Product-level reports | Product review material, business case, pricing basis / 产品评审材料、商业论证、定价依据 / 製品レビュー資料・ビジネスケース・価格根拠 |

## Notes / 说明 / 補足

- Requirement identifiers must stay consistent with `interfaces/` schemas when a requirement drives a module interface.
  <sub>涉及模块接口的需求，其编号须与 `interfaces/` Schema 保持一致。<br></sub>
  <sub>モジュールインタフェースに関わる要件の ID は `interfaces/` のスキーマと整合させる。</sub>
- Each delivery directory carries an `index.md` listing its contents.
  <sub>每个交付目录附 `index.md` 列出内容清单。<br></sub>
  <sub>各納品ディレクトリに `index.md` で内容一覧を記載する。</sub>
- Files larger than 50 MB are not committed; log the cloud link in `index.md` instead.
  <sub>超过 50 MB 的文件不入库，改为在 `index.md` 记录云端链接。<br></sub>
  <sub>50 MB 超のファイルはコミットせず、`index.md` にクラウドリンクを記録する。</sub>
