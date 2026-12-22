#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""OKS-4W 交付物站点发布脚本 / Deliverables site publisher.

用途：从两个源 manifest（product / system）聚合全部网页交付物，复制为站点副本，
为每个文档族生成稳定的 latest 入口，产出 site/manifest.json，并把数据注入
site/index.html。脚本可重复执行（幂等）：已发布的版本文件内容一致时跳过，
内容不一致时拒绝覆盖（历史版本不可覆盖，需提升版本号后重新发布）。

用法 / Usage:
    python3 site/publish.py
    python3 site/publish.py --source-root /home/trae/deploy/2026-12-22

只读源目录，只写 site/ 下的部署副本；不修改源 HTML 内容。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
import zipfile
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple
from urllib.parse import quote

SITE_DIR = Path(__file__).resolve().parent
DEFAULT_SOURCE_ROOT = Path("/home/trae/deploy/2026-12-22")
# 站点公开地址（Trae 一键部署）。部署地址变化时改这一行，或用 --base-url 覆盖。
BASE_URL = "https://37r7xjii1uozqpa5wls.traesite.cn"
CATEGORIES = ("product", "system")
DEFAULT_SHARED_ROOT = Path(
    "/trae/shared/agv2_0648a9aa9a7f9228b0616823444431c06161e3d8/exchange-2026-12-20"
)

# 分组显示名（三语）。key 与源 manifest 的 category 一致。
GROUPS: List[Dict[str, Any]] = [
    {
        "key": "product",
        "name": {"zh": "产品", "en": "Product", "ja": "製品"},
        "desc": {
            "zh": "客户关注点、方案评估架构、需求表与参考需求评估",
            "en": "Customer focus, evaluation framework, requirements and reference assessment",
            "ja": "顧客着眼点、評価アーキテクチャ、要求仕様、参考要求評価",
        },
    },
    {
        "key": "system",
        "name": {"zh": "系统", "en": "System", "ja": "システム"},
        "desc": {
            "zh": "系统产能仿真与机器人方案评分工具",
            "en": "Throughput simulation and scheme scoring tools",
            "ja": "システム生産能力シミュレーションと方案スコアリングツール",
        },
    },
]

# 文档族元信息：稳定 slug + 三语名称 + 一句话说明（按族给出，不随版本变化）。
# 新增文档族时在此补一条，即可获得稳定的 latest URL 与三语入口文案；
# 未登记的新族会回退为 family-<hash> 的 slug，且入口页仅显示中文原文。
FAMILY_META: Dict[str, Dict[str, Any]] = {
    "客户关注点清单": {
        "slug": "customer-focus-checklist",
        "name": {
            "zh": "客户关注点清单",
            "en": "Customer Focus Checklist",
            "ja": "顧客着眼点リスト",
        },
        "summary": {
            "zh": "从客户视角梳理关注维度与关注点，落实三工种答复、参数基线与待关闭问题。",
            "en": "Customer-side concerns by dimension, with engineering answers, parameter baseline and open items.",
            "ja": "顧客視点の着眼点を整理し、各職種の回答・パラメータ基準・未決事項を記録。",
        },
    },
    "产品方案评估架构": {
        "slug": "solution-evaluation-framework",
        "name": {
            "zh": "产品方案评估架构",
            "en": "Solution Evaluation Framework",
            "ja": "製品方案評価アーキテクチャ",
        },
        "summary": {
            "zh": "指标字典、成本公式与权重体系，定义方案评分与门控规则。",
            "en": "Metric dictionary, cost formulas and weight system that define scoring and gating rules.",
            "ja": "指標辞書・コスト式・重み体系により、評価とゲート規則を定義。",
        },
    },
    "产品需求表": {
        "slug": "product-requirements",
        "name": {
            "zh": "产品需求表",
            "en": "Product Requirements",
            "ja": "製品要求仕様",
        },
        "summary": {
            "zh": "分级需求条目、判据、MoSCoW 优先级、来源追溯与验证方式。",
            "en": "Levelled requirements with criteria, MoSCoW priority, traceability and verification method.",
            "ja": "階層化した要求項目、判定基準、MoSCoW 優先度、出所追跡と検証方法。",
        },
    },
    "参考需求评估报告": {
        "slug": "reference-requirements-assessment",
        "name": {
            "zh": "参考需求评估报告",
            "en": "Reference Requirements Assessment",
            "ja": "参考要求評価レポート",
        },
        "summary": {
            "zh": "对《REQ-PHY-AGV-021》关键声明的逐项判定与可复算核对。",
            "en": "Item-by-item verdict on the key claims of REQ-PHY-AGV-021 with reproducible checks.",
            "ja": "REQ-PHY-AGV-021 の主要記述に対する項目別判定と再計算可能な検証。",
        },
    },
    "系统仿真工具": {
        "slug": "system-simulator",
        "name": {
            "zh": "系统仿真工具",
            "en": "System Throughput Simulator",
            "ja": "システムシミュレーションツール",
        },
        "summary": {
            "zh": "仓库产能仿真：逐箱行走距离、顶升与换向次数、能耗与周期输出。",
            "en": "Warehouse throughput simulation: per-tote travel distance, lifts, turns, energy and cycle time.",
            "ja": "倉庫生産能力シミュレーション：箱ごとの走行距離・リフト・旋回回数・消費エネルギー・周期。",
        },
    },
    "机器人方案评分工具": {
        "slug": "scheme-scoring-tool",
        "name": {
            "zh": "机器人方案评分工具",
            "en": "Scheme Scoring Tool",
            "ja": "ロボット方案スコアリングツール",
        },
        "summary": {
            "zh": "数据驱动的整机方案评分：门控、两层权重、排名、权衡图与导入导出。",
            "en": "Data-driven scheme scoring: gating, two-level weights, ranking, trade-off charts and import/export.",
            "ja": "データ駆動の方案評価：ゲート、二層重み、順位、トレードオフ図、入出力。",
        },
    },
}

