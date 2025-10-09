from langchain.chains import LLMChain
from langchain.prompts import PromptTemplate
from langchain_community.llms import Ollama
import ollama

class PollAnalysisChain:
    def __init__(self):
        self.client = ollama.Client(host='http://localhost:11434')
        self.llm = Ollama(model="llama3.2")
        self.prompt_template = PromptTemplate(
            input_variables=["poll_results"],
            template="Analyze the following poll results and provide insights: {poll_results}"
        )
        self.chain = LLMChain(llm=self.llm, prompt=self.prompt_template)

    def analyze_results(self, poll_results):
        try:
            return self.chain.run(poll_results)
        except Exception as e:
            return f"Error analyzing results: {str(e)}"