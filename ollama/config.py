# Contents of /genai-poll-app/genai-poll-app/ollama/config.py

class OllamaConfig:
    def __init__(self):
        self.model_name = "ollama_model"  # Specify the model name
        self.api_key = "your_api_key"      # API key for accessing the Ollama service
        self.endpoint = "http://localhost:8000/ollama"  # Endpoint for the Ollama API
        self.timeout = 30                    # Timeout for API requests in seconds

    def get_model_name(self):
        return self.model_name

    def get_api_key(self):
        return self.api_key

    def get_endpoint(self):
        return self.endpoint

    def get_timeout(self):
        return self.timeout