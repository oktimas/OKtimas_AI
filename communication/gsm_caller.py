from twilio.rest import Client
from config import Config

class GSMCaller:
    def __init__(self):
        if Config.TWILIO_SID and Config.TWILIO_TOKEN:
            self.client = Client(Config.TWILIO_SID, Config.TWILIO_TOKEN)
        else:
            self.client = None

    def make_call(self, to_number, message_text):
        """موبائل سم پر GSM کال کرنے کا فنکشن"""
        if not self.client:
            return "Twilio Credentials Missing"
        
        try:
            call = self.client.calls.create(
                twiml=f'<Response><Say>{message_text}</Say></Response>',
                to=to_number,
                from_=Config.TWILIO_PHONE
            )
            return f"Call initiated: {call.sid}"
        except Exception as e:
            return f"Call failed: {str(e)}"
