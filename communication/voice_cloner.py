import pyttsx3

class VoiceCloner:
    def __init__(self):
        self.engine = pyttsx3.init()
        # وائس سپیڈ اور والیوم کی سیٹنگ
        self.engine.setProperty('rate', 160)
        self.engine.setProperty('volume', 1.0)

    def speak(self, text):
        """آواز میں بات کرنے کا فنکشن"""
        try:
            self.engine.say(text)
            self.engine.runAndWait()
        except Exception as e:
            print(f"Error in speaking: {e}")

