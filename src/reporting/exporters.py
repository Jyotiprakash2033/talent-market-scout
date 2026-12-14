
from pathlib import Path
from urllib.parse import urlparse

from src.schemas import MarketReport


def safe_text(value) -> str:
    """Escape external text for Markdown rendering."""

    text = str(value if value is not None else "")
    text = " ".join(text.split())

    text = text.replace("&", "&amp;")
    text = text.replace("<", "&lt;")
    text = text.replace(">", "&gt;")

    for char in ("\\", "`", "*", "_", "[", "]", "|"):
        text = text.replace(char, "\\" + char)

    return text


def safe_url(url: str | None) -> str:
    """Allow only valid HTTP and HTTPS source links."""

    if not url:
        return "Unavailable"

    try:
        parsed = urlparse(url)

        if (
            parsed.scheme not in {"http", "https"}
            or not parsed.netloc
            or any(char.isspace() for char in url)
        ):
            return "Unavailable"

    except ValueError:
        return "Unavailable"

    return safe_text(url)


def render_json(report: MarketReport) -> str:
    """Serialise the canonical report."""

    return report.model_dump_json(indent=2)


def render_markdown(report: MarketReport) -> str:
    """Render a customer-facing market brief."""

    lines = []

    def add(text=""):
        lines.append(text)

    request = report.hiring_request

    role = " ".join(
        value
        for value in [
            request.seniority,
            request.role,
        ]
        if value
    ) or "Requested role"

    location = request.location or "Requested market"

    # Report header.
    add("# Talent Market Brief")
    add()
    add(
        f"## {safe_text(role)} — "
        f"{safe_text(location)}"
    )
    add()
    add(
        f"Generated: "
        f"{report.generated_at.isoformat()}"
    )
    add(
        f"Overall confidence: "
        f"**{report.market_analysis.confidence.overall.level}**"
    )
    add()

    # Executive summary.
    add("## 1. Brief Summary")
    add()
    add(safe_text(report.brief_summary))
    add()

    # Market insights.
    add("## 2. Market Insights")
    add()

    categories = [
        ("demand", "Demand and Employers"),
        ("compensation", "Compensation"),
        ("skills", "Skill Requirements"),
    ]

    for category, heading in categories:

        add(f"### {heading}")
        add()

        for insight in report.market_insights:

            if insight.category != category:
                continue

            add(f"#### {safe_text(insight.title)}")
            add()
            add(safe_text(insight.finding))
            add()

            add(
                f"- Confidence: "
                f"**{insight.confidence}**"
            )

            add(
                f"- Supporting observations: "
                f"{insight.evidence_count}"
            )

            if insight.evidence_ids:

                identifiers = ", ".join(
                    safe_text(identifier)
                    for identifier in insight.evidence_ids
                )

                add(f"- Evidence IDs: {identifiers}")

            add()

    # Hiring recommendations.
    add("## 3. Hiring Recommendations")
    add()

    recommendation_titles = {
        "job_title": "Job Title and Positioning",
        "compensation": "Compensation Guidance",
        "skills": "Skill Requirements",
    }

    for item in report.hiring_recommendations:

        heading = recommendation_titles[item.category]

        add(f"### {heading}")
        add()
        add(safe_text(item.recommendation))
        add()
        add(f"Rationale: {safe_text(item.rationale)}")
        add()

        add(
            f"- Confidence: "
            f"**{item.confidence}**"
        )

        add(
            f"- Supporting observations: "
            f"{item.evidence_count}"
        )

        if item.evidence_ids:

            identifiers = ", ".join(
                safe_text(identifier)
                for identifier in item.evidence_ids
            )

            add(f"- Evidence IDs: {identifiers}")

        add()

    # Hiring outlook.
    outlook = report.hiring_outlook

    add("## 4. Hiring Outlook")
    add()
    add(f"**{outlook.classification}**")
    add()
    add(safe_text(outlook.reason))
    add()
    add(f"Confidence: **{outlook.confidence}**")
    add()

    for limitation in outlook.limitations:
        add(f"- {safe_text(limitation)}")

    add()

    # Detailed statistics.
    add("## 5. Supporting Statistics")
    add()

    analysis = report.market_analysis
    demand = analysis.demand
    compensation = analysis.compensation
    skills = analysis.skills

    add("### Demand")
    add()
    add("| Metric | Value |")
    add("| --- | ---: |")

    demand_metrics = [
        (
            "Relevant postings",
            demand.total_relevant_postings,
        ),
        (
            "Unique employers",
            demand.unique_employers,
        ),
        (
            "Postings in last 7 days",
            demand.postings_last_7_days,
        ),
        (
            "Postings in last 30 days",
            demand.postings_last_30_days,
        ),
        (
            "Employer coverage",
            f"{demand.employer_coverage_pct:.2f}%",
        ),
        (
            "Posting date coverage",
            f"{demand.posting_date_coverage_pct:.2f}%",
        ),
    ]

    for label, value in demand_metrics:
        add(f"| {label} | {value} |")

    add()

    if demand.top_employers:

        add("### Observed Employers")
        add()
        add("| Employer | Postings |")
        add("| --- | ---: |")

        for item in demand.top_employers:
            add(
                f"| {safe_text(item.employer)} "
                f"| {item.posting_count} |"
            )

        add()

    add("### Compensation")
    add()

    add(
        f"Employer-disclosed salary coverage: "
        f"{compensation.disclosure_rate_pct:.2f}%"
    )
    add()

    if compensation.statistics:

        add(
            "| Currency | Observations | "
            "Annual median | 25th percentile | "
            "75th percentile |"
        )

        add("| --- | ---: | ---: | ---: | ---: |")

        for item in compensation.statistics:

            add(
                f"| {safe_text(item.currency)} "
                f"| {item.sample_size} "
                f"| {item.median:,.2f} "
                f"| {item.percentile_25:,.2f} "
                f"| {item.percentile_75:,.2f} |"
            )

    else:

        add(
            "No comparable employer-disclosed "
            "salary statistics are available."
        )

    add()

    add("### Skills")
    add()

    add(
        f"Extraction coverage: "
        f"{skills.analysed_postings} of "
        f"{skills.total_relevant_postings} postings "
        f"({skills.extraction_coverage_pct:.2f}%)."
    )

    add()

    skill_categories = [
        (
            "Technical Skills",
            skills.technical_skills,
        ),
        (
            "Non-technical Skills",
            skills.non_technical_skills,
        ),
    ]

    for heading, frequencies in skill_categories:

        add(f"#### {heading}")
        add()

        if not frequencies:
            add("No usable observations available.")
            add()
            continue

        add("| Skill | Postings | Frequency |")
        add("| --- | ---: | ---: |")

        for item in frequencies:

            add(
                f"| {safe_text(item.skill)} "
                f"| {item.posting_count} "
                f"| {item.percentage:.2f}% |"
            )

        add()

    # Execution notes.
    notes = report.run_notes

    add("## 6. Run Notes")
    add()

    add(
        f"Original request: "
        f"{safe_text(notes.original_request)}"
    )

    add()

    run_metrics = [
        ("Model", notes.llm_model),
        ("Jobs provider", notes.jobs_provider),
        ("Collected postings", notes.total_collected_postings),
        ("Relevant postings", notes.relevant_postings),
        ("Analysed postings", notes.analysed_postings),
        ("Jobs API calls", notes.jobs_api_calls),
        ("Search expansions", notes.search_expansions),
    ]

    add("| Metric | Value |")
    add("| --- | --- |")

    for label, value in run_metrics:
        add(f"| {label} | {safe_text(value)} |")

    add()

    add("### Clarification History")
    add()

    if notes.clarification_history:

        for index, exchange in enumerate(
            notes.clarification_history,
            start=1,
        ):

            add(f"**Round {index}**")
            add()

            for question in exchange.questions:
                add(f"- Question: {safe_text(question)}")

            add(
                f"- Answer: "
                f"{safe_text(exchange.answers)}"
            )

            add()

    else:

        add("No clarification was required.")
        add()

    add("### Search History")
    add()

    if notes.search_history:

        add(
            "| Query | Location | Retrieved | "
            "New unique postings | Status |"
        )

        add("| --- | --- | ---: | ---: | --- |")

        for entry in notes.search_history:

            add(
                f"| {safe_text(entry.get('title', ''))} "
                f"| {safe_text(entry.get('location', ''))} "
                f"| {safe_text(entry.get('retrieved', '-'))} "
                f"| {safe_text(entry.get('new_unique_postings', '-'))} "
                f"| {safe_text(entry.get('status', ''))} |"
            )

        add()

    else:

        add("No search history available.")
        add()

    note_sections = [
        ("Assumptions", notes.assumptions),
        ("Warnings", notes.warnings),
        ("Errors", notes.errors),
        ("Limitations", notes.limitations),
    ]

    for heading, items in note_sections:

        add(f"### {heading}")
        add()

        if items:

            for item in items:
                add(f"- {safe_text(item)}")

        else:

            add("None recorded.")

        add()

    # Evidence registry.
    add("## 7. Supporting Evidence")
    add()

    if report.evidence:

        add(
            "| Posting ID | Job title | Employer | "
            "Location | Source URL |"
        )

        add("| --- | --- | --- | --- | --- |")

        for item in report.evidence:

            add(
                f"| {safe_text(item.posting_id)} "
                f"| {safe_text(item.title)} "
                f"| {safe_text(item.company or 'Unknown')} "
                f"| {safe_text(item.location or 'Unknown')} "
                f"| {safe_url(item.source_url)} |"
            )

    else:

        add("No supporting postings were available.")

    add()
    add("---")
    add()
    add(
        "Generated by Talent Market Scout Agent. "
        "Findings represent collected market evidence "
        "and should be interpreted alongside the "
        "documented limitations."
    )

    return "\n".join(lines).rstrip() + "\n"


def export_report(
    report: MarketReport,
    output_directory: str | Path,
) -> dict[str, Path]:
    """Save JSON and Markdown versions of a report."""

    directory = Path(output_directory)

    directory.mkdir(
        parents=True,
        exist_ok=True,
    )

    json_path = directory / "report.json"
    markdown_path = directory / "report.md"

    json_content = render_json(report)
    markdown_content = render_markdown(report)

    json_path.write_text(
        json_content + "\n",
        encoding="utf-8",
    )

    markdown_path.write_text(
        markdown_content,
        encoding="utf-8",
    )

    return {
        "json": json_path,
        "markdown": markdown_path,
    }
