"""教学数据审计的计算核心，同时提供 CLI。

从本文件定位配套数据，因此不依赖终端的当前工作目录。
数据为教学构造，不对应真实商店。只接受预先登记的数据和列名。
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
DATASETS = {"demo-sales": ROOT / "data" / "demo-sales.csv"}
NUMERIC_COLUMNS = {"sales": "教学单位", "cost": "教学单位"}


def summarize_dataset(dataset_id: str, column: str = "sales") -> dict:
    """计算指定列的非缺失均值；不会将空单元格当作零。"""
    if dataset_id not in DATASETS:
        raise ValueError("未知数据集。允许值: demo-sales")
    if column not in NUMERIC_COLUMNS:
        raise ValueError("未知数值列。允许值: sales, cost")
    path = DATASETS[dataset_id]
    # 同一次字节读取同时用于哈希和解析，保证指纹对应实际计算输入。
    raw = path.read_bytes()
    rows = list(csv.DictReader(raw.decode("utf-8-sig").splitlines()))
    values = []
    for row in rows:
        text = row[column].strip()
        if text == "":
            continue
        value = float(text)
        if not math.isfinite(value):
            raise ValueError("数值列含非有限值，停止计算")
        values.append(value)
    if not values:
        raise ValueError("指定列没有可用数值")
    return {
        "dataset_id": dataset_id,
        "column": column,
        "n_rows": len(rows),
        "n_observed": len(values),
        "n_missing": len(rows) - len(values),
        "mean": math.fsum(values) / len(values),
        "min": min(values),
        "max": max(values),
        "unit": NUMERIC_COLUMNS[column],
        "source_type": "teaching_constructed",
        "input_sha256": hashlib.sha256(raw).hexdigest(),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="审计配套教学 CSV")
    parser.add_argument("--dataset", default="demo-sales")
    parser.add_argument("--column", default="sales")
    args = parser.parse_args()
    try:
        result = summarize_dataset(args.dataset, args.column)
    except (ValueError, OSError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False), file=sys.stderr)
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
