import copy
import os

from record.cpu_record import CpuRecord
from record.psu_record import PsuRecord
from record.fan_record import FanRecord
from record.seneor_record import SensorRecord
from record.mem_record import MemRecord
from record.complete_record import CompleteRecord
import csv
from datetime import datetime, timedelta

header = ["ip", "time", "cpu_usage", "fan_speed", "mem_usage", "psu_power", "sensor"]
split_point = []
file_cpu = ["./PERF/phost.cpu.usage1.csv", "./PERF/phost.cpu.usage2.csv"]
file_fan = ["./PERF/phost.fan.speed1.csv", "./PERF/phost.fan.speed2.csv"]
file_memory = ["./PERF/phost.memory.usage1.csv", "./PERF/phost.memory.usage2.csv"]
file_psu = ["./PERF/phost.psu.power.output1.csv", "./PERF/phost.psu.power.output2.csv"]
file_sensor = ["./PERF/phost.sensor.reading1.csv", "./PERF/phost.sensor.reading2.csv"]
output_folder = "perf_clear"
file_num = 2


def read_dataset(file_num: int, cpu_record: list, fan_record: list, mem_record: list, psu_record: list,
                 sensor_record: list):
    for i in range(file_num):
        with open(file_cpu[i], 'r') as raw_file:
            data_rows = csv.reader(raw_file)
            next(data_rows)
            for row in data_rows:
                cpu_record.append(CpuRecord(row))

        with open(file_fan[i], 'r') as raw_file:
            data_rows = csv.reader(raw_file)
            next(data_rows)
            for row in data_rows:
                fan_record.append(FanRecord(row))
        with open(file_psu[i], 'r') as raw_file:
            data_rows = csv.reader(raw_file)
            next(data_rows)
            for row in data_rows:
                psu_record.append(PsuRecord(row))

        with open(file_memory[i], 'r') as raw_file:
            data_rows = csv.reader(raw_file)
            next(data_rows)
            for row in data_rows:
                mem_record.append(MemRecord(row))

        with open(file_sensor[i], 'r') as raw_file:
            data_rows = csv.reader(raw_file)
            next(data_rows)
            for row in data_rows:
                sensor_record.append(SensorRecord(row))


def check_time_sample(records: list):
    rec_len = len(records) - 1
    i = -1
    while i < rec_len:
        i = i + 1
        if i > 0 and records[i].ip != records[i - 1].ip:
            continue
        interval = (records[i].time - records[i - 1].time).seconds / 60
        # 删除重复的采样点
        if interval == 0:
            del records[i]
            rec_len -= 1
            i -= 1
            continue
        # 如果缺失某个采样点，则通过线性插值来填充
        if interval != 5:
            # print(f"find lack record: time interval = {(records[i].time - records[i - 1].time).seconds / 60} min")
            # print(
            #     f"last ip is {records[i - 1].ip}, time is {records[i - 1].time.strftime('%Y-%m-%d %H:%M:%S')}\nbut cur ip is {records[i].ip}, time is {records[i].time.strftime('%Y-%m-%d %H:%M:%S')}")
            # print(f"last rec_value is {records[i - 1].get_value()}, cur rec_value is {records[i].get_value()}")
            diff = round(interval / 5) - 1
            for j in range(diff):
                diff_val = (records[i + j].get_value() - records[i - 1].get_value()) / (diff + 1) * (j + 1)
                # print(f"{records[i + j].get_value()},{records[i - 1].get_value()},diff_val is {diff_val}")
                records.insert(i + j, copy.deepcopy(records[i - 1]))
                records[i + j].time += timedelta(minutes=5 * (j + 1))
                records[i + j].set_value(records[i - 1].get_value() + diff_val)
                # print(f"insert rec_value is {records[i + j].get_value()}, i = {i}, j = {j}, diff = {diff}")
            rec_len += diff
            i += diff


