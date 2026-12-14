
from uuid import uuid4

from langgraph.types import Command

from src.graph import graph
from src.state import create_initial_state


def main():
    print("\nTalent Market Scout")
    print("=" * 40)

    raw_request = input("\nEnter your hiring request: ").strip()

    if not raw_request:
        print("Hiring request cannot be empty.")
        return

    config = {
        "configurable": {
            "thread_id": str(uuid4())
        }
    }

    try:
        print("\nInterpreting hiring request...")

        result = graph.invoke(
            create_initial_state(raw_request),
            config=config,
        )

        # Handle human-in-the-loop clarification.
        while result.get("__interrupt__"):
            payload = result["__interrupt__"][0].value

            print("\nClarification required")
            print("-" * 40)

            if payload.get("reason"):
                print("Reason:", payload["reason"])

            print("\nPlease answer the following questions:")

            for index, question in enumerate(
                payload["questions"], start=1
            ):
                print(f"{index}. {question}")

            answer = input("\nYour answer: ").strip()

            print("\nResuming agent...")

            result = graph.invoke(
                Command(resume=answer),
                config=config,
            )

        if result["status"] == "failed":
            print("\nExecution failed.")

            for error in result.get("errors", []):
                print("-", error)

            return

        print("\nValidated Hiring Request")
        print("-" * 40)

        print(result["request"].model_dump_json(indent=2))

        print(
            "\nClarification rounds:",
            result["clarification_rounds"],
        )

        if result.get("assumptions"):
            print("\nAssumptions:")

            for assumption in result["assumptions"]:
                print("-", assumption)

        if result.get("warnings"):
            print("\nWarnings:")

            for warning in result["warnings"]:
                print("-", warning)

        print("\nRequest interpretation completed.")

    except KeyboardInterrupt:
        print("\nExecution cancelled.")

    except Exception as error:
        print("\nExecution failed:", type(error).__name__)


if __name__ == "__main__":
    main()
