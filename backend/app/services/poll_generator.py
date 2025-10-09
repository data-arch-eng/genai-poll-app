import ollama
from langchain_community.llms import Ollama

class PollGenerator:
    def __init__(self):
        self.client = ollama.Client(host='http://localhost:11434')
        self.llm = Ollama(model="llama3.2")  # or your preferred model

    def generate_poll(self, topic, options):
        prompt = f"Create a poll about {topic} with the following options: {', '.join(options)}."
        try:
            response = self.client.generate(model="llama3.2", prompt=prompt)
            return response['response']
        except Exception as e:
            return f"Error generating poll: {str(e)}"

    def validate_poll(self, poll_data):
        if not poll_data.get('topic') or not poll_data.get('options'):
            raise ValueError("Poll must have a topic and options.")
        if len(poll_data['options']) < 2:
            raise ValueError("Poll must have at least two options.")
        return True

    def create_poll(self, topic, options):
        self.validate_poll({'topic': topic, 'options': options})
        return self.generate_poll(topic, options)