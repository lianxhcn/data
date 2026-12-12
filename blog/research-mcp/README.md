# 科研 MCP 系列推文：复现材料

本目录存放连享会「科研 MCP：从工具连接到结果核验」系列推文的配套代码、数据、原始响应与运行结果。系列共 5 篇，从一个最小的均值工具讲起，延伸到 Stata、经济数据、文献核验和工具选择：

1. 《科研 MCP 01：使用 MCP 搭建第一个科研工具》
2. 《科研 MCP 02：借助 Stata MCP 让你的分析过程可复查》
3. 《科研 MCP 03：借助 MCP 获取经济数据》
4. 《科研 MCP 04：借助 MCP 连接和核验文献库》
5. 《科研 MCP 05：如何选择 MCP、CLI 与 Skill》

## 目录结构

```text
research-mcp/
  README.md
  checksums.sha256
  code/                    # 全部脚本与依赖清单
  data/                    # 教学构造数据
  evidence/                # 原始响应、回执与真实数据
  results/                 # 运行结果、数表与配图
```

各目录内容按主题分为四组。

**第 01、05 篇（基础工具与工具选择）**

- `code/research_core.py`：教学数据审计的计算核心，同时提供命令行入口。
- `code/research_server.py`：用 MCP Python SDK 暴露只读工具，不包含写入工具。
- `code/verify_research_demo.py`：真实启动 MCP 子进程，核对函数、命令行与 MCP 三条路径的结果是否一致。
- `code/requirements-root.txt`：固定本轮使用的 `mcp` 版本。
- `data/demo-sales.csv`：教学构造的商店月度数据，含一个缺失值。
- `evidence/root/`：Codex 帮助文本、版本信息与协议追踪。
- `results/root/`：协议检查报告与两列汇总结果。

**第 02 篇（Stata）**

- `code/stata-auto-demo.do`：在 Stata 内置 `auto.dta` 上运行 OLS，导出系数、拟合值与残差。
- `code/stata-00-setup.do`：静态依赖审查生成的 setup 脚本。
- `code/stata-numpy-reference.py`：用 NumPy 独立计算 OLS 参考值，不调用 Stata。
- `code/stata-requirements.txt`：固定 NumPy 与 pandas 版本。
- `evidence/stata/`：Stata Press 官方示例数据、依赖清单与核验记录。
- `results/stata/`：NumPy 参考系数与指标。

**第 03 篇（经济数据）**

- `code/econ-data360-demo.py`：调用世界银行 Data360 MCP 获取中国、印度实际人均 GDP。
- `code/econ-mcp-probe.py`：只读 MCP 探针，用系统 `curl` 完成请求并留证。
- `code/econ-reproduce.py`：离线复现数表与配图，不连接网络。
- `code/econ-requirements.txt`：固定 pandas 与 matplotlib 版本。
- `evidence/econ/`：Data360 与 FRED 的完整请求、原始响应、回执和校验值。
- `results/econ/`：GDP 数表、FRED 月度计算、配图 PNG/SVG 与计算摘要。

**第 04 篇（文献核验）**

- `code/literature-check.py`：用公开 Crossref 元数据缓存离线检查教学引用。
- `code/literature-canonical.json`：真实 Crossref 响应的选定字段缓存。
- `code/literature-fixtures.json`：含人为注入错误的教学引用输入。
- `evidence/literature/`：Crossref、OpenAlex 的响应与网络回执。
- `results/literature/`：引用检查结果 (JSON/CSV)。

## 运行方式

基础工具部分先创建虚拟环境并安装依赖，再运行核验脚本：

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r code/requirements-root.txt
python code/verify_research_demo.py
```

Stata 的 NumPy 参考值在安装依赖后运行，`auto.dta` 已随附在 `evidence/stata/`：

```powershell
python -m pip install -r code/stata-requirements.txt
python code/stata-numpy-reference.py --data evidence/stata/auto.dta
```

Stata 批处理脚本本身在 Stata 中运行，可把输出目录作为参数传入：

```stata
do code/stata-auto-demo.do stata-output
```

经济数据的离线复现使用随包保存的真实响应，不需要联网：

```powershell
python -m pip install -r code/econ-requirements.txt
python code/econ-reproduce.py
```

文献核验只依赖 Python 标准库，可直接运行：

```powershell
python code/literature-check.py
```

## 核验范围

本目录中的脚本在 Windows 11、Python 3.13 环境下整理。需要特别说明三点：

- Stata 批处理脚本只完成静态依赖审查，未在 Stata 引擎执行；`results/stata/` 中的数值是 NumPy 独立计算的参考值，不是 Stata 运行日志。
- 私人 Zotero 库以及授权后的 FRED、OpenAlex 连接不在本轮实测范围内，相关正文保留了范围说明，未把它们写成已实测。
- 经济数据配图与数表由 `econ-reproduce.py` 基于原始响应离线复现，图中数值未重新生成，统计口径与正文一致。

## 校验

`checksums.sha256` 记录本目录全部文件的 SHA-256 摘要。下载后可在 PowerShell 中运行以下命令核对完整性：

```powershell
Get-FileHash -Algorithm SHA256 (Get-ChildItem -Recurse -File)
```
