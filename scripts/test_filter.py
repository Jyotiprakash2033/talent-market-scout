
from src.nodes.filter import filter_node
from src.schemas import HiringRequest, JobPosting
from src.state import create_initial_state


state = create_initial_state(
    "Senior Data Analyst, Bangalore"
)

state["request"] = HiringRequest(
    role="Data Analyst",
    seniority="Senior",
    location="Bangalore",
    country_code="in",
)

state["postings"] = [
    JobPosting(
        id="test-1",
        title="Senior Data Analyst",
        location="Bengaluru, Karnataka",
        description="Senior analyst with Python, SQL and Power BI.",
        source="test",
    ),
    JobPosting(
        id="test-2",
        title="Data Analytics Intern",
        location="Bangalore",
        description="Internship for undergraduate students.",
        source="test",
    ),
    JobPosting(
        id="test-3",
        title="Senior Data Analyst",
        location="Mumbai, Maharashtra",
        description="Data analysis and reporting.",
        source="test",
    ),
    JobPosting(
        id="test-4",
        title="Senior Mechanical Engineer",
        location="Bangalore",
        description="Mechanical design and manufacturing.",
        source="test",
    ),
    JobPosting(
        id="test-5",
        title="Senior Data Analytics Specialist",
        location="Bengaluru",
        description="Data analysis, SQL and dashboard development.",
        source="test",
    ),
]

result = filter_node(state)

accepted = {
    job.id for job in result["relevant_postings"]
}

print("\nRelevant postings:")

for job in result["relevant_postings"]:
    print(job.id, "-", job.title)

print("\nAccepted IDs:", accepted)
print("Warnings:", result["warnings"])
print("Errors:", result["errors"])

assert accepted == {"test-1", "test-5"}

print("\nRelevance filtering test PASSED.")
