# OKS-4W — System Simulation Tool & Life Conversion Table · v0.1

**Directory index / 目录索引 / ディレクトリ索引**
四向穿梭车系统仿真工具与寿命折算表 — 交付索引 / 四方向シャトル システムシミュレーション・寿命換算表 — 納品索引

| Field | Value |
|---|---|
| Project | OKS-4W four-way tote shuttle, cold zone 0…+8 °C |
| Date | 2026-12-19 |
| Owner | SE 系统工程师 (System Engineer) |
| Ref. input | PM《客户关注点清单 v0.3》《产品方案评估架构 v0.1》; 《产品需求表 v0.1》still in draft — if it differs, PM text wins and the difference will be logged here |
| Review status | Author self-test only · 仅作者自测 · 作成者自主テストのみ。Mechanical / Electrical cross-check pending, user confirmation pending |
| Repo target | `deliverables/system/OKS-4W/2026-12-19/` (Git push not performed in this round) |

> Working copy location / 工作副本位置: `/workspace/Robot-calculate-a9a5frrc/deliverables/system/OKS-4W/2026-12-19/`
> The task sheet referenced `/workspace/deliverables/...`; the files were created inside the workspace repository so they are previewable and can be committed unchanged.

---

## 1. Deliverables / 交付物 / 納品物

| # | File | Version | Date | Status | Owner | Change summary |
|---|---|---|---|---|---|---|
| 1 | `系统仿真工具_v0.1_2026-12-19.html` | v0.1 | 2026-12-19 | Draft (TBD inputs) | SE | First issue: analytical capacity model, A/B scheme comparison, bottleneck logic, cost estimate, trilingual UI |
| 2 | `寿命折算表_v0.1_2026-12-19.xlsx` | v0.1 | 2026-12-19 | Draft (TBD inputs) | SE | First issue: 9 life items, 4 sheets, formula-only, named ranges, validation, conditional formatting |
| 3 | `index.md` (this file) | v0.1 | 2026-12-19 | Draft | SE | First issue: registry, self-test record, limitations, open questions |

### 1.1 系统仿真工具 v0.1 · System simulation tool

*Zero-dependency static single page. Chart.js 4 from CDN only; no build step, no package manager; light-grey UI; English primary with Chinese / Japanese sub-lines.*
零依赖静态单页，仅通过 CDN 引用 Chart.js 4，无构建、无包管理，浅灰界面，英文为主、中文/日文小字对照。

**Core content**

- Inputs: warehouse & rack geometry, robots, lifts, sorting stations, replenishment ports, chargers, demand/shifts, battery, cost. **Two schemes (A baseline / B cost-down) edited side by side**, every change recalculates immediately; each field has default, range check, clamp-on-overflow and a TBD / DEF status chip.
- Outputs: `Q_sys`, binding bottleneck, per-element capacity and utilisation, required vs installed fleet, energy per tote, charging duty, CAPEX / OPEX / unit cost per tote, marginal gain of one extra robot.
- Bottleneck rule from the PM evaluation architecture: `Q_sys = min(robot, lift, station, port, charger)`. When the minimum is **not** the robot fleet, the page raises a red-flag block: *"robot productivity ranking is invalid — remove the bottleneck first"* and prints the measured marginal gain (0 % when blocked).
- Charts: element capacity vs design demand, utilisation vs 100 % limit, `Q_sys` vs robot count (sensitivity).
- Model documentation on-page: assumptions, full formula set, boundary conditions, known limitations, status legend (TBD / 待仿真 / 待客户确认 / DEF), and the open questions list for PM / mechanical / electrical.
- Export: current inputs + results as JSON (browser download, no server).

**Baseline result of the shipped defaults** (provisional, PM v0.3 numbers):

| Metric | Scheme A (baseline) | Scheme B (cost-down) |
|---|---|---|
| Design demand (peak-adjusted) | 40.9 totes/h | 40.9 totes/h |
| `Q_sys` | **80.0 totes/h** | **38.0 totes/h** |
| Bottleneck | shuttle robot (51 % util.) | replenishment port (108 % util.) |
| Verdict | PASS, 96 % headroom → oversized | FAIL, −7 % shortfall |
| Robots installed / needed | 2 / 2 | 2 / 2 |
| Chargers installed / needed | 2 / 1 | 1 / 1 |
| Energy per tote | 4.78 Wh | 4.78 Wh |
| Unit cost (first-order LCC) | 0.89 CNY/tote | 0.55 CNY/tote |

