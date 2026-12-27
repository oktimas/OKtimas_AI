class TheftGuard:
    def __init__(self):
        self.alarm_active = False

    def trigger_alarm(self):
        """الارم بجانے کا فنکشن"""
        self.alarm_active = True
        return "Alarm Triggered! Unauthorized access detected."

    def disable_alarm(self):
        """الارم بند کرنے کا فنکشن"""
        self.alarm_active = False
        return "Alarm deactivated."

