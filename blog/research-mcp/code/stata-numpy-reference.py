"""用 NumPy 独立计算 auto.dta 的 OLS 参考值；不调用也不模拟 Stata。

用法：python code/stata-numpy-reference.py --data evidence/stata/auto.dta
依赖：numpy、pandas。数据下载自 Stata Press 官方示例数据页。
"""

import argparse
import hashlib
import json
import platform
from pathlib import Path

import numpy as np
import pandas as pd


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, required=True)
    parser.add_argument("--output", type=Path, default=Path("results/stata"))
    args = parser.parse_args()
    raw = args.data.read_bytes()
    frame = pd.read_stata(args.data, convert_categoricals=False)
    cols = ["price", "mpg", "weight"]
    complete = frame[cols].notna().all(axis=1)
    data = frame.loc[complete, cols].astype(float)
    y = data["price"].to_numpy()
    x = np.column_stack([data["mpg"], data["weight"], np.ones(len(data))])
    n, k = x.shape
    if n <= k or np.linalg.matrix_rank(x) != k:
        raise ValueError("样本量不足，或解释变量矩阵不满列秩。")

    # lstsq 用稳定的线性代数算法求解 OLS，不直接计算正规方程的系数。
    beta = np.linalg.lstsq(x, y, rcond=None)[0]
    fitted = x @ beta
    residual = y - fitted
    # 标准误采用同方差 OLS，与 regress 的默认 vce(ols) 对齐。
    sigma2 = residual @ residual / (n - k)
    cov = sigma2 * np.linalg.inv(x.T @ x)
    se = np.sqrt(np.diag(cov))
    r2 = 1 - residual @ residual / ((y - y.mean()) @ (y - y.mean()))

    # 通过残差化的简单回归独立复核 weight 系数，帮助发现列顺序错误。
    z = np.column_stack([data["mpg"], np.ones(n)])
    w = data["weight"].to_numpy()
    residual_w = w - z @ np.linalg.lstsq(z, w, rcond=None)[0]
    residual_y = y - z @ np.linalg.lstsq(z, y, rcond=None)[0]
    beta_weight_fwl = residual_w @ residual_y / (residual_w @ residual_w)
    if not np.isclose(beta[1], beta_weight_fwl, rtol=1e-10, atol=1e-10):
        raise AssertionError("OLS 与残差化计算的 weight 系数不一致。")

    args.output.mkdir(parents=True, exist_ok=True)
    coefficient_frame = pd.DataFrame({
        "term": ["mpg", "weight", "_cons"], "b": beta, "se_ols": se
    })
    coefficient_frame.to_csv(args.output / "numpy-coefficients.csv", index=False)
    pd.DataFrame({"metric": ["N", "df_r", "r2"], "value": [n, n-k, r2]}).to_csv(
        args.output / "numpy-metrics.csv", index=False
    )
    result = {
        "verification_scope": "NumPy OLS only; no Stata runtime executed",
        "source_url": "https://www.stata-press.com/data/r19/auto.dta",
        "data_sha256": hashlib.sha256(raw).hexdigest(),
        "input_rows": len(frame), "estimation_rows": n,
        "missing_excluded": int((~complete).sum()), "df_r": n-k,
        "model": "price = b_mpg*mpg + b_weight*weight + intercept + error",
        "b": dict(zip(["mpg", "weight", "_cons"], beta)),
        "se_ols": dict(zip(["mpg", "weight", "_cons"], se)),
        "r2": float(r2), "fwl_weight": float(beta_weight_fwl),
        "python": platform.python_version(), "numpy": np.__version__,
        "pandas": pd.__version__,
    }
    (args.output / "numpy-reference.json").write_text(
        json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    print(coefficient_frame.to_string(index=False))
    print(f"N={n}; df_r={n-k}; R2={r2:.10f}")
    print("边界：以上为 NumPy 实际计算结果，不是 Stata 或 Stata MCP 运行日志。")


if __name__ == "__main__":
    main()