INDEX_MARK_RE = re.compile(r"/\* SITE_DATA:START \*/.*?/\* SITE_DATA:END \*/", re.S)
DELIV_MARK_RE = re.compile(r"/\* DELIV_DATA:START \*/.*?/\* DELIV_DATA:END \*/", re.S)
VERSION_RE = re.compile(r"_v(\d+(?:\.\d+)*)_")
DEMO_FAMILY_RE = re.compile(r"^(.*?)_v\d")

# 共享盘交换目录的显示名（三语）。
SHARED_DIR_NAMES: Dict[str, Dict[str, str]] = {
    "pm": {"zh": "产品经理 · 工作稿", "en": "Product manager · working", "ja": "プロダクトマネージャー · 作業版"},
    "pm-review": {"zh": "产品经理 · 复核", "en": "Product manager · review", "ja": "プロダクトマネージャー · レビュー"},
    "pm-final": {"zh": "产品经理 · 定稿", "en": "Product manager · final", "ja": "プロダクトマネージャー · 確定版"},
    "se": {"zh": "系统工程师 · 工作稿", "en": "System engineer · working", "ja": "システムエンジニア · 作業版"},
    "se-final": {"zh": "系统工程师 · 定稿", "en": "System engineer · final", "ja": "システムエンジニア · 確定版"},
    "se-release": {"zh": "系统工程师 · 发布版", "en": "System engineer · release", "ja": "システムエンジニア · リリース版"},
}

# 共享盘文件名 → 三语标题（按前缀匹配，长前缀在前）。
DOC_TITLE_RULES: List[Tuple[str, Dict[str, str]]] = [
    ("评分工具复验结论", {"zh": "评分工具复验结论", "en": "Scoring tool re-verification conclusion", "ja": "評価ツール再検証結論"}),
    ("评分工具复核意见", {"zh": "评分工具复核意见", "en": "Scoring tool review comments", "ja": "評価ツールレビュー意見"}),
    ("评分指标字典", {"zh": "评分指标字典", "en": "Scoring metric dictionary", "ja": "評価指標辞書"}),
    ("自测说明_评分工具", {"zh": "评分工具自测说明", "en": "Scoring tool self-test notes", "ja": "評価ツール自己テスト説明"}),
    ("参考数据可用清单", {"zh": "参考数据可用清单", "en": "Reference data availability list", "ja": "参考データ可用性リスト"}),
    ("参考需求评估报告", {"zh": "参考需求评估报告", "en": "Reference requirements assessment", "ja": "参考要求評価レポート"}),
    ("产品需求表", {"zh": "产品需求表", "en": "Product requirements", "ja": "製品要求仕様"}),
    ("机器人方案评分工具", {"zh": "机器人方案评分工具", "en": "Scheme scoring tool", "ja": "ロボット方案スコアリングツール"}),
    ("OKS-4W_评分结果_demo", {"zh": "OKS-4W 评分结果 demo", "en": "OKS-4W scoring result demo", "ja": "OKS-4W 評価結果デモ"}),
    ("OKS-4W_评分卡_demo", {"zh": "OKS-4W 评分卡 demo", "en": "OKS-4W scorecard demo", "ja": "OKS-4W 評価カードデモ"}),
    ("index.md", {"zh": "目录索引（版本台账）", "en": "Directory index (version ledger)", "ja": "ディレクトリ索引（版管理台帳）"}),
]

