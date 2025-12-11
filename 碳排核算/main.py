import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
from datetime import datetime, timedelta


from pylab import mpl
# 设置显示中文字体
mpl.rcParams["font.sans-serif"] = ["SimHei"]

# 设置路径
data_dir = "./perf_clear"
output_dir = "./energy_plots"
os.makedirs(output_dir, exist_ok=True)

# 获取所有Excel文件
excel_files = [f for f in os.listdir(data_dir) if f.endswith('.csv')]

for file in excel_files:
    try:
        # 读取数据
        df = pd.read_csv(os.path.join(data_dir, file))

        # 假设列名
        time_col = 'time'
        power_col = 'psu_power'
        ip_col = 'ip'

        # 转换为时间对象
        times = pd.to_datetime(df[time_col])[:288*10]
        power = df[power_col].values[:288*10]

        # ip
        ip = df[ip_col].values[0]

        # 计算时间间隔（分钟）
        delta_min = 5
        delta_h = delta_min / 60  # 转换为小时

        # 计算能耗
        energy_segments = []
        for i in range(len(power) - 1):
            segment_energy = (power[i] + power[i + 1]) * delta_h / 2
            energy_segments.append(segment_energy)

        cumulative_energy = np.cumsum([0] + energy_segments)

        # 创建文件名基础
        base_name = ip

        # 1. 导出柱状图
        plt.figure(figsize=(12, 6))
        plt.bar(times[:-1], energy_segments, width=delta_min / 1440,
                align='edge', color='skyblue', edgecolor='none')
        plt.title(f'{base_name} - 时间段能耗', fontsize=14)
        plt.ylabel('能耗 (kWh)', fontsize=12)
        plt.grid(axis='y', linestyle='--', alpha=0.7)
        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
        plt.gca().xaxis.set_major_locator(mdates.HourLocator(interval=24))
        plt.gcf().autofmt_xdate()
        plt.savefig(os.path.join(output_dir, f'{base_name}_bar.png'),
                    dpi=300, bbox_inches='tight')
        plt.close()

        # 2. 导出折线图
        plt.figure(figsize=(12, 6))
        plt.plot(times, cumulative_energy, 'o-', color='darkorange',
                 linewidth=2, markersize=4)
        plt.title(f'{base_name} - 累计能耗', fontsize=14)
        plt.ylabel('累计能耗 (kWh)', fontsize=12)
        plt.xlabel('时间', fontsize=12)
        plt.grid(linestyle='--', alpha=0.7)
        plt.gca().xaxis.set_major_formatter(mdates.DateFormatter('%H:%M'))
        plt.gca().xaxis.set_major_locator(mdates.HourLocator(interval=24))
        plt.gcf().autofmt_xdate()
        plt.savefig(os.path.join(output_dir, f'{base_name}_line.png'),
                    dpi=300, bbox_inches='tight')
        plt.close()

        print(f"已处理: {file}")

    except Exception as e:
        print(f"处理 {file} 时出错: {str(e)}")