### 1.2 寿命折算表 v0.1 · Life conversion table

*Formula-only Excel, no macro / no VBA, no external links. Sheets: Inputs / Calc / Results / Notes. 77 named ranges, dropdown validation, conditional formatting, English headers with Chinese comments.*

Covered items: travel wheel, wheel bearing, gear/reducer, timing belt, chain, lift cam, battery, motor bearing, motor insulation.

For each item the sheet derives: load ratio → life at actual load → corrected **L10h** (reliability factor a1 + environment factor) → **life in years** → **remaining life** → **recommended replacement interval** → comparison with the 10,000 h design life → REPLACE / WATCH / OK flag.

**Baseline result of the shipped defaults** (provisional):

| Item | Corrected L10h | Life (years) | vs. 10,000 h | Flag |
|---|---|---|---|---|
| Travel wheel | 106,534 h | 13.5 | 10.65× | OK |
| **Wheel bearing** | **7,169 h** | **0.9** | **0.72×** | **REPLACE** |
| Gear / reducer | 135,986 h | 17.3 | 13.60× | OK |
| Timing belt | 80,276 h | 10.2 | 8.03× | OK |
| Chain | 202,913 h | 25.8 | 20.29× | OK |
| Lift cam | 32,773 h | 4.2 | 3.28× | OK |
| Battery | 43,278 h | 5.5 | 4.33× | OK |
| Motor bearing | 17,336 h | 2.2 | 1.73× | OK |
| Motor insulation | 220,468 h | 28.0 | 22.05× | OK |

System life = governing item = **wheel bearing, 7,169 h ≈ 0.91 year** at 7,875 h/year. This is the first engineering finding to be challenged by mechanical: either the bearing rating is too low for the cold-zone duty or the 10,000 h target has to be re-discussed with PM.

---

## 2. Self-test record / 自测记录 / 自主テスト記録

| # | Test | Method | Result |
|---|---|---|---|
| T1 | Model core unit test | Extracted the DOM-free `sim-core` script and ran it in Node v22 against the defaults | PASS — `CT = 50.25 s`, `q_single = 71.6 /h`, `e_task = 4.78 Wh`, `Q_sys(A) = 80.04`, `Q_sys(B) = 38.00` all match hand calculation |
| T2 | Hand calculation cross-check (HTML) | Cycle time `2·(10.5 + 5.7 + 1.925) + 2·3 + 2·4 = 50.25 s`; energy per task (rolling + lift + idle) recomputed by hand | PASS — 4.78 Wh and all capacities identical to the model |
| T3 | Browser render | Headless Chrome 157, `--virtual-time-budget 20000`, 1560 px viewport | PASS — no console error, 3 canvases drawn, no dark background, all sections render |
| T4 | Interaction / validation | Injected `input` events: A robots 2→5, B station cycle → 400 s, A robots → 999 | PASS — recalculated to 148.7 /h, bottleneck switched to lift and the "ranking invalid" banner appeared; 999 clamped to the 60 max; field flagged red |
| T5 | Excel recalculation | `soffice --headless --convert-to xlsx` with `fullCalcOnLoad`; values read back with `openpyxl data_only` | PASS — no `#VALUE!` / `Err:509` cells; wheel bearing `(12000/3200)^3·10^6/(60·99)·0.8075 = 7,169 h` matches the file |
| T6 | Excel print / layout | `soffice --convert-to pdf`, A3 landscape, all pages rendered | PASS — 4 sheets, no clipped columns, no `####` overflow after fixing two notes that started with `=` |
| T7 | Macro-free check | `unzip -l` on the `.xlsx` | PASS — no `vbaProject.bin`, 12 package parts, 231 formulas, formulas only |
| T8 | Named ranges / validation / formatting | `openpyxl` inspection | PASS — 77 defined names, 2 dropdown validations, conditional formatting on Inputs / Calc / Results |
| T9 | Trilingual / light theme | Visual review of the rendered page and workbook | PASS — English primary with Chinese + Japanese sub-lines; light-grey background (no dark theme) |

