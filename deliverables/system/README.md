# System Deliverables / 系统交付物 / システム成果物

Archiving directory for the system role: `deliverables/system/<project-or-model>/<YYYY-MM-DD>/`
<sub>系统角色归档目录：`deliverables/system/<项目或机型>/<YYYY-MM-DD>/`<br></sub>
<sub>システムロールの格納先：`deliverables/system/<プロジェクトまたは機種>/<YYYY-MM-DD>/`</sub>

## What to archive / 应归档的交付物 / 格納すべき成果物

| Type | Examples |
| --- | --- |
| System architecture | Architecture description, functional decomposition, interface block diagram / 系统架构说明、功能分解、接口框图 / システム構成説明・機能分解・インタフェースブロック図 |
| System requirements | System-level requirement specification, performance budget, derived requirements / 系统级需求规格、性能预算、派生需求 / システム要件仕様・性能予算・派生要件 |
| Module interfaces | Interface definition documents and JSON Schemas shared across modules (`interfaces/`) / 跨模块接口定义文档与 JSON Schema（`interfaces/`） / モジュール間インタフェース定義書と JSON Schema（`interfaces/`） |
| System calculation models | Drive, wheel-load, stability and energy budget calculations at system level / 系统级驱动、轮压、稳定性与能耗计算 / システムレベルの駆動・輪圧・安定性・エネルギー計算 |
| Technical trade-off studies | Concept comparison, design margin analysis, interface change decisions / 方案对比、裕量分析、接口变更决策 / 方式比較・余裕度分析・インタフェース変更判断 |
| System test requirements | System acceptance criteria and verification matrix / 系统验收标准与验证矩阵 / システム受入基準・検証マトリクス |

## Notes / 说明 / 補足

- Interface field names, units and enumerations must match `interfaces/`; any change is propagated to all affected modules in the same delivery.
  <sub>接口字段名、单位、枚举须与 `interfaces/` 一致；变更需在同批次通知并同步所有受影响模块。<br></sub>
  <sub>インタフェースの項目名・単位・列挙値は `interfaces/` と一致させる。変更は同一納品で全影響モジュールへ展開する。</sub>
- Each delivery directory carries an `index.md` listing its contents.
  <sub>每个交付目录附 `index.md` 列出内容清单。<br></sub>
  <sub>各納品ディレクトリに `index.md` で内容一覧を記載する。</sub>
- Files larger than 50 MB are not committed; log the cloud link in `index.md` instead.
  <sub>超过 50 MB 的文件不入库，改为在 `index.md` 记录云端链接。<br></sub>
  <sub>50 MB 超のファイルはコミットせず、`index.md` にクラウドリンクを記録する。</sub>
