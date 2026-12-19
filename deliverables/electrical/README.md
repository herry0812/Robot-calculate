# Electrical Deliverables / 电气交付物 / 電気成果物

Archiving directory for the electrical role: `deliverables/electrical/<project-or-model>/<YYYY-MM-DD>/`
<sub>电气角色归档目录：`deliverables/electrical/<项目或机型>/<YYYY-MM-DD>/`<br></sub>
<sub>電気ロールの格納先：`deliverables/electrical/<プロジェクトまたは機種>/<YYYY-MM-DD>/`</sub>

## What to archive / 应归档的交付物 / 格納すべき成果物

| Type | Examples |
| --- | --- |
| Electrical schematics | Power and control schematics, I/O list, terminal assignment / 动力与控制原理图、I/O 清单、端子分配 / 電源・制御回路図・I/O リスト・端子割付 |
| Harness and wiring | Harness drawing, cable schedule, connector list / 线束图、线缆表、连接器清单 / ハーネス図・ケーブル表・コネクタ一覧 |
| Battery and charging | Battery pack specification, charging strategy, endurance calculation / 电池包规格、充电策略、续航计算 / バッテリパック仕様・充電方式・航続計算 |
| Drive and sensor selection | Servo/driver selection, sensor and encoder specification / 伺服与驱动器选型、传感器与编码器规格 / サーボ・ドライバ選定・センサ・エンコーダ仕様 |
| Control cabinet layout | Cabinet layout drawing, thermal calculation, protection coordination / 电柜布置图、散热计算、保护配合 / 制御盤配置図・放熱計算・保護協調 |
| Electrical verification | EMC and safety compliance notes, insulation and grounding check / EMC 与安全合规说明、绝缘与接地检查 / EMC・安全適合メモ・絶縁・接地確認 |

## Notes / 说明 / 補足

- Schematic PDFs and selection tables are committed directly; large CAD/EDA archives are referenced from `index.md`.
  <sub>原理图 PDF 与选型表直接入库；大型 CAD/EDA 压缩包在 `index.md` 中引用云端链接。<br></sub>
  <sub>回路図 PDF と選定表は直接コミット。大容量 CAD/EDA アーカイブは `index.md` から参照する。</sub>
- Battery and drive selections must stay consistent with the parameters used by the mechanical and system calculations.
  <sub>电池与驱动选型须与机械、系统计算所用参数保持一致。<br></sub>
  <sub>バッテリ・駆動選定は機械・システム計算のパラメータと整合させる。</sub>
- Each delivery directory carries an `index.md` listing its contents.
  <sub>每个交付目录附 `index.md` 列出内容清单。<br></sub>
  <sub>各納品ディレクトリに `index.md` で内容一覧を記載する。</sub>
- Files larger than 50 MB are not committed; log the cloud link in `index.md` instead.
  <sub>超过 50 MB 的文件不入库，改为在 `index.md` 记录云端链接。<br></sub>
  <sub>50 MB 超のファイルはコミットせず、`index.md` にクラウドリンクを記録する。</sub>
