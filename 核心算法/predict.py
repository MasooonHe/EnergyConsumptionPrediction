import os
import random

import pandas as pd
import matplotlib.pyplot as plt
import numpy as np
import torch
from sklearn.preprocessing import StandardScaler
from chronos import BaseChronosPipeline
import metrics

# 确保Chronos在推理时可重复/固定输出
# 固定种子
torch.manual_seed(42)
np.random.seed(42)
random.seed(42)
# 强制模型走确定路径
torch.backends.cudnn.deterministic = True
torch.backends.cudnn.benchmark = False


model = "Chronos"
# 加载Chronos-T5模型（或Chronos-Bolt模型）
pipeline = BaseChronosPipeline.from_pretrained(
    "../chronos-t5-base",  # 可替换为 "amazon/chronos-bolt-small"
    device_map="cpu",         # 自动选择设备（如无GPU，默认为CPU）
    torch_dtype=torch.float32,  # 如果在CPU上建议使用 float32
)

# 读取数据
file_path = "172.12.63.122.csv"
df = pd.read_csv(file_path)

# 重命名列，符合Chronos要求
df.rename(columns={"time": "ds", "psu_power": "y"}, inplace=True)
df['ds'] = pd.to_datetime(df['ds'])
df["unique_id"] = "1"  # 只处理单个时间序列时需要唯一标识

# 设置预测步长
horizon_len = 30
# 上下文长度
context_len = 200


# 划分训练/测试集
train_size = len(df) - horizon_len
train_df = df.iloc[:train_size].copy()
context_df = train_df.tail(context_len)
test_df = df.iloc[train_size:].copy()

# （可选）归一化：Chronos不强制需要，但对某些序列可能有帮助
# scaler = StandardScaler()
# train_df["y"] = scaler.fit_transform(train_df[["y"]]).flatten()

# 预测：注意 context 要传入 torch.Tensor，shape 为 [seq_len]
quantiles, mean = pipeline.predict_quantiles(
    context=torch.tensor(context_df["y"].values, dtype=torch.float32),
    prediction_length=horizon_len,
    quantile_levels=[0.1, 0.6, 0.9],
)

# 提取预测结果
low, median, high = quantiles[0, :, 0], quantiles[0, :, 1], quantiles[0, :, 2]

print("-------------------------")
print(median)
print("-------------------------")
print(test_df['y'].values)

mae, mse, rmse, mape, mspe = metrics.metric(median.numpy(), test_df['y'].values)
print(f"MAE: {mae}, MSE: {mse}, RMSE: {rmse}, MAPE: {mape}, MSPE: {mspe}")

print(len(median), len(test_df['y']))

os.makedirs("results", exist_ok=True)
os.makedirs(f"results/{model}", exist_ok=True)
os.makedirs(f"pic/{model}", exist_ok=True)
# 保存到txt文件
with open(f"results/{model}/power_{horizon_len}days_metrics_contexlen{context_len}.txt", "w") as f:
    f.write(f"Power Prediction Metrics (Chronos_{horizon_len}days)\n")
    f.write(f"MAE: {mae}\n")
    f.write(f"MSE: {mse}\n")
    f.write(f"RMSE: {rmse}\n")
    f.write(f"MAPE: {mape}\n")
    f.write(f"MSPE: {mspe}\n")

# 可视化
plt.figure(figsize=(12, 6))
plot_df = pd.concat([train_df.tail(context_len), test_df])
plt.plot(plot_df["ds"], plot_df["y"], color="royalblue", label="Ground Truth")
plt.plot(test_df["ds"], median, color="tomato", label="Forecast")
# plt.fill_between(forecast_dates, low, high, color="tomato", alpha=0.3, label="80% Prediction Interval")
# plt.xticks(rotation=45)
plt.xlabel("Date")
plt.ylabel("Power Consumption")
plt.title("Forecast")
plt.legend()
plt.grid(True)
plt.tight_layout()
plt.savefig(f"pic/{model}/forecast_{horizon_len}days_result.png")
# plt.show()
