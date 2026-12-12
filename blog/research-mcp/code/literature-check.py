#!/usr/bin/env python3
"""用公开 Crossref 元数据缓存检查教学引用；仅使用 Python 标准库。

本程序不联网，不连接 Zotero，不调用 MCP，也不读取论文全文。
它只检查 DOI 格式，以及本文缓存中的题名、年份是否与待核条目一致。
缓存未命中必须留待在线查证，不能据此判断 DOI 不存在。
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import unicodedata
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parent


def normalize_doi(value: str) -> str:
    """移除常见 DOI 链接前缀，统一大小写；不擅自修补 DOI 后缀。"""
    value = value.strip().lower()
    value = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", value)
    return re.sub(r"^doi:\s*", "", value)


def normalize_title(value: str) -> str:
    """忽略大小写、标点及空白差别；仍要求题名字词完全一致。"""
    value = unicodedata.normalize("NFKC", value).casefold()
    return "".join(char for char in value if char.isalnum())


def check_reference(row: dict, canonical: dict[str, dict]) -> dict:
    """返回可核查的比较结果，不输出“真实/虚假文献”的最终判断。"""
    doi = normalize_doi(row["doi"])
    result = {
        "id": row["id"],
        "normalized_doi": doi,
        "status": "",
        "details": [],
        "source_url": "",
        "fulltext_support": "NOT_ASSESSED",
    }
    # 这一正则只识别常见 DOI 字符串形态，不能证明 DOI 已注册。
    if not re.fullmatch(r"10\.\d{4,9}/\S+", doi):
        result["status"] = "DOI_FORMAT_ERROR"
        result["details"].append("不符合本例采用的常见 DOI 字符串格式")
        return result

    if doi not in canonical:
        result["status"] = "NOT_IN_CACHE"
        result["details"].append("本文缓存未收录，须在线查证；不能判定为不存在")
        return result

    record = canonical[doi]
    result["source_url"] = record["source_url"]
    title_mismatch = normalize_title(row["title"]) != normalize_title(record["title"])
    year_mismatch = str(row["year"]) != str(record["year"])
    if title_mismatch:
        result["details"].append("题名不同；缓存题名为：" + record["title"])
    if year_mismatch:
        result["details"].append("年份不同；本例采用的出版年为：" + str(record["year"]))

    if title_mismatch and year_mismatch:
        result["status"] = "TITLE_AND_YEAR_MISMATCH"
    elif title_mismatch:
        result["status"] = "TITLE_MISMATCH"
    elif year_mismatch:
        result["status"] = "YEAR_MISMATCH"
    else:
        result["status"] = "MATCH"
        result["details"].append("DOI、规范化题名及出版年与缓存一致")
    return result


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--canonical", type=Path, default=HERE / "literature-canonical.json")
    parser.add_argument("--input", type=Path, default=HERE / "literature-fixtures.json")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "results" / "literature")
    args = parser.parse_args()

    records = json.loads(args.canonical.read_text(encoding="utf-8"))["records"]
    canonical = {normalize_doi(record["doi"]): record for record in records}
    fixture = json.loads(args.input.read_text(encoding="utf-8"))
    rows = [check_reference(row, canonical) for row in fixture["references"]]

    # 教学输入已给出预期标签，用于检查已知错误是否得到相应提示。
    # 通过此检查只表示这 7 条构造输入的处理符合预期，不是泛化准确率。
    expectations = {row["id"]: row["expected_status"] for row in fixture["references"]}
    checks = [{"id": row["id"], "expected": expectations[row["id"]],
               "actual": row["status"], "passed": expectations[row["id"]] == row["status"]}
              for row in rows]
    report = {
        "input_type": fixture["input_type"],
        "method": "offline_doi_title_year_comparison",
        "canonical_records": len(canonical),
        "references_checked": len(rows),
        "status_counts": dict(Counter(row["status"] for row in rows)),
        "fixture_checks_passed": sum(check["passed"] for check in checks),
        "fixture_checks": checks,
        "results": rows,
    }
    args.output_dir.mkdir(parents=True, exist_ok=True)
    (args.output_dir / "reference-check.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    with (args.output_dir / "reference-check.csv").open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            writer.writerow({**row, "details": "；".join(row["details"])})

    for row in rows:
        print(f'{row["id"]}: {row["status"]}')
    print(f'教学样例检查：{report["fixture_checks_passed"]}/{len(rows)} 符合预期')
    print("全文支持程度：本程序未检查")
    if not all(check["passed"] for check in checks):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
