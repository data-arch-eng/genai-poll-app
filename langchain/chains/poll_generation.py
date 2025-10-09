from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_community.llms import Ollama
import ollama

class PollGenerator:
    def __init__(self):
        self.client = ollama.Client(host='http://localhost:11434')
        self.llm = Ollama(model="llama3.2")
        self.prompt_template = PromptTemplate(
            input_variables=["topic", "options"],
            template="Generate a poll with the topic: {topic} and options: {options}."
        )
        self.chain = LLMChain(llm=self.llm, prompt=self.prompt_template)

    def generate_poll(self, topic, options):
        try:
            response = self.chain.run(topic=topic, options=options)
            return response
        except Exception as e:
            return f"Error generating poll: {str(e)}"