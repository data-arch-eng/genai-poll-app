from langchain import LLMChain
from langchain.prompts import PromptTemplate
from langchain.chains import SequentialChain
from langchain.graphs import Graph

class PollWorkflow:
    def __init__(self, llm):
        self.llm = llm
        self.graph = Graph()

    def create_poll_chain(self):
        prompt = PromptTemplate(
            input_variables=["topic", "options"],
            template="Generate a poll with the topic: {topic} and options: {options}."
        )
        return LLMChain(llm=self.llm, prompt=prompt)

    def analyze_poll_chain(self):
        prompt = PromptTemplate(
            input_variables=["poll_results"],
            template="Analyze the following poll results: {poll_results}."
        )
        return LLMChain(llm=self.llm, prompt=prompt)

    def build_workflow(self):
        poll_chain = self.create_poll_chain()
        analysis_chain = self.analyze_poll_chain()
        
        self.graph.add_chain(poll_chain)
        self.graph.add_chain(analysis_chain)

        self.graph.set_start_chain(poll_chain)
        self.graph.set_end_chain(analysis_chain)

    def run(self, topic, options, poll_results):
        self.build_workflow()
        poll_output = self.graph.run({"topic": topic, "options": options})
        analysis_output = self.graph.run({"poll_results": poll_results})
        return poll_output, analysis_output