Not performed this round: real browser (Chrome/Edge/Safari/Firefox) manual check, real Excel (only LibreOffice), discrete-event simulation validation, customer data validation.

---

## 3. Known limitations / 已知限制 / 既知の制約

### 3.1 Simulation tool

1. Analytical, deterministic, steady-state model — **not** a discrete-event simulation. No queueing, no task-mix stochastics, no deadlock / rescue behaviour.
2. Every task is charged against lift, station, port and charger (worst case). Real systems split outbound / replenishment / relocation flows; the real bottleneck may therefore differ.
3. WCS policy (frozen variable F07) is not modelled: no task sequencing, dwell points, double cycles, opportunistic charging.
4. Cold zone is represented by one derating factor (`f_env = 0.90`) that is **not** validated by test data.
5. Results are only meaningful below ~85 % utilisation; above that the model is optimistic.
6. Cost figures are first-order LCC estimates (CAPEX / amortisation + energy + maintenance); they are **not** a quotation.
7. Chart.js is loaded from a CDN; offline use still shows all numbers and tables but no charts.

### 3.2 Life conversion table

1. One representative load level per item (no load spectrum, no Miner damage accumulation).
2. ISO 6336 is used in a reduced form (`L_h = L_rated·(T_rated/T_actual)^3`); the full factor set (KA, KV, KHβ, …) and the bending branch are not evaluated.
3. ISO 281 `a_iso` (lubrication / contamination) is replaced by a single surrogate factor.
4. Belt, chain and cam exponents are engineering approximations pending supplier data.
5. Battery model mixes supplier cycle count, DoD scaling and a cold factor; the 8-year calendar cap and the 1.15 cold factor are placeholders.
6. Not covered: structural / weld fatigue of frame and rails, bolt preload relaxation, seals, hoses, controls and electronics, cold-start power capability.
7. Lives are treated as independent; no maintenance downtime, spare-parts policy or condition monitoring.
8. "OK" is a screening flag only — it is **not** a design release or a safety clearance.

---

## 4. Open questions / 待确认问题 / 確認事項

**To PM**

1. Is 35 totes/h an average or a peak? The tool currently uses `800 totes/day ÷ 22.5 h × 1.2 = 40.9 totes/h` as the design point.
2. What does "design life 10,000 h" mean — operating hours, calendar life, or MTBF? The whole life table is compared against it.
3. Task mix split: outbound vs replenishment vs relocation (drives port and lift duty).
4. Is the 90 % availability target technical availability only, or does it include charging and rescue?
5. Shift calendar: is 350 operating days per year correct?

**To mechanical**

1. Wheel bearing selection / rating `C` and equivalent load `P` — the current defaults produce 0.72× of design life (REPLACE).
2. Wheel, gearbox, belt, chain and cam rated data from the intended suppliers.
3. Actual dynamic load factor and load spectrum for the wheel and the cam.
4. Cold-zone lubrication and PU wheel hardness (the 0.9 temperature factor must be confirmed or replaced).
5. Is a battery-swap variant worth evaluating (it changes the availability model materially)?

**To electrical**

1. Battery chemistry, capacity, DoD window and cycle-life curve at 0…+8 °C.
2. Charger power and charging strategy, and whether charging is allowed inside the cold zone.
3. Motor hot-spot temperature, insulation class and measured winding rise (insulation life is exponential in temperature).
4. Cold-start current capability and its effect on the availability factor.

**Safety / cost / supplier lock-in** — none of these decisions are taken in this round. Any item above that changes safety, cost materially, or locks a supplier must go back to the user for confirmation before v0.2.

---

## 5. Version policy / 版本管理 / バージョン管理

- Every future update is saved as a **new file** (`..._v0.2_<YYYY-MM-DD>`), never overwriting. Old versions stay in this directory.
- This `index.md` is the registry: version, date, change summary, owner, status, file path, known limitations.
- The PM《产品需求表 v0.1》is not yet available; when it lands, differences against the v0.3 baseline used here will be listed in section 1 of this file before any re-issue.
- Files > 50 MB (STEP/CAD) are not stored here; none in this round.
- No Git push, no change to `main`, no existing repository file modified — this round only creates the three files above.
