from record.record import Record
from datetime import datetime


class SensorRecord(Record):
    def __init__(self, line):
        super().__init__(line[5][11:-1], line[0])
        self.sensor = float(line[2]) if line[2] else -1

    def tolist(self):
        return super().tolist().append(self.sensor)

    def set_value(self, value):
        self.sensor = value

    def get_value(self):
        return self.sensor


# if __name__ == '__main__':
#     t1 = datetime.fromtimestamp(1)
#     t2 = datetime.fromtimestamp(2)
#     t3 = datetime.fromtimestamp(3)
#     l = [t2, t1, t3]
#     l.sort()
#     print(l)