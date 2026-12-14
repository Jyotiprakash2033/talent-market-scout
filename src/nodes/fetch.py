
import json
from datetime import datetime, timedelta, timezone

import httpx
from langchain_core.messages import HumanMessage, SystemMessage

from src.config import get_settings
from src.llm import get_llm
from src.prompts.fetch import FETCH_SYSTEM_PROMPT
from src.schemas import JobPosting
from src.state import AgentState
from src.tools.jobs_api import search_jobs
from src.utils.deduplication import deduplicate_postings


def query_key(query) -> str:
    """Identify a provider search independently of local date filters."""

    return "|".join([
        query.title.casefold().strip(),
        query.location.casefold().strip(),
        query.country_code.lower(),
    ])


def fetch_node(state: AgentState) -> dict:
    """Collect job postings using controlled tool calling."""

    settings = get_settings()
    plan = state["search_plan"]

    postings = list(state.get("postings", []))
    calls = state.get("jobs_api_calls", 0)
    cursors = dict(state.get("search_cursors", {}))

    history = []
    warnings = []
    errors = []

    model = get_llm().bind_tools([search_jobs])

    # Reserve some API calls for search expansion.
    round_number = state.get("search_retry_count", 0)

    total_budget = settings.max_jobs_api_calls_per_run

    total_rounds = settings.max_search_retries + 1

    round_budget = min(
        total_budget,
        (
            total_budget * (round_number + 1)
            + total_rounds - 1
        ) // total_rounds,
    )

    while (
        calls < round_budget
        and (
            len(postings) < plan.target_postings
            or (
                round_number > 0
                and len(state.get("relevant_postings", []))
                < settings.min_postings
            )
        )
    ):
        available = {}

        for query in plan.queries:
            key = query_key(query)

            # A known query with no cursor is exhausted.
            if key in cursors and not cursors[key]:
                continue

            available[key] = query

        if not available:
            break

        options = [
            {
                "title": query.title,
                "location": query.location,
                "country_code": query.country_code,
                "cursor": cursors.get(key),
            }
            for key, query in available.items()
        ]

        context = {
            "available_queries": options,
            "postings_collected": len(postings),
            "target_postings": plan.target_postings,
            "remaining_api_calls": round_budget - calls,
        }

        # Let the model select the next search.
        try:
            response = model.invoke([
                SystemMessage(content=FETCH_SYSTEM_PROMPT),
                HumanMessage(content=json.dumps(context)),
            ])

        except Exception as error:
            errors.append(
                f"Search selection failed: {type(error).__name__}"
            )
            break

        tool_calls = response.tool_calls

        if (
            len(tool_calls) != 1
            or tool_calls[0]["name"] != "search_jobs"
        ):
            warnings.append(
                "Model did not generate one valid search call."
            )
            break

        args = tool_calls[0]["args"]

        # Match model arguments against the approved plan.
        selected_key = None
        selected_query = None

        for key, query in available.items():

            if (
                str(args.get("title", "")).strip().casefold()
                == query.title.strip().casefold()
                and
                str(args.get("location", "")).strip().casefold()
                == query.location.strip().casefold()
                and
                str(args.get("country_code", "")).lower()
                == query.country_code.lower()
            ):
                selected_key = key
                selected_query = query
                break

        if selected_query is None:
            warnings.append(
                "Model selected a query outside the search plan."
            )
            break

        expected_cursor = cursors.get(selected_key)

        if args.get("cursor") != expected_cursor:
            warnings.append(
                "Invalid pagination cursor was corrected."
            )

        safe_args = {
            "title": selected_query.title,
            "location": selected_query.location,
            "country_code": selected_query.country_code,
            "cursor": expected_cursor,
        }

        # Count attempted requests, including failures.
        calls += 1

        try:
            result = search_jobs.invoke(safe_args)

        except httpx.HTTPStatusError as error:

            status = error.response.status_code

            errors.append(
                f"Jobs API returned HTTP {status}."
            )

            history.append({
                "title": selected_query.title,
                "location": selected_query.location,
                "status": "failed",
                "http_status": status,
            })

            if status in {401, 403, 429}:
                break

            cursors[selected_key] = None
            continue

        except Exception as error:

            errors.append(
                f"Jobs API failure: {type(error).__name__}"
            )

            history.append({
                "title": selected_query.title,
                "location": selected_query.location,
                "status": "failed",
                "error": type(error).__name__,
            })

            cursors[selected_key] = None
            continue

        warnings.extend(result.get("warnings", []))

        new_postings = [
            JobPosting.model_validate(item)
            for item in result["postings"]
        ]

        # Enforce the configured posting date window.
        cutoff = datetime.now(timezone.utc) - timedelta(
            days=selected_query.days
        )

        recent_postings = []

        for posting in new_postings:

            created = posting.created_at

            if created is not None:

                if created.tzinfo is None:
                    created = created.replace(
                        tzinfo=timezone.utc
                    )

                if created < cutoff:
                    continue

            recent_postings.append(posting)

        previous_count = len(postings)

        postings = deduplicate_postings(
            postings + recent_postings
        )

        new_cursor = result.get("cursor")

        # Prevent repeated cursor loops.
        if new_cursor == expected_cursor:
            new_cursor = None

        cursors[selected_key] = new_cursor

        history.append({
            "title": selected_query.title,
            "location": selected_query.location,
            "country_code": selected_query.country_code,
            "days": selected_query.days,
            "retrieved": len(new_postings),
            "within_date_filter": len(recent_postings),
            "new_unique_postings": (
                len(postings) - previous_count
            ),
            "status": "success",
        })

    if calls >= total_budget:
        warnings.append(
            "Jobs API request budget exhausted."
        )

    if len(postings) < plan.target_postings:
        warnings.append(
            f"Collected {len(postings)} unique postings "
            f"against a target of {plan.target_postings}."
        )

    return {
        "postings": postings,
        "jobs_api_calls": calls,
        "search_history": history,
        "search_cursors": cursors,
        "warnings": warnings,
        "errors": errors,
        "status": "processing",
    }
