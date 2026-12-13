
import os

from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from pydantic import BaseModel, Field

load_dotenv()

llm = ChatGoogleGenerativeAI(
    model=os.environ["LLM_MODEL"],
    google_api_key=os.environ["GOOGLE_API_KEY"],
    temperature=0,
    max_retries=2,
)

# Test 1: Basic generation
print("\n--- Basic Generation ---")

response = llm.invoke("Reply with exactly: API connection successful")
print(response.text)


# Test 2: Tool calling
@tool
def search_jobs(role: str, location: str) -> str:
    """Search for job postings by role and location."""
    return f"Mock search executed for {role} in {location}"


print("\n--- Tool Calling ---")

llm_with_tools = llm.bind_tools([search_jobs])

response = llm_with_tools.invoke(
    "Use the search_jobs tool to find Data Analyst jobs in Bangalore."
)

assert response.tool_calls, "Model did not generate a tool call"

for call in response.tool_calls:
    print("Tool:", call["name"])
    print("Arguments:", call["args"])
    print("Result:", search_jobs.invoke(call["args"]))


# Test 3: Structured output
class HiringRequest(BaseModel):
    role: str = Field(description="Job title")
    location: str = Field(description="Hiring location")
    seniority: str | None = Field(
        default=None,
        description="Experience or seniority level",
    )


print("\n--- Structured Output ---")

structured_llm = llm.with_structured_output(HiringRequest)

result = structured_llm.invoke(
    "We need a senior backend engineer in Bangalore."
)

assert isinstance(result, HiringRequest)

print(result.model_dump_json(indent=2))

print("\nAll LLM smoke tests completed.")
