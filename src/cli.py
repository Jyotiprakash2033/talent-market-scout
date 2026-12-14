
import argparse

from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from langgraph.types import Command

from src.graph import graph
from src.state import create_initial_state

from src.reporting.exporters import export_report


def main():

    parser = argparse.ArgumentParser(
        description="Talent Market Scout Agent"
    )

    parser.add_argument(
        "--request",
        type=str,
        help="Natural-language hiring request",
    )

    parser.add_argument(
        "--output",
        type=str,
        help="Directory for exported reports",
    )

    args = parser.parse_args()

    print("\n" + "=" * 60)
    print("TALENT MARKET SCOUT AGENT")
    print("=" * 60)

    raw_request = (
        args.request
        or input("\nEnter your hiring request: ")
    ).strip()

    if not raw_request:

        print("A hiring request is required.")
        return 1

    thread_id = str(uuid4())

    config = {
        "configurable": {
            "thread_id": thread_id,
        }
    }

    print("\nThread ID:", thread_id)

    try:

        result = graph.invoke(
            create_initial_state(raw_request),
            config=config,
        )

        # Resume the same graph execution after
        # receiving clarification answers.
        while result.get("__interrupt__"):

            pending = result["__interrupt__"][0]

            payload = pending.value

            print("\nClarification required")

            if payload.get("reason"):
                print(payload["reason"])

            for index, question in enumerate(
                payload.get("questions", []),
                start=1,
            ):

                print(f"{index}. {question}")

            answer = input(
                "\nYour response: "
            ).strip()

            result = graph.invoke(
                Command(resume=answer),
                config=config,
            )

    except KeyboardInterrupt:

        print("\nExecution cancelled.")
        return 130

    except Exception as error:

        print(
            "\nExecution failed:",
            type(error).__name__,
        )

        return 1

    report = result.get("report")

    if (
        result.get("status") != "completed"
        or report is None
    ):

        print("\nUnable to complete the market report.")

        for error in result.get("errors", []):
            print("-", error)

        return 1

    print("\n" + "=" * 60)
    print("MARKET REPORT")
    print("=" * 60)

    print("\nBRIEF SUMMARY")
    print(report.brief_summary)

    print("\nMARKET INSIGHTS")

    for insight in report.market_insights:

        print(f"\n{insight.title}")
        print(insight.finding)

        print(
            f"Confidence: {insight.confidence} | "
            f"Evidence: {insight.evidence_count}"
        )

    print("\nHIRING RECOMMENDATIONS")

    for item in report.hiring_recommendations:

        print(f"\n[{item.category}]")
        print(item.recommendation)

    print("\nHIRING OUTLOOK")
    print(report.hiring_outlook.classification)
    print(report.hiring_outlook.reason)

    print("\nRUN STATISTICS")

    notes = report.run_notes

    print(
        "Collected postings:",
        notes.total_collected_postings,
    )

    print(
        "Relevant postings:",
        notes.relevant_postings,
    )

    print(
        "Analysed postings:",
        notes.analysed_postings,
    )

    print(
        "Jobs API calls:",
        notes.jobs_api_calls,
    )

    print(
        "Search expansions:",
        notes.search_expansions,
    )

    print(
        "Overall confidence:",
        report.market_analysis.confidence.overall.level,
    )

    if notes.warnings:

        print("\nWARNINGS")

        for warning in notes.warnings:
            print("-", warning)

    if notes.errors:

        print("\nRECORDED PROCESSING ERRORS")

        for error in notes.errors:
            print("-", error)

    timestamp = datetime.now(
        timezone.utc
    ).strftime("%Y%m%d-%H%M%S")

    output_directory = (
        Path(args.output)
        if args.output
        else Path("outputs") / (
            f"{timestamp}-{thread_id[:8]}"
        )
    )

    try:

        paths = export_report(
            report,
            output_directory,
        )

    except OSError as error:

        print(
            "\nReport generated but export failed:",
            type(error).__name__,
        )

        return 1

    print("\nREPORTS SAVED")

    for report_format, path in paths.items():

        print(
            f"{report_format}: "
            f"{path.resolve()}"
        )

    return 0


if __name__ == "__main__":

    raise SystemExit(main())
