# Testing Deliverables / 测试交付物 / 試験成果物

Archiving directory for the testing role: `deliverables/testing/<project-or-model>/<YYYY-MM-DD>/`
<sub>测试角色归档目录：`deliverables/testing/<项目或机型>/<YYYY-MM-DD>/`<br></sub>
<sub>テストロールの格納先：`deliverables/testing/<プロジェクトまたは機種>/<YYYY-MM-DD>/`</sub>

## What to archive / 应归档的交付物 / 格納すべき成果物

| Type | Examples |
| --- | --- |
| Test plans | Prototype and machine test plan, test scope, resource schedule / 样机与整机测试计划、测试范围、资源排期 / 試作機・実機試験計画・試験範囲・リソース計画 |
| Test cases | Functional, performance, durability and safety test cases / 功能、性能、耐久与安全用例 / 機能・性能・耐久・安全試験ケース |
| Test reports | Prototype test report, machine acceptance report, raw data / 样机测试报告、整机验收报告、原始数据 / 試作機試験報告・実機受入報告・生データ |
| Test records | Test logs, measurement records, photo and video evidence / 测试记录、测量数据、照片视频证据 / 試験記録・測定データ・写真・動画証跡 |
| Issue tracking | Defect list, reproduction steps, fix verification result / 缺陷清单、复现步骤、修复验证结果 / 不具合リスト・再現手順・修正検証結果 |
| Verification matrices | Requirement-to-test traceability matrix, coverage summary / 需求到测试的追溯矩阵、覆盖度汇总 / 要件－試験トレーサビリティマトリクス・カバレッジ集計 |

## Notes / 说明 / 補足

- Test reports must state the tested configuration, firmware/tool version, environment and pass criteria.
  <sub>测试报告须写明被测配置、固件/工具版本、环境与通过判据。<br></sub>
  <sub>試験報告には被試験構成・ファームウェア／ツール版・環境・合格判定基準を明記する。</sub>
- Prototype and full-machine testing belongs to this role; software tool and calculation verification belongs to `fullstack/`.
  <sub>样机与整机测试归本角色；软件工具与计算验证归 `fullstack/`。<br></sub>
  <sub>試作機・実機試験は本ロール。ソフトウェアツールと計算検証は `fullstack/`。</sub>
- Raw data files and large video evidence are not committed when they exceed 50 MB; reference them from `index.md`.
  <sub>原始数据与大体积视频证据超过 50 MB 时不入库，在 `index.md` 中引用云端链接。<br></sub>
  <sub>生データや大容量動画が 50 MB を超える場合はコミットせず、`index.md` から参照する。</sub>
- Each delivery directory carries an `index.md` listing its contents.
  <sub>每个交付目录附 `index.md` 列出内容清单。<br></sub>
  <sub>各納品ディレクトリに `index.md` で内容一覧を記載する。</sub>
