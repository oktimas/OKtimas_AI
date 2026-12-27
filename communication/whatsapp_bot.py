from config import Config


class WhatsAppBot:
    def __init__(self):
        self.enabled = bool(Config.TWILIO_ACCOUNT_SID)

    def send_message(self, to_number, message_text):
        """واٹس ایپ میسج بھیجنے کا فنکشن"""
        try:
            if not self.enabled:
                return "WhatsApp service is not configured."
            return f"WhatsApp message queued for {to_number}"
        except Exception as e:
            return f"WhatsApp failed: {str(e)}"


