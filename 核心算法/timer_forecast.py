import torch
import pandas as pd
import matplotlib.pyplot as plt
from transformers import AutoModelForCausalLM

model = AutoModelForCausalLM.from_pretrained('timer',trust_remote_code=True)
df = pd.read_csv('dataset1_daily/dataset1_daily_total_power.csv')

pred_length = 30
look_back_length = len(df)-pred_length
seqs = torch.tensor(df["Power"][:look_back_length]).unsqueeze(0).float()


out_put = model.generate(seqs,max_new_tokens=pred_length)
print(out_put.shape)


# 取真实值和预测值
true_vals = torch.tensor(df["Power"][look_back_length:look_back_length + pred_length].values).float()
pred_vals = out_put.squeeze()  # 从 [1, 30] 变成 [30]

# 避免除以0的小技巧：加个小epsilon
epsilon = 1e-8
mape = torch.mean(torch.abs((true_vals - pred_vals) / true_vals)) * 100

plt.figure(figsize=(12, 4))
plt.plot(df["Power"][:look_back_length + pred_length], color="limegreen", label="Groundtruth")
plt.plot(range(look_back_length, look_back_length + pred_length), out_put[0], color="tomato", label="Prediction")
plt.plot(df["Power"][:look_back_length], color="royalblue", label="Lookback")
plt.title(f"Timer MAPE {mape.item():.3f}%")
plt.legend()
plt.grid()
plt.savefig("timer.png")
plt.show()



print(f"MAPE: {mape.item():.2f}%")