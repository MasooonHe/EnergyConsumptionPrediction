from record.record import Record
from datetime import datetime


class MemRecord(Record):
    def __init__(self, line):
        super().__init__(line[5][11:-1], line[0])
        self.mem_usage = float(line[2]) if line[2] else -1

    def tolist(self):
        return super().tolist().append(self.mem_usage)

    def set_value(self, value):
        self.mem_usage = value

    def get_value(self):
        return self.mem_usage