def integrate_records(cpu_record: list, fan_record: list, mem_record: list, psu_record: list,
                      sensor_record: list, complete_record: list):
    len_cpu = len(cpu_record)
    len_fan = len(fan_record)
    len_mem = len(mem_record)
    len_psu = len(psu_record)
    len_sensor = len(sensor_record)
    i_cpu = 0
    i_fan = 0
    i_mem = 0
    i_psu = 0
    i_sensor = 0
    while i_cpu < len_cpu and i_fan < len_fan and i_mem < len_mem and i_psu < len_psu and i_sensor < len_sensor:
        # 对齐ip和时间戳
        print(
            f"Align IP and timestamps: i_cpu = {i_cpu}, i_fan = {i_fan}, i_mem = {i_mem}, i_psu = {i_psu}, i_sensor = {i_sensor}")
        print(f"cpu_ip = {cpu_record[i_cpu].ip}, fan_ip = {fan_record[i_fan].ip}, mem_ip = {mem_record[i_mem].ip}, "
              f"psu_ip = {psu_record[i_psu].ip}, sensor_ip = {sensor_record[i_sensor].ip}")
        max_ip = max(cpu_record[i_cpu].ip, fan_record[i_fan].ip, mem_record[i_mem].ip, psu_record[i_psu].ip,
                     sensor_record[i_sensor].ip)
        max_ip_hold = max_ip
        while i_cpu < len_cpu and i_fan < len_fan and i_mem < len_mem and i_psu < len_psu and i_sensor < len_sensor \
                and (cpu_record[i_cpu].ip < max_ip or fan_record[i_fan].ip < max_ip or mem_record[i_mem].ip < max_ip
                     or psu_record[i_psu].ip < max_ip or sensor_record[i_sensor].ip < max_ip):
            while i_cpu < len_cpu and cpu_record[i_cpu].ip < max_ip:
                i_cpu += 1
                # if i_cpu < len_cpu and cpu_record[i_cpu].ip != cpu_record[i_cpu - 1].ip:
                #     print(f"cpu ip is {cpu_record[i_cpu].ip}")
            while i_fan < len_fan and fan_record[i_fan].ip < max_ip:
                i_fan += 1
                # if i_fan < len_fan and fan_record[i_fan].ip != fan_record[i_fan - 1].ip:
                #     print(f"fan ip is {fan_record[i_fan].ip}")
            while i_mem < len_mem and mem_record[i_mem].ip < max_ip:
                i_mem += 1
                # if i_mem < len_mem and mem_record[i_mem].ip != mem_record[i_mem - 1].ip:
                #     print(f"mem ip is {mem_record[i_mem].ip}")
            while i_psu < len_psu and psu_record[i_psu].ip < max_ip:
                i_psu += 1
                # if i_psu < len_psu and psu_record[i_psu].ip != psu_record[i_psu - 1].ip:
                #     print(f"psu ip is {psu_record[i_psu].ip}")
            while i_sensor < len_sensor and sensor_record[i_sensor].ip < max_ip:
                i_sensor += 1
                # if i_sensor < len_sensor and sensor_record[i_sensor].ip != sensor_record[i_sensor - 1].ip:
                #     print(f"sensor ip is {sensor_record[i_sensor].ip}")
        if i_cpu >= len_cpu or i_fan >= len_fan or i_mem >= len_mem or i_psu >= len_psu or i_sensor >= len_sensor:
            break

        print(
            f"cpu_time = {cpu_record[i_cpu].time}, fan_time = {fan_record[i_fan].time}, mem_time = {mem_record[i_mem].time}, "
            f"psu_time = {psu_record[i_psu].time}, sensor_time = {sensor_record[i_sensor].time}")
        max_time = max(cpu_record[i_cpu].time, fan_record[i_fan].time, mem_record[i_mem].time, psu_record[i_psu].time,
                       sensor_record[i_sensor].time)
        while i_cpu < len_cpu and i_fan < len_fan and i_mem < len_mem and i_psu < len_psu and i_sensor < len_sensor \
                and (cpu_record[i_cpu].time < max_time or fan_record[i_fan].time < max_time
                     or mem_record[i_mem].time < max_time or psu_record[i_psu].time < max_time
                     or sensor_record[i_sensor].time < max_time):
            while i_cpu < len_cpu and cpu_record[i_cpu].time < max_time:
                i_cpu += 1
            while i_fan < len_fan and fan_record[i_fan].time < max_time:
                i_fan += 1
            while i_mem < len_mem and mem_record[i_mem].time < max_time:
                i_mem += 1
            while i_psu < len_psu and psu_record[i_psu].time < max_time:
                i_psu += 1
            while i_sensor < len_sensor and sensor_record[i_sensor].time < max_time:
                i_sensor += 1
            if i_cpu >= len_cpu or i_fan >= len_fan or i_mem >= len_mem or i_psu >= len_psu \
                    or i_sensor >= len_sensor:
                break
        if i_cpu >= len_cpu or i_fan >= len_fan or i_mem >= len_mem or i_psu >= len_psu or i_sensor >= len_sensor:
            break

        max_ip = max(cpu_record[i_cpu].ip, fan_record[i_fan].ip, mem_record[i_mem].ip, psu_record[i_psu].ip,
                     sensor_record[i_sensor].ip)
        if max_ip_hold != max_ip:
            continue
        # 将各项指标的记录合并为一条记录
        print(
            f"integrate_records: i_cpu = {i_cpu}, i_fan = {i_fan}, i_mem = {i_mem}, i_psu = {i_psu}, i_sensor = {i_sensor}")
        cur_ip = cpu_record[i_cpu].ip
        cur_time = cpu_record[i_cpu].time
        while cpu_record[i_cpu].ip == cur_ip and fan_record[i_fan].ip == cur_ip and mem_record[i_mem].ip == cur_ip \
                and psu_record[i_psu].ip == cur_ip and sensor_record[i_sensor].ip == cur_ip \
                and cpu_record[i_cpu].time == cur_time and fan_record[i_fan].time == cur_time \
                and mem_record[i_mem].time == cur_time and psu_record[i_psu].time == cur_time \
                and sensor_record[i_sensor].time == cur_time \
                and i_cpu < len_cpu and i_fan < len_fan and i_mem < len_mem and i_psu < len_psu \
                and i_sensor < len_sensor:
            complete_record.append(CompleteRecord(cur_ip, cur_time, cpu_record[i_cpu].cpu_usage,
                                                  fan_record[i_fan].fan_speed, mem_record[i_mem].mem_usage,
                                                  psu_record[i_psu].psu_power,
                                                  sensor_record[i_sensor].sensor))
            i_cpu += 1
            i_fan += 1
            i_mem += 1
            i_psu += 1
            i_sensor += 1
            cur_ip = cpu_record[i_cpu].ip
            cur_time = cpu_record[i_cpu].time

    # for i in range(rec_len):
    #     if cpu_record[i].time != fan_record[i].time or fan_record[i].time != mem_record[i].time \
    #             or mem_record[i].time != psu_record[i].time or psu_record[i].time != sensor_record[i].time:
    #         print(f"ip = {cpu_record[i].ip}, time = {cpu_record[i].time.strftime('%Y-%m-%d %H:%M:%S')},\n "
    #               f"ip = {fan_record[i].ip}, time = {fan_record[i].time.strftime('%Y-%m-%d %H:%M:%S')},\n "
    #               f"ip = {mem_record[i].ip}, time = {mem_record[i].time.strftime('%Y-%m-%d %H:%M:%S')},\n "
    #               f"ip = {psu_record[i].ip}, time = {psu_record[i].time.strftime('%Y-%m-%d %H:%M:%S')},\n "
    #               f"ip = {sensor_record[i].ip}, time = {sensor_record[i].time.strftime('%Y-%m-%d %H:%M:%S')}")
    #         raise Exception("misaligned time")
    #     if cpu_record[i].ip != fan_record[i].ip or fan_record[i].ip != mem_record[i].ip \
    #             or mem_record[i].ip != psu_record[i].ip or psu_record[i].ip != sensor_record[i].ip:
    #         raise Exception("misaligned ip")
    #     complete_record.append(CompleteRecord(cpu_record[i].ip, cpu_record[i].time, cpu_record[i].cpu_usage,
    #                                           fan_record[i].fan_speed, mem_record[i].mem_usage, psu_record[i].psu_power,
    #                                           sensor_record[i].sensor))
    #     if i > 0 and complete_record[i].ip != complete_record[i - 1].ip:
    #         split_point.append(i)


