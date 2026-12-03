import numpy as np

# 1. 准备数据：每行对应一个数字
# 七列依次记录笔画 a, b, c, d, e, f, g
X = np.array([
    [1, 1, 1, 1, 1, 1, 0],  # 0
    [0, 1, 1, 0, 0, 0, 0],  # 1
    [1, 1, 0, 1, 1, 0, 1],  # 2
    [1, 1, 1, 1, 0, 0, 1],  # 3
    [0, 1, 1, 0, 0, 1, 1],  # 4
    [1, 0, 1, 1, 0, 1, 1],  # 5
    [1, 0, 1, 1, 1, 1, 1],  # 6
    [1, 1, 1, 0, 0, 0, 0],  # 7
    [1, 1, 1, 1, 1, 1, 1],  # 8
    [1, 1, 1, 1, 0, 1, 1]   # 9
])
y = np.arange(10)
Y = np.eye(10)  # 标签的独热编码
n = len(X)

# 2. 随机初始化权重，偏置设为 0
rng = np.random.default_rng(12345)
W1 = rng.normal(0, 0.5, size=(7, 6))
b1 = np.zeros(6)
W2 = rng.normal(0, 0.5, size=(6, 10))
b2 = np.zeros(10)
eta = 0.1       # 学习率
steps = 3000    # 参数更新次数

# 3. 开始训练
history = []
for step in range(steps + 1):
    # 3.1 前向传播：隐藏层，@ 表示矩阵乘法
    Z1 = X @ W1 + b1
    H = np.maximum(0, Z1)  # ReLU

    # 3.2 前向传播：输出层
    Z2 = H @ W2 + b2
    # 逐行做 Softmax；减去最大值保证数值稳定
    E = np.exp(Z2 - Z2.max(axis=1, keepdims=True))
    P = E / E.sum(axis=1, keepdims=True)

    # 3.3 计算平均交叉熵损失与训练准确率
    loss = -np.log(P[np.arange(n), y]).mean()
    acc = (P.argmax(axis=1) == y).mean()
    history.append((step, loss, acc, P[6, 6]))
    if step in [0, 50, 100, 200, 500, 1000, 2000, 3000]:
        print(f'{step:4d} | loss = {loss:.4f} | acc = {acc:.1%}')
    if step == steps:
        break

    # 3.4 反向传播：先计算各层激活前的梯度
    D2 = (P - Y) / n
    # 由输出层向隐藏层传递梯度
    # ReLU 在零点处采用导数 0
    D1 = (D2 @ W2.T) * (Z1 > 0)

    # 3.5 根据梯度下降公式更新两层参数
    W2 -= eta * (H.T @ D2)
    b2 -= eta * D2.sum(axis=0)
    W1 -= eta * (X.T @ D1)
    b1 -= eta * D1.sum(axis=0)
