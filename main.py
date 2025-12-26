import os
import warnings
warnings.filterwarnings("ignore")

from dotenv import load_dotenv
from pydantic import BaseModel, Field
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage
from langchain.agents import create_agent

# Import your tools
from tools import (
    save_technical_report,
    search_wikipedia_architecture,
    search_refactoring_guru,
    search_general_tech
)

load_dotenv()

# --- Output Model Definition ---
class ResponseModel(BaseModel):
    topic: str = Field(description="The name of the pattern or architecture consulted")
    summary: str = Field(description="Detailed and complete technical explanation of the topic")
    code_example: str | None = Field(default=None, description="Code or pseudo-code example if found")
    sources: list[str] = Field(default=[], description="List of URLs found")

# --- Configuración del Agente ---
llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

tools = [
    save_technical_report,
    search_wikipedia_architecture,
    search_refactoring_guru,
    search_general_tech
]

agent_executor = create_agent(llm, tools=tools)

# --- Lógica de Ejecución ---
# --- Execution Logic ---
def run_architect_agent(user_query: str):
    print(f"\nResearching: {user_query}...\n")

    # 1. The agent investigates
    events = agent_executor.invoke(
        {"messages": [HumanMessage(content=user_query)]}
    )
    raw_text = events["messages"][-1].content

    # 2. The LLM structures and cleans the response
    print("Generating full report...\n")
    structured_llm = llm.with_structured_output(ResponseModel)

    final_object = structured_llm.invoke(
        f"""
        Generate a detailed technical report based on the following research.
        Do not summarize too much, I want the full explanation.

        RESEARCH:
        {raw_text}
        """
    )

    return final_object

# --- Main Loop ---
if __name__ == "__main__":
    while True:
        try:
            q = input("\nWhich pattern or architecture do you need information about? (or 'exit'): ")
            if q.lower() in ["salir", "exit"]:
                break

            response = run_architect_agent(q)

            if response:
                print("\n" + "=" * 60)
                print(f"TOPIC: {response.topic.upper()}")
                print("=" * 60)

                print(f"\nTECHNICAL REPORT:\n{response.summary}\n")

                if response.code_example:
                    print("-" * 30)
                    print(f"CODE EXAMPLE:\n{response.code_example}\n")

                print("-" * 60)
                if response.sources:
                    print(f"SOURCES:")
                    for s in response.sources:
                        print(f"   - {s}")
                else:
                    print("SOURCES: No specific URLs detected.")
                print("=" * 60)

        except Exception as e:
            print(f"Error: {e}")