from datetime import datetime


class CompleteRecord:
    def __init__(self, ip, time, cpu_usage, fan_speed, mem_usage, psu_power, sensor):
        self.ip = ip
        self.time = time
        self.cpu_usage = cpu_usage
        self.fan_speed = fan_speed
        self.mem_usage = mem_usage
        self.psu_power = psu_power
        self.sensor = sensor

    def tolist(self):
        return [self.ip, self.time.strftime("%Y-%m-%d %H:%M:%S"), self.cpu_usage, self.fan_speed, self.mem_usage, self.psu_power,
                self.sensor]
