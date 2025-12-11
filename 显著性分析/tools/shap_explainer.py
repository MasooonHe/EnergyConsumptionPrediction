import pandas as pd
import os
import numpy as np
import torch
import torch.nn as nn
from sklearn.preprocessing import MinMaxScaler
from sklearn.model_selection import train_test_split
import shap
import matplotlib.pyplot as plt


time = 1
# -------------------- 1. 读取数据 --------------------
os.environ["CUDA_VISIBLE_DEVICES"] = "1"
csv_path = '../data/172.12.63.118.csv'
df = pd.read_csv(csv_path)

input_features = ['cpu_usage', 'fan_speed', 'mem_usage', 'sensor']
target_column = 'psu_power'

X = df[input_features].values
y = df[[target_column]].values

# -------------------- 2. 数据缩放 --------------------
scaler_X = MinMaxScaler()
scaler_y = MinMaxScaler()
X_scaled = scaler_X.fit_transform(X)
y_scaled = scaler_y.fit_transform(y)

# -------------------- 3. 构造时间序列 --------------------
def create_sequences(X, y, seq_len=10):
    Xs, ys = [], []
    for i in range(len(X) - seq_len):
        Xs.append(X[i:i+seq_len])
        ys.append(y[i+seq_len])
    return np.array(Xs), np.array(ys)

seq_len = 20
X_seq, y_seq = create_sequences(X_scaled, y_scaled, seq_len)

# -------------------- 4. 划分训练测试集 --------------------
X_train, X_test, y_train, y_test = train_test_split(
    X_seq, y_seq, test_size=0.2, random_state=42
)

# -------------------- 5. 转 Tensor 并移到 CUDA --------------------
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
print("Using device:", device)

X_train_tensor = torch.tensor(X_train, dtype=torch.float32).to(device)
y_train_tensor = torch.tensor(y_train, dtype=torch.float32).to(device)
X_test_tensor = torch.tensor(X_test, dtype=torch.float32).to(device)
y_test_tensor = torch.tensor(y_test, dtype=torch.float32).to(device)

# -------------------- 6. LSTM 模型定义 --------------------
class LSTMModel(nn.Module):
    def __init__(self, input_size, hidden_size=64):
        super().__init__()
        self.lstm = nn.LSTM(input_size=input_size, hidden_size=hidden_size, batch_first=True)
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        _, (hn, _) = self.lstm(x)
        return self.fc(hn[-1])

model = LSTMModel(input_size=len(input_features)).to(device)

# -------------------- 7. 模型训练 --------------------
criterion = nn.MSELoss()
optimizer = torch.optim.Adam(model.parameters(), lr=0.005)

epochs = 3000
for epoch in range(epochs):
    model.train()
    output = model(X_train_tensor)
    loss = criterion(output, y_train_tensor)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
    print(f"Epoch {epoch+1}/{epochs}, Loss: {loss.item():.6f}")

# -------------------- 8. SHAP分析（KernelExplainer） --------------------
model_cpu = model.to("cpu").eval()

def predict_fn(x_numpy):
    x_tensor = torch.tensor(x_numpy, dtype=torch.float32)
    x_tensor = x_tensor.view(-1, seq_len, len(input_features))
    with torch.no_grad():
        return model_cpu(x_tensor).numpy()

# 取一小部分训练数据作为 background
X_train_np = X_train[:100].reshape(100, -1)
X_test_np = X_test[:1].reshape(1, -1)

explainer = shap.KernelExplainer(predict_fn, X_train_np)
shap_values = explainer.shap_values(X_test_np, nsamples=100)

# -------------------- 9. 处理 SHAP 输出 --------------------
# 兼容 shap_values 为 [array] 的情况
if isinstance(shap_values, list):
    shap_values = shap_values[0]

# 确保是 numpy array
shap_values = np.array(shap_values)

# 特征名列表
feature_names = [f"{f}_t{t}" for t in range(seq_len) for f in input_features]


shap_matrix = shap_values.reshape(seq_len, len(input_features))
feature_agg = np.abs(shap_matrix).sum(axis=0)


plt.figure(figsize=(10, 6))

# 按重要性从高到低排序
sorted_indices = np.argsort(feature_agg)[::-1]
sorted_features = [input_features[i] for i in sorted_indices]
sorted_values = feature_agg[sorted_indices]

print(sorted_values)

# 创建水平条形图
bars = plt.barh(range(len(sorted_features)), sorted_values, color='#E91E63', alpha=0.8)

# 在每个条形图右侧添加数值标注
for i, (bar, value) in enumerate(zip(bars, sorted_values)):
    plt.text(bar.get_width() + 0.05, bar.get_y() + bar.get_height()/2,
             f'+{value:.2f}', va='center', ha='left', fontsize=10, color='#E91E63')

# 设置y轴标签
plt.yticks(range(len(sorted_features)), sorted_features)

# 设置标题和标签
plt.xlabel('mean(|SHAP value|)', fontsize=12)
plt.title('SHAP Feature Importance', fontsize=14, fontweight='bold')

# 设置x轴范围，让数值标注有足够空间
plt.xlim(0, max(sorted_values) * 1.3)

# 添加网格线
plt.grid(True, axis='x', linestyle='--', alpha=0.3)

# 调整布局
plt.tight_layout()

# 反转y轴，使最重要的特征在顶部
plt.gca().invert_yaxis()
plt.savefig(f'../result/shap_explainer_none_scalered_{time}.png')
plt.show()

# -------------------- 11. 可视化前15重要特征（保持原有功能） --------------------
# shap_abs = np.abs(shap_values).mean(axis=0)
# sorted_indices = np.argsort(shap_abs)[::-1]
# top_k = 15
# top_indices = sorted_indices[:top_k]
#
# x_labels = list(np.array(feature_names)[top_indices])
# y_values = shap_abs[top_indices]
#
# plt.figure(figsize=(10, 6))
# plt.bar(x_labels, y_values, color='teal')
# plt.title("Top 15 SHAP Feature Importances (Flattened LSTM Input)", fontsize=14)
# plt.xticks(rotation=45, ha='right')
# plt.tight_layout()
# plt.grid(True, linestyle='--', alpha=0.5)
#
# plt.show()
#
# # -------------------- 12. 原始聚合特征重要性图表 --------------------
# plt.figure(figsize=(8, 5))
# plt.bar(input_features, feature_agg, color='tomato')
# plt.title("SHAP Aggregated per Feature (Summed Over Time)", fontsize=14)
# plt.ylabel("Total SHAP Value")
# plt.grid(True, linestyle='--', alpha=0.5)
# plt.tight_layout()
# plt.show()