def check_records_0(records):
    return True  # 第一个采样点就用肉眼检查吧


def check_records(records):
    rec_len = len(records) - 1
    i = 0
    while i < rec_len:
        i = i + 1
        # 若cpu_usage属性缺失，则用上一个采样点的cpu_usage值来填充
        if records[i].cpu_usage < 0:
            records[i].cpu_usage = records[i - 1].cpu_usage
        # 若fan_speed属性缺失，则用上一个采样点的fan_speed值来填充
        if records[i].fan_speed < 0:
            records[i].fan_speed = records[i - 1].fan_speed
        # 若mem_usage属性缺失，则用上一个采样点的mem_usage值来填充
        if records[i].mem_usage < 0:
            records[i].mem_usage = records[i - 1].mem_usage
        # 若psu_power属性缺失，则用上一个采样点的psu_power值来填充
        if records[i].psu_power < 0:
            records[i].psu_power = records[i - 1].psu_power
        # 若sensor属性缺失，则用上一个采样点的sensor值来填充
        if records[i].sensor < 0:
            records[i].sensor = records[i - 1].sensor


def write_csv(records: list, output_path: str):
    sp_len = len(split_point)
    for i in range(sp_len - 1):
        print(f"write {records[split_point[i]].ip} to csv file")
        with open("./" + output_path + "/" + records[split_point[i]].ip + ".csv", 'a', encoding='utf-8',
                  newline='') as f:
            writer = csv.writer(f)
            writer.writerow(header)  # 写入表头
            for rec in records[split_point[i]:split_point[i + 1]]:  # 写入数据
                writer.writerow(rec.tolist())


