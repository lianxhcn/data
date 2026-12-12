"""从公开 Data360 MCP 获取中国、印度 2020–2024 年实际人均 GDP。

运行：python code/econ-data360-demo.py
只需要 Python 3.10+ 和 curl。保留全部请求、原始响应、口径与校验值。
这是真实 MCP 客户端调用，不依赖大模型，也不需要本例作者的账户。
"""
from __future__ import annotations

import csv
from decimal import Decimal
import importlib.util
import json
from pathlib import Path


def load_probe():
    path = Path(__file__).with_name("econ-mcp-probe.py")
    spec = importlib.util.spec_from_file_location("econ_probe", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main() -> None:
    probe = load_probe()
    session = probe.initialize()
    available = {tool["name"] for tool in probe.list_tools(session)}
    needed = {"data360_search_indicators", "data360_get_metadata",
              "data360_get_disaggregation", "data360_get_data"}
    if not needed.issubset(available):
        raise RuntimeError("服务的工具列表已改变，请先核对新 schema。")

    # 不按搜索第一名取值。先发现候选指标，再核对指标代码与口径。
    found = probe.call_tool("04-search", "data360_search_indicators", {
        "query": "GDP per capita", "required_country": "CHN;IND",
        "database": "wdi", "limit": 5}, 50, session)
    target = "WB_WDI_NY_GDP_PCAP_KD"
    candidates = [row for row in found.get("indicators", []) if row["idno"] == target]
    if len(candidates) != 1:
        raise RuntimeError("当前搜索页没有唯一目标指标，不能用相似名称的指标替代。")
    indicator = candidates[0]
    common = {"database_id": indicator["database_id"], "indicator_id": target,
              "required_country": "CHN;IND"}
    metadata = probe.call_tool("05-metadata", "data360_get_metadata",
                              {**common, "fetch_disaggregation": False}, 51, session)
    info = metadata["indicator_metadata"]
    if info["periodicity"] != "Annual" or info["measurement_unit"] != "constant 2015 US$":
        raise RuntimeError("指标频率或单位与本例设定不符，停止计算。")
    dimensions = probe.call_tool("06-dimensions", "data360_get_disaggregation", common, 52, session)
    unit = [row for row in dimensions["dimensions"] if row["field_name"] == "UNIT_MEASURE"]
    if len(unit) != 1 or "USD_K_2015" not in unit[0].get("field_value", []):
        raise RuntimeError("服务没有返回本例要求的单位编码。")

    records, offset = [], 0
    for page in range(10):
        data = probe.call_tool(f"07-data-{page:02d}", "data360_get_data", {
            "database_id": indicator["database_id"], "indicator_id": target,
            "country_code": "CHN;IND", "start_year": 2020, "end_year": 2024,
            "disaggregation_filters": {"UNIT_MEASURE": "USD_K_2015"},
            "ref_area_filter": "none", "limit": 100, "offset": offset}, 60 + page, session)
        records.extend(data.get("data", []))
        if not data.get("has_more"):
            break
        new_offset = data.get("next_offset")
        if new_offset is None or new_offset <= offset:
            raise RuntimeError("分页指针未前进，不能声明数据完整。")
        offset = new_offset
    else:
        raise RuntimeError("超过本例允许的页数，请检查筛选条件。")

    # 两国 × 五年应为十个唯一观测；缺失不补零，不由模型估算。
    keys = [(row["REF_AREA"], int(row["TIME_PERIOD"])) for row in records]
    expected = {(country, year) for country in ("CHN", "IND") for year in range(2020, 2025)}
    if len(keys) != len(set(keys)) or set(keys) != expected:
        raise RuntimeError("国家-年份组合缺失或重复，不能生成本例的完整表。")
    for row in records:
        if row["UNIT_MEASURE"] != "USD_K_2015" or int(row["UNIT_MULT"]) != 0:
            raise RuntimeError("返回值的单位或数量级改变，停止解释。")
        if row.get("OBS_VALUE") in (None, "", "."):
            raise RuntimeError("返回缺失值，需报告缺失，不能补零。")
        if not Decimal(row["OBS_VALUE"]).is_finite():
            raise RuntimeError("观测值不是有限数值。")

    path = probe.OUT / "gdp-data.csv"
    with path.open("w", newline="", encoding="utf-8") as stream:
        writer = csv.DictWriter(stream, fieldnames=[
            "REF_AREA", "TIME_PERIOD", "OBS_VALUE", "UNIT_MEASURE", "UNIT_MULT", "claim_id"])
        writer.writeheader()
        for row in sorted(records, key=lambda row: (row["REF_AREA"], row["TIME_PERIOD"])):
            writer.writerow({name: row[name] for name in writer.fieldnames})
    (probe.OUT / "indicator-metadata.json").write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2), encoding="utf-8")
    print("SUCCESS: 10 observations; 2 countries; 5 years; no missing or duplicate keys.")
    print("单位: constant 2015 US$；频率: Annual；发布日期:", info.get("date_released"))
    print("数据和完整响应:", probe.OUT)


if __name__ == "__main__":
    main()