# 站点自身文件的显示名（三语），按站点相对路径匹配。
SITE_FILE_NAMES: Dict[str, Dict[str, str]] = {
    "index.html": {"zh": "站点入口页", "en": "Site entry page", "ja": "サイト入口ページ"},
    "deliverables.html": {"zh": "交付资料页", "en": "Deliverables page", "ja": "成果物ページ"},
    "manifest.json": {"zh": "站点清单", "en": "Site manifest", "ja": "サイトマニフェスト"},
    "deliverables-bundle.zip": {"zh": "全部交付资料打包", "en": "Full deliverables bundle", "ja": "全成果物パッケージ"},
    "README.md": {"zh": "发布与迭代说明", "en": "Publishing guide", "ja": "公開・反復手順"},
    "publish.py": {"zh": "发布脚本", "en": "Publish script", "ja": "公開スクリプト"},
    "favicon.ico": {"zh": "站点图标", "en": "Site icon", "ja": "サイトアイコン"},
    "deliverables/source-manifests/product-manifest.json": {
        "zh": "产品源清单", "en": "Product source manifest", "ja": "製品ソースマニフェスト"
    },
    "deliverables/source-manifests/system-manifest.json": {
        "zh": "系统源清单", "en": "System source manifest", "ja": "システムソースマニフェスト"
    },
}

# 已核对的实际缺口（不编造）：本环境确实不存在的内容列在这里。
GAPS: List[Dict[str, str]] = [
    {
        "zh": "只覆盖产品与系统两个角色；机械、电气、测试角色的交付物在本环境的 deploy 目录与共享盘中均不存在。",
        "en": "Only the product and system tracks are covered; mechanical, electrical and testing deliverables are absent from both the deploy directory and the shared exchange folder in this environment.",
        "ja": "対象は製品とシステムの 2 トラックのみ。機械・電気・試験の成果物は本環境の deploy ディレクトリにも共有フォルダにも存在しません。",
    },
    {
        "zh": "共享盘仅存在 exchange-2026-12-20 一个交换批次，没有更早批次可归档。",
        "en": "The shared folder holds only the exchange-2026-12-20 batch; no earlier batch exists to archive.",
        "ja": "共有フォルダには exchange-2026-12-20 の 1 バッチのみで、それ以前のバッチはありません。",
    },
    {
        "zh": "deploy/2026-12-22/product 与 system 目录下没有 index.md 版本台账；只有共享盘的 pm/index.md 与 se-release/index.md 可用于追溯。",
        "en": "The deploy/2026-12-22 product and system directories contain no index.md version ledger; only pm/index.md and se-release/index.md in the shared folder provide traceability.",
        "ja": "deploy/2026-12-22 の product・system には index.md の版管理台帳がありません。追跡には共有フォルダの pm/index.md と se-release/index.md のみ使用できます。",
    },
    {
        "zh": "无 CAD/STEP、BOM、图纸 PDF 等大件；按团队规范此类文件应在 index.md 记录云端链接，本环境未提供相应台账，故未收录。",
        "en": "No CAD/STEP, BOM or drawing PDFs are present; team rules require cloud links in index.md for such files, and no such ledger was provided here, so nothing was collected.",
        "ja": "CAD/STEP・BOM・図面 PDF などの大容量ファイルはありません。チーム規程では index.md にクラウドリンクを記録することになっていますが、本環境に台帳がないため未収録です。",
    },
]



class PublishError(RuntimeError):
    """发布过程中的可预期错误（源缺失、历史覆盖冲突等）。"""


