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
from datetime import datetime, timezone, timedelta
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Tuple
from urllib.parse import quote

SITE_DIR = Path(__file__).resolve().parent
DEFAULT_SOURCE_ROOT = Path("/home/trae/deploy/2026-12-22")
BASE_URL = "https://herry0812.github.io/Robot-calculate/"
CATEGORIES = ("product", "system")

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
VERSION_RE = re.compile(r"_v(\d+(?:\.\d+)*)_")
DEMO_FAMILY_RE = re.compile(r"^(.*?)_v\d")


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


def build_site(source_root: Path) -> Dict[str, Any]:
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

    site_manifest = {
        "site": "OKS-4W 设计交付物站点 / OKS-4W deliverables site",
        "schema": 1,
        "generated": now,
        "base_url": BASE_URL,
        "entry": "index.html",
        "latest_scheme": "<category>/<family-slug>/latest.html → ../../<date>/<filename>",
        "source_manifests": sources,
        "totals": totals,
        "groups": groups_out,
        "families": manifest_families,
    }

    manifest_path = SITE_DIR / "manifest.json"
    manifest_path.write_text(
        json.dumps(site_manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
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
    inject_index(index_data)
    return {"totals": totals, "report": report}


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
    parser = argparse.ArgumentParser(description="发布 OKS-4W 交付物静态站点（幂等）")
    parser.add_argument(
        "--source-root",
        default=str(DEFAULT_SOURCE_ROOT),
        help=f"源目录，需含 product/ 与 system/ 及其 manifest.json（默认 {DEFAULT_SOURCE_ROOT}）",
    )
    args = parser.parse_args(list(argv) if argv is not None else None)
    source_root = Path(args.source_root).expanduser().resolve()

    try:
        result = build_site(source_root)
    except PublishError as error:
        print(f"[FAIL] {error}", file=sys.stderr)
        return 1

    totals, report = result["totals"], result["report"]
    print(f"源目录: {source_root}")
    print(f"站点目录: {SITE_DIR}")
    print(
        f"文档族 {totals['families']} · 版本 {totals['versions']} · 配套数据 {totals['companions']}"
    )
    print(f"新复制 {report['copied']} · 未变化 {report['unchanged']} · latest 重定向 {report['redirects']}")
    print(f"已生成 {SITE_DIR / 'manifest.json'}，已注入 {SITE_DIR / 'index.html'}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
