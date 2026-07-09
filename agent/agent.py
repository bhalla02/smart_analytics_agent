import os

from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate

from agent.prompt import SYSTEM_PROMPT
from agent.parser import AgentPlan

load_dotenv()


class SmartMeterAgent:

    def __init__(self):

        self.llm = ChatGroq(
            model=os.getenv("MODEL_NAME"),
            api_key=os.getenv("GROQ_API_KEY"),
            temperature=0,
        )

        # Force structured output
        self.model = self.llm.with_structured_output(
            AgentPlan
        )

        self.prompt = ChatPromptTemplate.from_messages(
            [
                ("system", SYSTEM_PROMPT),
                ("human", "{query}")
            ]
        )

        self.chain = self.prompt | self.model

    def invoke(self, query):

        return self.chain.invoke(
            {
                "query": query
            }
        )