def sha256_of(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def version_key(version: str) -> Tuple[int, ...]:
    """把 v0.3 之类的版本号转成可排序元组。"""
    match = re.match(r"^v?(\d+(?:\.\d+)*)$", version or "")
    if not match:
        return (0,)
    return tuple(int(part) for part in match.group(1).split("."))


def display_name(filename: str) -> str:
    """从文件名推导文档族名：「系统仿真工具_v0.3_2026-12-20.html」→「系统仿真工具」。"""
    match = DEMO_FAMILY_RE.match(filename)
    return match.group(1) if match else Path(filename).stem


def family_meta(family: str) -> Dict[str, Any]:
    """取族的元信息；未登记时回退为稳定 hash slug 与中文原名。"""
    if family in FAMILY_META:
        return FAMILY_META[family]
    slug = "family-" + hashlib.sha1(family.encode("utf-8")).hexdigest()[:10]
    zh = {"zh": family, "en": family, "ja": family}
    return {"slug": slug, "name": zh, "summary": zh, "registered": False}


def load_source_manifest(source_root: Path, category: str) -> Dict[str, Any]:
    path = source_root / category / "manifest.json"
    if not path.is_file():
        raise PublishError(f"缺少源 manifest: {path}")
    with path.open(encoding="utf-8") as handle:
        data = json.load(handle)
    data["_path"] = str(path)
    data["_sha256"] = sha256_of(path)
    return data


def collect_families(source_root: Path) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]], List[Dict[str, Any]]]:
    """聚合两个源 manifest，返回 (分组, 族列表, 源清单信息)。"""
    families: Dict[Tuple[str, str], Dict[str, Any]] = {}
    demo_entries: List[Tuple[str, Dict[str, Any]]] = []
    sources: List[Dict[str, Any]] = []

    for category in CATEGORIES:
        manifest = load_source_manifest(source_root, category)
        sources.append(
            {
                "category": category,
                "path": manifest["_path"],
                "sha256": manifest["_sha256"],
                "file_count": len(manifest.get("files", [])),
            }
        )
        for entry in manifest.get("files", []):
            kind = entry.get("type", "html")
            filename = entry["filename"]
            if kind != "html":
                demo_entries.append((category, entry))
                continue
            family = entry.get("doc_family") or display_name(filename)
            key = (category, family)
            bucket = families.setdefault(
                key,
                {"category": category, "family": family, "versions": [], "companions": {}},
            )
            bucket["versions"].append(
                {
                    "filename": filename,
                    "title": entry.get("title") or Path(filename).stem,
                    "version": entry.get("version") or "",
                    "date": entry.get("date") or "",
                    "is_latest": bool(entry.get("is_latest", entry.get("latest", False))),
                    "description": entry.get("description") or "",
                    "sha256": entry.get("sha256") or "",
                    "bytes": int(entry.get("size_bytes", entry.get("bytes", 0)) or 0),
                }
            )

    # 配套数据（评分工具 demo JSON/CSV）按「for_」字段挂到对应版本上。
    for category, entry in demo_entries:
        target = entry.get("for_") or ""
        filename = entry["filename"]
        family = display_name(target) if target else display_name(filename)
        bucket = families.get((category, family))
        if bucket is None:
            # 找不到宿主工具时不单独成族，避免入口页出现无意义的「数据族」。
            continue
        bucket["companions"].setdefault(entry.get("version") or "", []).append(
            {
                "filename": filename,
                "version": entry.get("version") or "",
                "date": entry.get("date") or "",
                "kind": Path(filename).suffix.lstrip(".").upper() or "DATA",
                "sha256": entry.get("sha256") or "",
                "bytes": int(entry.get("bytes", 0) or 0),
            }
        )

    families_out: List[Dict[str, Any]] = []
    for (category, family), bucket in families.items():
        meta = family_meta(family)
        versions = sorted(bucket["versions"], key=lambda v: (version_key(v["version"]), v["date"]))
        if not versions:
            continue
        flagged = [v for v in versions if v["is_latest"]]
        latest = flagged[-1] if flagged else versions[-1]
        for version in versions:
            version["latest"] = version is latest
            version["companions"] = bucket["companions"].get(version["version"], [])
        families_out.append(
            {
                "category": category,
                "family": family,
                "slug": meta["slug"],
                "name": meta["name"],
                "summary": meta["summary"],
                "registered": meta.get("registered", True),
                "versions": versions,
                "latest": {
                    "version": latest["version"],
                    "date": latest["date"],
                    "filename": latest["filename"],
                    "title": latest["title"],
                },
            }
        )

    group_order = {group["key"]: index for index, group in enumerate(GROUPS)}
    families_out.sort(key=lambda item: (group_order.get(item["category"], 99), item["slug"]))
    return GROUPS, families_out, sources


