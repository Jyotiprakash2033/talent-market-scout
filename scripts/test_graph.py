
from uuid import uuid4

from langgraph.types import Command

from src.graph import graph
from src.state import create_initial_state


def new_config():
    return {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }


# Test 1: Clear request
print("\n--- Test 1: Clear Request ---")

config = new_config()

result = graph.invoke(
    create_initial_state("Data Analyst, Bangalore"),
    config=config,
)

assert result["status"] == "completed"
assert not result.get("__interrupt__")
assert not result["needs_clarification"]

print(result["request"].model_dump_json(indent=2))
print("Status:", result["status"])
print("PASSED")


# Test 2: Ambiguous request
print("\n--- Test 2: Ambiguous Request ---")

config = new_config()

result = graph.invoke(
    create_initial_state("Engineer, Texas"),
    config=config,
)

assert result.get("__interrupt__")

payload = result["__interrupt__"][0].value

print("Status:", payload["status"])

for question in payload["questions"]:
    print("-", question)

print("Graph paused successfully")


# Test 3: Checkpoint inspection
print("\n--- Test 3: Checkpoint Inspection ---")

snapshot = graph.get_state(config)

assert snapshot.values["raw_request"] == "Engineer, Texas"
assert "clarify" in snapshot.next

print("Pending nodes:", snapshot.next)
print("Original request preserved")
print("PASSED")


# Test 4: Resume interrupted execution
print("\n--- Test 4: Resume Execution ---")

answer = "Software Engineer in Austin, Texas."

print("Answer:", answer)

result = graph.invoke(
    Command(resume=answer),
    config=config,
)

assert not result.get("__interrupt__")
assert result["status"] == "completed"
assert result["clarification_rounds"] == 1
assert len(result["clarification_history"]) == 1

assert (
    result["clarification_history"][0].answers
    == answer
)

print(result["request"].model_dump_json(indent=2))
print("Clarification rounds:", result["clarification_rounds"])
print("Status:", result["status"])
print("PASSED")

print("\nAll graph smoke tests passed.")
