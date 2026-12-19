# Mechanical Deliverables / 机械交付物 / 機械成果物

Archiving directory for the mechanical role: `deliverables/mechanical/<project-or-model>/<YYYY-MM-DD>/`
<sub>机械角色归档目录：`deliverables/mechanical/<项目或机型>/<YYYY-MM-DD>/`<br></sub>
<sub>機械ロールの格納先：`deliverables/mechanical/<プロジェクトまたは機種>/<YYYY-MM-DD>/`</sub>

## What to archive / 应归档的交付物 / 格納すべき成果物

| Type | Examples |
| --- | --- |
| Mechanical calculation sheets | Drive, wheel load, cam lift, gear, belt/chain, bearing and shaft calculations / 行走驱动、轮压、凸轮顶升、齿轮、带链、轴承与轴计算 / 駆動・輪圧・カムリフト・歯車・ベルトチェーン・軸受・軸計算 |
| BOM | Part list, standard part list, purchased item list / 零件清单、标准件清单、外购件清单 / 部品表・標準部品表・購入品表 |
| Drawings | Assembly and part drawings exported as PDF, dimension and tolerance sheets / 装配图与零件图 PDF、尺寸公差表 / 組立図・部品図 PDF・寸法公差表 |
| 3D models and CAD | STEP / STP / native CAD files and neutral formats / STEP / STP / 原生 CAD 与中性格式 / STEP / STP / ネイティブ CAD・中間フォーマット |
| Structural verification | Strength and stiffness checks, finite element summary, safety factor review / 强度刚度校核、有限元摘要、安全系数复核 / 強度剛性検討・FEM サマリ・安全率レビュー |
| Design change records | ECN, drawing revision history, deviation list / 设计变更单、图纸版本履历、偏差清单 / 設計変更票・図面改訂履歴・逸脱リスト |

## Notes / 说明 / 補足

- Drawing PDFs and the BOM are committed directly; STEP/CAD binaries larger than 50 MB stay out of the repository and are referenced from `index.md`.
  <sub>图纸 PDF 与 BOM 直接入库；超过 50 MB 的 STEP/CAD 不入库，在 `index.md` 中引用云端链接。<br></sub>
  <sub>図面 PDF と BOM は直接コミット。50 MB 超の STEP/CAD はリポジトリに入れず、`index.md` から参照する。</sub>
- Calculation sheets should state input parameters, formulas, units, safety factors and rounding rules.
  <sub>计算书须写明输入参数、公式、单位、安全系数与舍入规则。<br></sub>
  <sub>計算書には入力条件・式・単位・安全率・丸め規則を明記する。</sub>
- Do not overwrite existing `*.step` and `cam_preview.png` artefacts in the repository root.
  <sub>不得覆盖仓库根目录已有的 `*.step` 与 `cam_preview.png`。<br></sub>
  <sub>リポジトリ直下の既存 `*.step`・`cam_preview.png` を上書きしない。</sub>
- Each delivery directory carries an `index.md` listing its contents.
  <sub>每个交付目录附 `index.md` 列出内容清单。<br></sub>
  <sub>各納品ディレクトリに `index.md` で内容一覧を記載する。</sub>