def publish_file(src: Path, dest: Path) -> str:
    """按字节复制版本文件；已存在且内容相同则跳过，内容不同则拒绝覆盖。"""
    if not src.is_file():
        raise PublishError(f"源文件不存在: {src}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    if dest.exists():
        if sha256_of(dest) == sha256_of(src):
            return "unchanged"
        raise PublishError(
            "拒绝覆盖已发布的历史文件：\n"
            f"  {dest}\n"
            "  源文件与已发布副本内容不一致。历史版本不可覆盖，请提升版本号后重新发布。"
        )
    shutil.copy2(src, dest)
    return "copied"


REDIRECT_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>latest · {filename}</title>
<link rel="canonical" href="{target}">
<meta name="robots" content="noindex">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' rx='7' fill='%23f2f3f5'/%3E%3Crect x='7.5' y='7.5' width='17' height='17' rx='4' fill='none' stroke='%232f6f8f' stroke-width='2.4'/%3E%3Ccircle cx='16' cy='16' r='3.3' fill='%232f6f8f'/%3E%3C/svg%3E">
<meta http-equiv="refresh" content="0; url={target}">
<style>
  html,body{{margin:0;padding:0;}}
  body{{background:#f2f3f5;color:#22262b;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Microsoft YaHei",Arial,sans-serif;
    font-size:14px;line-height:1.65;display:flex;min-height:100vh;align-items:center;justify-content:center;}}
  main{{background:#fff;border:1px solid #e4e7eb;border-radius:10px;padding:22px 26px;box-shadow:0 1px 3px rgba(20,30,40,.05);text-align:center;}}
  .lbl{{margin:0 0 6px;font-size:11px;letter-spacing:.14em;text-transform:uppercase;color:#79828c;}}
  .file{{margin:0 0 6px;font-size:14px;font-weight:600;}}
  .file a{{color:#2f6f8f;text-decoration:none;}}
  .file a:hover{{text-decoration:underline;}}
  .meta{{margin:0;font-size:12px;color:#79828c;font-variant-numeric:tabular-nums;}}
</style>
<script>window.location.replace("{target}");</script>
</head>
<body>
<main>
  <p class="lbl">latest</p>
  <p class="file"><a href="{target}">{filename}</a></p>
  <p class="meta">{version} · {date}</p>
</main>
</body>
</html>
"""


def write_redirect(dest: Path, target: str, filename: str, version: str, date: str) -> str:
    dest.parent.mkdir(parents=True, exist_ok=True)
    content = REDIRECT_TEMPLATE.format(
        target=target, filename=filename, version=version, date=date
    )
    if dest.exists() and dest.read_text(encoding="utf-8") == content:
        return "unchanged"
    dest.write_text(content, encoding="utf-8")
    return "written"


def resolve_shared_root(explicit: Optional[str]) -> Optional[Path]:
    """定位共享盘交换目录：显式参数优先，其次默认路径，最后取最新 exchange-*。"""
    if explicit:
        path = Path(explicit).expanduser()
        if not path.is_dir():
            raise PublishError(f"共享盘目录不存在: {path}")
        return path
    if DEFAULT_SHARED_ROOT.is_dir():
        return DEFAULT_SHARED_ROOT
    candidates = sorted(p for p in Path("/trae/shared").glob("*/exchange-*") if p.is_dir())
    if candidates:
        return candidates[-1]
    return None


def localized_doc_name(filename: str) -> Dict[str, str]:
    """共享盘文件名 → 三语标题；未登记时回退为文件主名。"""
    for prefix, names in DOC_TITLE_RULES:
        if filename.startswith(prefix):
            return names
    stem = Path(filename).stem
    return {"zh": stem, "en": stem, "ja": stem}


def version_date_from_name(filename: str) -> Tuple[str, str]:
    match = re.search(r"_v(\d+(?:\.\d+)*)_(\d{4}-\d{2}-\d{2})", filename)
    return (match.group(1), match.group(2)) if match else ("", "")


def collect_shared(shared_root: Optional[Path]) -> List[Dict[str, Any]]:
    """复制共享盘交换件到 deliverables/shared/<批次>/<子目录>/ 并返回清单。"""
    if shared_root is None:
        return []
    batches: List[Dict[str, Any]] = []
    for sub in sorted(p for p in shared_root.iterdir() if p.is_dir()):
        files: List[Dict[str, Any]] = []
        for src in sorted(p for p in sub.iterdir() if p.is_file()):
            dest = SITE_DIR / "deliverables" / "shared" / shared_root.name / sub.name / src.name
            publish_file(src, dest)
            version, date = version_date_from_name(src.name)
            files.append(
                {
                    "filename": src.name,
                    "name": localized_doc_name(src.name),
                    "version": version,
                    "date": date,
                    "path": dest.relative_to(SITE_DIR).as_posix(),
                    "bytes": dest.stat().st_size,
                    "sha256": sha256_of(dest),
                }
            )
        if not files:
            continue
        batches.append(
            {
                "key": sub.name,
                "name": SHARED_DIR_NAMES.get(
                    sub.name, {"zh": sub.name, "en": sub.name, "ja": sub.name}
                ),
                "files": files,
            }
        )
    return batches


def collect_site_files(source_root: Path) -> List[Dict[str, Any]]:
    """站点自身文件与两份源清单，作为独立下载分区。"""
    manifest_dir = SITE_DIR / "deliverables" / "source-manifests"
    manifest_dir.mkdir(parents=True, exist_ok=True)
    for category in CATEGORIES:
        src = source_root / category / "manifest.json"
        if src.is_file():
            publish_file(src, manifest_dir / f"{category}-manifest.json")
    entries: List[Dict[str, Any]] = []
    for rel, names in SITE_FILE_NAMES.items():
        path = SITE_DIR / rel
        if not path.is_file():
            continue
        entries.append(
            {
                "path": rel,
                "name": names,
                "bytes": path.stat().st_size,
                "sha256": sha256_of(path),
            }
        )
    return entries


def build_bundle() -> Dict[str, Any]:
    """把整个站点（不含旧包）打成确定性 zip，重复执行得到同一份字节。"""
    target = SITE_DIR / "deliverables-bundle.zip"
    tmp = SITE_DIR / ".deliverables-bundle.zip.tmp"
    entries = sorted(
        p
        for p in SITE_DIR.rglob("*")
        if p.is_file() and p != target and p.name != tmp.name and ".git" not in p.parts
    )
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as archive:
        for path in entries:
            info = zipfile.ZipInfo(path.relative_to(SITE_DIR).as_posix(), (2026, 12, 22, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            archive.writestr(info, path.read_bytes())
    tmp.replace(target)
    return {
        "path": target.name,
        "bytes": target.stat().st_size,
        "sha256": sha256_of(target),
        "file_count": len(entries),
    }


def inject_deliverables(deliverables_data: Dict[str, Any]) -> None:
    page = SITE_DIR / "deliverables.html"
    if not page.is_file():
        raise PublishError(f"缺少交付资料页模板: {page}")
    html = page.read_text(encoding="utf-8")
    if not DELIV_MARK_RE.search(html):
        raise PublishError("deliverables.html 缺少 /* DELIV_DATA:START */ ... /* DELIV_DATA:END */ 数据标记")
    payload = json.dumps(deliverables_data, ensure_ascii=False, indent=2)
    block = "/* DELIV_DATA:START */\nconst DELIV_DATA = " + payload + ";\n/* DELIV_DATA:END */"
    page.write_text(DELIV_MARK_RE.sub(lambda _: block, html, count=1), encoding="utf-8")


def build_site(source_root: Path, shared_root: Optional[Path] = None) -> Dict[str, Any]:
    groups, families, sources = collect_families(source_root)
    report: Dict[str, int] = {"copied": 0, "unchanged": 0, "redirects": 0, "companions": 0}
    manifest_families: List[Dict[str, Any]] = []

    for item in families:
        category, slug = item["category"], item["slug"]
        versions_out: List[Dict[str, Any]] = []
        for version in item["versions"]:
            src = source_root / category / version["filename"]
            rel_dir = f"{category}/{version['date']}"
            dest = SITE_DIR / rel_dir / version["filename"]
            status = publish_file(src, dest)
            report["copied" if status == "copied" else "unchanged"] += 1
            versions_out.append(
                {
                    "version": version["version"],
                    "date": version["date"],
                    "title": version["title"],
                    "description": version["description"],
                    "path": f"{rel_dir}/{version['filename']}",
                    "sha256": sha256_of(dest),
                    "bytes": dest.stat().st_size,
                    "latest": version["latest"],
                    "companions": [],
                }
            )
            for companion in version["companions"]:
                csrc = source_root / category / companion["filename"]
                cdest = SITE_DIR / rel_dir / companion["filename"]
                publish_file(csrc, cdest)
                report["companions"] += 1
                versions_out[-1]["companions"].append(
                    {
                        "filename": companion["filename"],
                        "version": companion["version"],
                        "kind": companion["kind"],
                        "path": f"{rel_dir}/{companion['filename']}",
                        "sha256": sha256_of(cdest),
                        "bytes": cdest.stat().st_size,
                    }
                )

        latest = next(version for version in versions_out if version["latest"])
        # latest.html 位于 site/<category>/<slug>/，故回退两级后接完整相对路径。
        target = "/".join(quote(part) for part in ("../../" + latest["path"]).split("/"))
        latest_file = SITE_DIR / category / slug / "latest.html"
        write_redirect(latest_file, target, latest["path"].split("/")[-1], latest["version"], latest["date"])
        report["redirects"] += 1

        manifest_families.append(
            {
                "key": slug,
                "family": item["family"],
                "category": category,
                "name": item["name"],
                "summary": item["summary"],
                "translations_registered": item["registered"],
                "latest": {
                    "version": latest["version"],
                    "date": latest["date"],
                    "title": latest["title"],
                    "path": latest["path"],
                    "url": f"{category}/{slug}/latest.html",
                },
                "versions": versions_out,
            }
        )

    groups_out = []
    for group in groups:
        members = [f for f in manifest_families if f["category"] == group["key"]]
        groups_out.append(
            {
                "key": group["key"],
                "name": group["name"],
                "description": group["desc"],
                "families": members,
            }
        )

    now = datetime.now(timezone(timedelta(hours=8))).strftime("%Y-%m-%d %H:%M")
    totals = {
        "groups": len(groups_out),
        "families": len(manifest_families),
        "versions": sum(len(f["versions"]) for f in manifest_families),
        "companions": sum(len(v["companions"]) for f in manifest_families for v in f["versions"]),
        "published_files": report["copied"] + report["unchanged"] + report["companions"],
    }

    shared_batches = collect_shared(shared_root)
    site_files = collect_site_files(source_root)
    web_rows = [
        {
            "key": family["key"],
            "category": family["category"],
            "name": family["name"],
            "latest": family["latest"],
            "versions": [
                {
                    "version": version["version"],
                    "date": version["date"],
                    "path": version["path"],
                    "bytes": version["bytes"],
                    "latest": version["latest"],
                    "kind": "HTML",
                    "companions": [
                        {"path": c["path"], "bytes": c["bytes"], "kind": c["kind"]}
                        for c in version["companions"]
                    ],
                }
                for version in family["versions"]
            ],
        }
        for group in groups_out
        for family in group["families"]
    ]
    totals["web_files"] = sum(1 + len(v["companions"]) for row in web_rows for v in row["versions"])
    totals["shared_files"] = sum(len(batch["files"]) for batch in shared_batches)
    totals["deliverable_files"] = (
        totals["web_files"] + totals["shared_files"] + len(site_files) + 1
    )

    index_data = {
        "generated": now,
        "baseUrl": BASE_URL,
        "totals": totals,
        "groups": [
            {
                "key": group["key"],
                "name": group["name"],
                "description": group["description"],
                "families": [
                    {
                        "key": family["key"],
                        "name": family["name"],
                        "summary": family["summary"],
                        "latest": family["latest"],
                        "versions": [
                            {
                                "version": version["version"],
                                "date": version["date"],
                                "path": version["path"],
                                "title": version["title"],
                                "latest": version["latest"],
                                "companions": [
                                    {"path": c["path"], "kind": c["kind"], "version": c["version"]}
                                    for c in version["companions"]
                                ],
                            }
                            for version in family["versions"]
                        ],
                    }
                    for family in group["families"]
                ],
            }
            for group in groups_out
        ],
    }

    def deliverables_data(bundle: Optional[Dict[str, Any]]) -> Dict[str, Any]:
        files = list(site_files)
        if bundle:
            files.append(
                {
                    "path": bundle["path"],
                    "name": SITE_FILE_NAMES["deliverables-bundle.zip"],
                    "bytes": bundle["bytes"],
                    "sha256": bundle["sha256"],
                }
            )
        return {
            "generated": now,
            "baseUrl": BASE_URL,
            "totals": totals,
            "web": web_rows,
            "shared": shared_batches,
            "sharedBatch": shared_root.name if shared_root else "",
            "siteFiles": files,
            "gaps": GAPS,
            "bundle": bundle,
        }

    def write_outputs(bundle: Optional[Dict[str, Any]]) -> None:
        site_manifest = {
            "site": "OKS-4W 设计交付物站点 / OKS-4W deliverables site",
            "schema": 2,
            "generated": now,
            "base_url": BASE_URL,
            "entry": "index.html",
            "deliverables_page": "deliverables.html",
            "latest_scheme": "<category>/<family-slug>/latest.html → ../../<category>/<date>/<filename>",
            "source_manifests": sources,
            "shared_source": str(shared_root) if shared_root else None,
            "bundle": bundle,
            "totals": totals,
            "groups": groups_out,
            "families": manifest_families,
            "deliverables": {
                "web": web_rows,
                "shared": shared_batches,
                "site_files": site_files,
                "gaps": GAPS,
            },
        }
        (SITE_DIR / "manifest.json").write_text(
            json.dumps(site_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        inject_index(index_data)
        inject_deliverables(deliverables_data(bundle))

    # 两遍写出：先落页面与清单，再打包，最后回填包的大小与哈希（包内文件为回填前状态，
    # 避免 zip 自我引用导致哈希无法确定）。
    write_outputs(None)
    bundle = build_bundle()
    write_outputs(bundle)
    report["bundle"] = bundle["file_count"]
    return {"totals": totals, "report": report, "bundle": bundle}


def inject_index(index_data: Dict[str, Any]) -> None:
    index_path = SITE_DIR / "index.html"
    if not index_path.is_file():
        raise PublishError(f"缺少入口页模板: {index_path}")
    html = index_path.read_text(encoding="utf-8")
    if not INDEX_MARK_RE.search(html):
        raise PublishError("index.html 缺少 /* SITE_DATA:START */ ... /* SITE_DATA:END */ 数据标记")
    payload = json.dumps(index_data, ensure_ascii=False, indent=2)
    block = "/* SITE_DATA:START */\nconst SITE_DATA = " + payload + ";\n/* SITE_DATA:END */"
    index_path.write_text(INDEX_MARK_RE.sub(lambda _: block, html, count=1), encoding="utf-8")


def main(argv: Optional[Iterable[str]] = None) -> int:
    global BASE_URL
    parser = argparse.ArgumentParser(description="发布 OKS-4W 交付物静态站点（幂等）")
    parser.add_argument(
        "--source-root",
        default=str(DEFAULT_SOURCE_ROOT),
        help=f"源目录，需含 product/ 与 system/ 及其 manifest.json（默认 {DEFAULT_SOURCE_ROOT}）",
    )
    parser.add_argument(
        "--shared-root",
        default=None,
        help=f"共享盘交换目录，其下每个子目录作为一批交付件（默认 {DEFAULT_SHARED_ROOT}）",
    )
    parser.add_argument(
        "--base-url",
        default=BASE_URL,
        help="站点公开地址，写入清单用于回报（默认取脚本内 BASE_URL）",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)
    source_root = Path(args.source_root).expanduser().resolve()

    if args.base_url:
        BASE_URL = args.base_url

    try:
        shared_root = resolve_shared_root(args.shared_root)
        result = build_site(source_root, shared_root)
    except PublishError as error:
        print(f"[FAIL] {error}", file=sys.stderr)
        return 1

    totals, report = result["totals"], result["report"]
    bundle = result["bundle"]
    print(f"源目录: {source_root}")
    print(f"共享盘: {shared_root or '未找到，跳过共享交付件'}")
    print(f"站点目录: {SITE_DIR}")
    print(
        f"文档族 {totals['families']} · 版本 {totals['versions']} · 配套数据 {totals['companions']}"
    )
    print(f"新复制 {report['copied']} · 未变化 {report['unchanged']} · latest 重定向 {report['redirects']}")
    print(
        f"交付件 {totals['deliverable_files']} 个（网页 {totals['web_files']} / 共享 {totals['shared_files']}）"
    )
    print(f"打包 {bundle['path']} · {bundle['file_count']} 文件 · {bundle['bytes']} 字节")
    print(f"已生成 {SITE_DIR / 'manifest.json'}、{SITE_DIR / 'index.html'}、{SITE_DIR / 'deliverables.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
