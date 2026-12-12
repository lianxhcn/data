"""离线复现第 03 篇的数表与图片；不会连接网络或覆盖原始数据。

运行：python code/econ-reproduce.py
依赖：python -m pip install -r code/econ-requirements.txt
输入为本系列保存的真实 Data360 MCP 响应及 FRED 官方 CSV。
"""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import platform

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE = ROOT / "evidence" / "econ"
OUT = ROOT / "results" / "econ"


def verify(data: Path, receipt: Path) -> dict:
    """用随原始响应保存的 SHA-256 校验文件，避免无声混入其他版本。"""
    record = json.loads(receipt.read_text(encoding="utf-8"))
    expected = record.get("body_sha256", record.get("sha256"))
    actual = hashlib.sha256(data.read_bytes()).hexdigest()
    if expected != actual:
        raise RuntimeError(f"原始文件校验失败：{data}")
    return {"path": str(data.relative_to(ROOT)), "sha256": actual,
            "url": record["url"],
            "retrieved_utc": record.get("retrieved_utc", record.get("time_utc"))}


def get_probe():
    path = Path(__file__).with_name("econ-mcp-probe.py")
    spec = importlib.util.spec_from_file_location("econ_probe", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def read_monthly(path: Path, name: str) -> pd.DataFrame:
    """日期先补成完整月历，缺失保留 NaN；不把不相邻的两行当成相邻月份。"""
    frame = pd.read_csv(path, parse_dates=["observation_date"], na_values=["."])
    if list(frame.columns) != ["observation_date", name]:
        raise RuntimeError("CSV 列名与预期不符。")
    if frame["observation_date"].duplicated().any():
        raise RuntimeError("存在重复月份，不允许静默取平均。")
    dates = pd.date_range("2019-01-01", "2024-12-01", freq="MS")
    if len(frame) != len(dates):
        raise RuntimeError("原始 CSV 观测数不是本文基准的 72 个月。")
    if not frame["observation_date"].isin(dates).all():
        raise RuntimeError("存在样本范围之外或不是月初的日期。")
    frame[name] = pd.to_numeric(frame[name], errors="raise")
    return frame.set_index("observation_date").reindex(dates)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    sources = []
    for name in ("cpi", "unrate"):
        sources.append(verify(EVIDENCE / f"fred-{name}.response",
                              EVIDENCE / f"fred-{name}.json"))
    gdp_path = EVIDENCE / "mcp-session" / "10-gdp-data-explicit.response.txt"
    sources.append(verify(gdp_path, gdp_path.with_name("10-gdp-data-explicit.receipt.json")))

    # Data360 实际返回 SSE 文本。先解码 JSON-RPC，再读取结构化工具结果。
    response = get_probe().decode_response(gdp_path.read_text(encoding="utf-8"))
    result = response["result"]
    if result.get("isError"):
        raise RuntimeError("工具响应包含错误。")
    payload = result["structuredContent"]
    if payload.get("error") or payload.get("failed_validation") or payload.get("has_more"):
        raise RuntimeError("工具响应有业务错误、参数提示或尚未读取的分页。")
    gdp = pd.DataFrame(payload["data"])
    if set(gdp["UNIT_MEASURE"]) != {"USD_K_2015"} or set(gdp["UNIT_MULT"]) != {0}:
        raise RuntimeError("GDP 单位或数量级改变。")
    gdp["year"] = pd.to_numeric(gdp["TIME_PERIOD"], errors="raise").astype(int)
    gdp["gdp_pc_constant_2015_usd"] = pd.to_numeric(gdp["OBS_VALUE"], errors="raise")
    if gdp.duplicated(["REF_AREA", "year"]).any():
        raise RuntimeError("GDP 国家-年份重复。")
    expected = {(c, y) for c in ("CHN", "IND") for y in range(2020, 2025)}
    if set(zip(gdp["REF_AREA"], gdp["year"])) != expected:
        raise RuntimeError("GDP 国家-年份组合不完整。")
    if gdp["gdp_pc_constant_2015_usd"].isna().any():
        raise RuntimeError("GDP 包含缺失值。")
    gdp = gdp.sort_values(["REF_AREA", "year"])
    gdp.to_csv(OUT / "gdp-observations.csv", index=False, encoding="utf-8")
    wide = gdp.pivot(index="year", columns="REF_AREA", values="gdp_pc_constant_2015_usd")
    indexed = 100 * wide.div(wide.loc[2020])
    indexed.to_csv(OUT / "gdp-index-2020.csv", float_format="%.9f")
    growth = 100 * (wide.loc[2024] / wide.loc[2020] - 1)

    # CPIAUCSL 为指数，UNRATE 已是百分比；二者不能使用同一种“增长”变换。
    frame = read_monthly(EVIDENCE / "fred-cpi.response", "CPIAUCSL").join(
        read_monthly(EVIDENCE / "fred-unrate.response", "UNRATE"))
    frame.index.name = "observation_date"
    frame["inflation_yoy_pct"] = 100 * (frame["CPIAUCSL"] / frame["CPIAUCSL"].shift(12) - 1)
    frame["unemployment_mom_pp"] = frame["UNRATE"].diff()
    # 2019 年只为 2020 年同比提供基期；首 12 行同比自然缺失，不用零替代。
    sample = frame.loc["2020-01-01":"2024-12-01"]
    # 成功提示使用的每个数都有对应验收条件，不在数据不完整时仍打印 PASS。
    if len(frame) != 72 or frame[["CPIAUCSL", "UNRATE"]].isna().any().any():
        raise RuntimeError("两份月度原始序列未满足各 72 个月且无缺失的基准。")
    if len(sample) != 60 or int(sample["inflation_yoy_pct"].notna().sum()) != 60:
        raise RuntimeError("2020–2024 年没有形成 60 个有效月度同比。")
    if int(frame.iloc[:12]["inflation_yoy_pct"].isna().sum()) != 12:
        raise RuntimeError("同比基期处理与本文约定不符。")
    frame.to_csv(OUT / "fred-monthly-calculations.csv", float_format="%.9f", na_rep="NA")
    selected = sample.loc[["2020-04-01", "2022-06-01", "2024-12-01"]]
    selected.to_csv(OUT / "fred-selected-rows.csv", float_format="%.6f")

    plt.rcParams.update({"font.size": 11, "axes.spines.top": False,
                         "axes.spines.right": False})
    fig, ax = plt.subplots(figsize=(7.5, 4.3), dpi=160)
    for country, label, color, marker, style in (
            ("CHN", "China", "#225C90", "o", "-"),
            ("IND", "India", "#B65523", "s", "--")):
        ax.plot(indexed.index, indexed[country], marker=marker, linestyle=style,
                lw=2.1, color=color, label=label)
        ax.annotate(f"{indexed.loc[2024, country]:.2f}", (2024, indexed.loc[2024, country]),
                    xytext=(8, 0), textcoords="offset points", color=color, va="center")
    ax.set(xlabel="Year", ylabel="Real GDP per capita (2020 = 100)",
           xlim=(2019.9, 2024.7), ylim=(97, 136), xticks=range(2020, 2025))
    ax.grid(axis="y", color="#d6dbe0", alpha=.75, lw=.7)
    ax.legend(frameon=False, loc="upper left")
    fig.text(.12, .025, "Source: World Bank Data360, NY.GDP.PCAP.KD. Retrieved 2026-12-12.",
             fontsize=9, color="#444444")
    fig.tight_layout(rect=(0, .045, 1, 1))
    fig.savefig(OUT / "econ-gdp-index-20261212.png", dpi=160)
    fig.savefig(OUT / "econ-gdp-index-20261212.svg")
    plt.close(fig)

    summary = {
        "status": "PASS", "python": platform.python_version(), "pandas": pd.__version__,
        "matplotlib": matplotlib.__version__, "inputs": sources,
        "gdp_rows": len(gdp), "gdp_cumulative_change_pct_2020_2024": growth.to_dict(),
        "fred_months": len(frame), "fred_analysis_months": len(sample),
        "raw_missing": frame[["CPIAUCSL", "UNRATE"]].isna().sum().to_dict(),
        "inflation_first_12_months_missing": int(frame.iloc[:12]["inflation_yoy_pct"].isna().sum()),
        "inflation_analysis_missing": int(sample["inflation_yoy_pct"].isna().sum()),
        "cpi_2021_06": float(frame.loc["2021-06-01", "CPIAUCSL"]),
        "cpi_2022_06": float(frame.loc["2022-06-01", "CPIAUCSL"]),
        "inflation_2022_06_pct": float(frame.loc["2022-06-01", "inflation_yoy_pct"]),
        "unrate_2020_03_pct": float(frame.loc["2020-03-01", "UNRATE"]),
        "unrate_2020_04_pct": float(frame.loc["2020-04-01", "UNRATE"]),
        "unrate_2020_04_mom_pp": float(frame.loc["2020-04-01", "unemployment_mom_pp"]),
    }
    (OUT / "econ-calculation-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8")
    print("PASS: 10 GDP observations; 72 monthly observations; 60 valid year-on-year changes.")
    print("2020–2024 GDP per capita cumulative change (%):", growth.round(6).to_dict())
    print(selected.round(3).to_string())
    print("Outputs:", OUT)


if __name__ == "__main__":
    main()
