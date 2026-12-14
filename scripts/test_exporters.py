
from pathlib import Path
from tempfile import TemporaryDirectory

from src.reporting.exporters import (
    render_json,
    render_markdown,
    export_report,
    safe_text,
    safe_url,
)

from src.schemas import MarketReport

from scripts.test_report_schema import report


# Test 1: JSON rendering.
json_content = render_json(report)

restored = MarketReport.model_validate_json(
    json_content
)

assert restored == report

print("PASSED: JSON report rendering")


# Test 2: Required Markdown sections.
markdown = render_markdown(report)

required_sections = [
    "## 1. Brief Summary",
    "## 2. Market Insights",
    "## 3. Hiring Recommendations",
    "## 4. Hiring Outlook",
    "## 5. Supporting Statistics",
    "## 6. Run Notes",
    "## 7. Supporting Evidence",
]

for section in required_sections:

    assert section in markdown, (
        f"Missing section: {section}"
    )

print("PASSED: Required Markdown sections")


# Test 3: Content consistency.
assert report.brief_summary in markdown

for insight in report.market_insights:
    assert safe_text(insight.finding) in markdown

for item in report.hiring_recommendations:

    assert safe_text(
        item.recommendation
    ) in markdown

assert report.hiring_outlook.classification in markdown

print("PASSED: JSON and Markdown content consistency")


# Test 4: Evidence references.
for evidence in report.evidence:

    assert safe_text(
        evidence.posting_id
    ) in markdown

    assert safe_text(evidence.title) in markdown

print("PASSED: Evidence reference rendering")


# Test 5: Missing compensation.
assert (
    "No comparable employer-disclosed "
    "salary statistics are available."
) in markdown

print("PASSED: Missing salary rendering")


# Test 6: Markdown escaping.
assert safe_text("Company A | Company B") == (
    "Company A \\| Company B"
)

assert "<script>" not in safe_text(
    "<script>alert(1)</script>"
)

print("PASSED: External text escaping")


# Test 7: Source URL validation.
assert safe_url(None) == "Unavailable"

assert safe_url("javascript:alert(1)") == (
    "Unavailable"
)

assert safe_url("https://example.com/job") == (
    "https://example.com/job"
)

print("PASSED: Source URL validation")


# Test 8: Actual file exports.
with TemporaryDirectory() as directory:

    paths = export_report(
        report,
        directory,
    )

    assert paths["json"].exists()

    assert paths["markdown"].exists()

    assert paths["json"].name == "report.json"

    assert paths["markdown"].name == "report.md"

    saved_report = MarketReport.model_validate_json(
        paths["json"].read_text(
            encoding="utf-8"
        )
    )

    assert saved_report == report

    saved_markdown = paths["markdown"].read_text(
        encoding="utf-8"
    )

    assert saved_markdown == markdown

print("PASSED: File export and restoration")


# Test 9: Unicode preservation.
unicode_report = report.model_copy(
    update={
        "brief_summary": (
            "Compensation evidence for Bengaluru "
            "is unavailable. The requested currency "
            "is ₹."
        )
    }
)

with TemporaryDirectory() as directory:

    paths = export_report(
        unicode_report,
        directory,
    )

    assert "₹" in paths["markdown"].read_text(
        encoding="utf-8"
    )

    restored = MarketReport.model_validate_json(
        paths["json"].read_text(
            encoding="utf-8"
        )
    )

    assert restored == unicode_report

print("PASSED: Unicode preservation")


print("\nAll report exporter tests passed.")
