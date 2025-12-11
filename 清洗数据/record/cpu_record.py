from record.record import Record
from datetime import datetime


class CpuRecord(Record):
    def __init__(self, line):
        super().__init__(line[5][11:-1], line[0])
        self.cpu_usage = float(line[2]) if line[2] else -1

    def tolist(self):
        return super().tolist().append(self.cpu_usage)

    def set_value(self, value):
        self.cpu_usage = value

    def get_value(self):
        return self.cpu_usage
