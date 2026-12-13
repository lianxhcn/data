# 配套材料：用 Evals 检验 Stata Agent Skill

对应推文：《AI 科研：如何检验你的 Agent Skills 是否真的有效？》（丁闪闪，连享会，2026）。

## 文件

- `lianxh-skill-evals-companion-20261213-v3.zip`：读者下载包，含任务契约、Skill v1、独立基准 do-file、评分器、19 次运行的字段级记录、汇总复算脚本、Token 勘误与五幅配图。包内 `README.md` 与 `SHA256SUMS.txt` 为入口。

## 用法

解压后在 `companion/` 目录运行 `python recompute_summary.py --check`，只用 Python 标准库，不需要 Stata 或 Codex。自行开展同类实验的步骤见包内 `companion/README.md` 的 B 节。

## 许可与边界

- 代码部分随本仓库采用 MIT 许可（见仓库根部 `LICENSE`）；推文正文与图表版权归连享会所有，转载或商用请先联系 `lianxhcn@163.com`。
- 本包是整理后的教学与数值核查材料，不含原始实验日志、真实工作区、评分答案数据、软件授权或账户配置，不保证完整原始实验可一键复现。
- 所有实验数据均为有限任务上的描述性记录，不构成对 Skill 效果的普遍结论。
