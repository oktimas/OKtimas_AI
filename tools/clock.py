
import datetime


class ClockTool:
    def __init__(self):
        pass

    def get_time(self):
        """وقت اور تاریخ بتانے کا فنکشن"""
        now = datetime.datetime.now()
        return now.strftime("%Y-%m-%d %H:%M:%S")
