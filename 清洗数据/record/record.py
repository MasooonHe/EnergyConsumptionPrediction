from datetime import datetime


class Record:
    def __init__(self, ip, time):
        self.ip = ip
        self.time = datetime.fromtimestamp(float(time) / 1000) if time else None

    def tolist(self):
        return [self.ip, self.time]

    def set_value(self, value):
        return

    def get_value(self):
        return 0
