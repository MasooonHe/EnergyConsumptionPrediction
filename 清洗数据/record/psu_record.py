from record.record import Record
from datetime import datetime


class PsuRecord(Record):
    def __init__(self, line):
        super().__init__(line[5][11:-1], line[0])
        self.psu_power = float(line[2]) if line[2] else -1

    def tolist(self):
        return super().tolist().append(self.psu_power)

    def set_value(self, value):
        self.psu_power = value

    def get_value(self):
        return self.psu_power