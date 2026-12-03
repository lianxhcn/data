# 神经网络小白教程：配套资料

作者：连小白 (连享会)；邮箱：lianxhcn@163.com。

本目录服务于连享会六篇系列推文。[系列检索入口](https://www.lianxh.cn/search.html?s=%E7%A5%9E%E7%BB%8F%E7%BD%91%E7%BB%9C%E5%B0%8F%E7%99%BD%E6%95%99%E7%A8%8B) (需待站点发布及索引后核验)。两份 Notebook 使用构造或模拟数据，均保留 v3 已运行输出；不包含真实企业财务数据。完整 PDF 为 2026-12-03 的 v3 (39 页)，保持原版式。推文采用篇内编号，PDF 采用全篇连续编号，两者编号可能不同。

## 文件与使用方法

- `seven-segment-neural-network-20261203-v3.pdf`：完整讲义。
- `notebooks/01-seven-segment.ipynb`：七段数码管、人工权重、偏置、前向传播、梯度下降、Softmax 和 NumPy 训练，适合第 1–5 篇。
- `notebooks/02-firm-loss-simulation.ipynb`：模拟企业亏损、时间划分、Logit 与 MLP 比较，适合第 6 篇。
- `code/train_digits.py`：完整 NumPy 训练脚本，适合第 5 篇。
- `data/seven-segment.csv`：十条标准数字记录；`data/training.csv`：3001 行训练轨迹 (含初始化记录)。两份为教学数据。

安装依赖：`python -m pip install -r requirements.txt`。在此目录启动 JupyterLab (`jupyter lab`)，按 Notebook 顺序运行。也可执行 `python code/train_digits.py`。两份 Notebook 均内嵌数据构造逻辑，无需额外下载真实数据。`requirements.txt` 列出所需包，非精确环境锁文件；两份已运行的 Notebook 元数据均记录 Python 3.13.5。冻结材料未记录完整的包版本。

数字网络训练准确率 100% 仅对应十条训练观察值；企业练习使用模拟数据，不是现实预测证据。所有教学实验采用源稿已有设定，不额外改写模型结果。

完整 ZIP 下载包不包含本地发布任务、过程记录或图床凭据。文件校验信息见 `SHA256SUMS.txt`。
