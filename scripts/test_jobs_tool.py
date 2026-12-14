
from langchain_core.messages import HumanMessage, SystemMessage

from src.llm import get_llm
from src.tools.jobs_api import search_jobs


model = get_llm().bind_tools([search_jobs])

response = model.invoke([
    SystemMessage(content=(
        "You are a job search agent. "
        "Use the search_jobs tool exactly once. "
        "Do not invent job postings."
    )),
    HumanMessage(content=(
        "Find Data Analyst jobs in Bangalore, India. "
        "Use country code in."
    )),
])

assert response.tool_calls, "No tool call generated"

call = response.tool_calls[0]

print("\nModel-selected tool:", call["name"])
print("Arguments:", call["args"])

assert call["name"] == "search_jobs"

args = call["args"]

assert args["country_code"].lower() == "in"
assert "data analyst" in args["title"].lower()
assert args["location"].lower() in {
    "bangalore",
    "bengaluru",
    "bangalore, india",
    "bengaluru, india",
}

assert not args.get("cursor")

# Execute one validated tool call.
result = search_jobs.invoke(args)

postings = result["postings"]

print("\nSearch query:", result["query"])
print("Postings retrieved:", len(postings))
print("API requests:", result["request_count"])
print("Cursor available:", bool(result["cursor"]))

for posting in postings[:3]:
    print("\nTitle:", posting["title"])
    print("Employer:", posting["company"])
    print("Location:", posting["location"])

assert postings, "No postings returned"

print("\nLive model-driven tool calling test PASSED.")