if __name__ == '__main__':
    complete_records = []
    cpu_record = []
    fan_record = []
    mem_record = []
    psu_record = []
    sensor_record = []

    print("reading raw dataset")
    read_dataset(file_num, cpu_record, fan_record, mem_record, psu_record, sensor_record)

    print(f"sorting the records")
    cpu_record.sort(key=lambda x: (x.ip, x.time))
    fan_record.sort(key=lambda x: (x.ip, x.time))
    mem_record.sort(key=lambda x: (x.ip, x.time))
    psu_record.sort(key=lambda x: (x.ip, x.time))
    sensor_record.sort(key=lambda x: (x.ip, x.time))

    # 检查重复/缺失的采样点
    print("checking duplicate/lack data")
    print("check cpu record")
    check_time_sample(cpu_record)
    print("check fan record")
    check_time_sample(fan_record)
    print("check mem record")
    check_time_sample(mem_record)
    print("check psu record")
    check_time_sample(psu_record)
    print("check sensor record")
    check_time_sample(sensor_record)

    print(f"sorting the records")
    cpu_record.sort(key=lambda x: (x.ip, x.time))
    fan_record.sort(key=lambda x: (x.ip, x.time))
    mem_record.sort(key=lambda x: (x.ip, x.time))
    psu_record.sort(key=lambda x: (x.ip, x.time))
    sensor_record.sort(key=lambda x: (x.ip, x.time))

    # 将五类指标合并为一个记录
    integrate_records(cpu_record, fan_record, mem_record, psu_record,
                      sensor_record, complete_records)
    print(len(complete_records))

    # 检查每个采样点的各项指标是否存在数据缺失
    # 检查第一个采样点
    check_records_0(complete_records)
    # 检查其他采样点
    check_records(complete_records)

    # 根据ip找到合并后记录的分界点
    complete_len = len(complete_records)
    for i in range(complete_len):
        if i > 0 and complete_records[i].ip != complete_records[i - 1].ip:
            split_point.append(i)

    # 将清洗后的数据集划分为多个小数据集
    # 创建文件夹
    os.makedirs(output_folder, exist_ok=True)
    write_csv(complete_records, output_folder)
