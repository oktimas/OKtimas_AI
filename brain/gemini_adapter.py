class GeminiModelAdapter:
    def __init__(self, client, model_name):
        self.client = client
        self.model_name = model_name

    def generate_content(self, prompt):
        return self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
        )
