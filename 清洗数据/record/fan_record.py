from record.record import Record
from datetime import datetime


class FanRecord(Record):
    def __init__(self, line):
        super().__init__(line[5][11:-1], line[0])
        self.fan_speed = float(line[2]) if line[2] else -1

    def tolist(self):
        return super().tolist().append(self.fan_speed)

    def set_value(self, value):
        self.fan_speed = value

    def get_value(self):
        return self.fan_speed
