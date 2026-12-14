
from collections import defaultdict

from src.schemas import (
    JobPosting,
    PostingExtraction,
    SkillFrequency,
    SkillsAnalysis,
)


SKILL_ALIASES = {
    # Programming languages
    "python": "Python",
    "python3": "Python",
    "python 3": "Python",
    "javascript": "JavaScript",
    "js": "JavaScript",
    "typescript": "TypeScript",
    "ts": "TypeScript",
    "c++": "C++",
    "cpp": "C++",
    "c#": "C#",
    "c sharp": "C#",
    "java": "Java",
    "sql": "SQL",
    "structured query language": "SQL",

    # Databases
    "postgres": "PostgreSQL",
    "postgresql": "PostgreSQL",
    "postgre sql": "PostgreSQL",
    "mysql": "MySQL",
    "mongo db": "MongoDB",
    "mongodb": "MongoDB",
    "ms sql server": "Microsoft SQL Server",
    "sql server": "Microsoft SQL Server",
    "mssql": "Microsoft SQL Server",

    # Analytics and visualisation
    "powerbi": "Power BI",
    "power bi": "Power BI",
    "microsoft power bi": "Power BI",
    "excel": "Microsoft Excel",
    "ms excel": "Microsoft Excel",
    "microsoft excel": "Microsoft Excel",
    "tableau": "Tableau",
    "power query": "Power Query",

    # Development frameworks and tools
    "react": "React",
    "reactjs": "React",
    "react.js": "React",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "git": "Git",
    "docker": "Docker",
    "k8s": "Kubernetes",
    "kubernetes": "Kubernetes",

    # Cloud platforms
    "aws": "AWS",
    "amazon web services": "AWS",
    "azure": "Microsoft Azure",
    "microsoft azure": "Microsoft Azure",
    "gcp": "Google Cloud Platform",
    "google cloud platform": "Google Cloud Platform",

    # AI and machine learning
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "nlp": "Natural Language Processing",
    "natural language processing": "Natural Language Processing",
    "deep learning": "Deep Learning",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "scikit-learn": "scikit-learn",
    "sklearn": "scikit-learn",

    # Professional skills
    "communication": "Communication",
    "communication skills": "Communication",
    "teamwork": "Teamwork",
    "team work": "Teamwork",
    "team collaboration": "Teamwork",
    "problem solving": "Problem Solving",
    "problem-solving": "Problem Solving",
    "analytical skills": "Analytical Thinking",
    "analytical thinking": "Analytical Thinking",
    "attention to detail": "Attention to Detail",
    "stakeholder management": "Stakeholder Management",

    # Data and analytics
    "bigquery": "BigQuery",
    "big query": "BigQuery",
    "google bigquery": "BigQuery",
    "google big query": "BigQuery",
    "organizational skills": "Organizational Skills",
    "organisational skills": "Organizational Skills",
    "project management skills": "Project Management",
    "project management": "Project Management",
}


def normalize_skill(
    skill: str,
) -> str:
    """Return a canonical skill name."""

    cleaned = " ".join(skill.strip().split())

    if not cleaned:
        return ""

    return SKILL_ALIASES.get(
        cleaned.casefold(),
        cleaned,
    )


def build_frequencies(
    evidence: dict[str, set[str]],
    names: dict[str, str],
    denominator: int,
) -> list[SkillFrequency]:

    if denominator == 0:
        return []

    frequencies = []

    for key, posting_ids in sorted(
        evidence.items(),
        key=lambda item: (
            -len(item[1]),
            item[0],
        ),
    ):

        count = len(posting_ids)

        frequencies.append(
            SkillFrequency(
                skill=names[key],

                posting_count=count,

                percentage=round(
                    count / denominator * 100,
                    2,
                ),

                evidence_ids=sorted(posting_ids),
            )
        )

    return frequencies


def analyse_skills(
    postings: list[JobPosting],
    extractions: list[PostingExtraction],
) -> SkillsAnalysis:
    """Calculate canonical skill frequencies."""

    valid_ids = {
        posting.id
        for posting in postings
    }

    total = len(valid_ids)

    technical_evidence = defaultdict(set)
    non_technical_evidence = defaultdict(set)

    technical_names = {}
    non_technical_names = {}

    analysed_ids = set()
    postings_with_skills = set()

    for extraction in extractions:

        posting_id = extraction.posting_id

        # Ignore unknown posting IDs.
        if posting_id not in valid_ids:
            continue

        # Ignore duplicate extraction records.
        if posting_id in analysed_ids:
            continue

        analysed_ids.add(posting_id)

        technical_keys = set()

        for raw_skill in extraction.technical_skills:

            skill = normalize_skill(raw_skill)

            if not skill:
                continue

            key = skill.casefold()

            technical_keys.add(key)

            technical_names.setdefault(
                key,
                skill,
            )

            technical_evidence[key].add(
                posting_id
            )

            postings_with_skills.add(posting_id)

        for raw_skill in extraction.non_technical_skills:

            skill = normalize_skill(raw_skill)

            if not skill:
                continue

            key = skill.casefold()

            # Prevent the same skill from appearing
            # in both categories for one posting.
            if key in technical_keys:
                continue

            non_technical_names.setdefault(
                key,
                skill,
            )

            non_technical_evidence[key].add(
                posting_id
            )

            postings_with_skills.add(posting_id)

    analysed_count = len(analysed_ids)

    coverage = (
        round(analysed_count / total * 100, 2)
        if total
        else 0.0
    )

    technical_skills = build_frequencies(
        technical_evidence,
        technical_names,
        analysed_count,
    )

    non_technical_skills = build_frequencies(
        non_technical_evidence,
        non_technical_names,
        analysed_count,
    )

    limitations = [
        "Skill percentages use successfully analysed "
        "postings as their denominator.",
        "Skill frequencies represent observed job "
        "requirements, not candidate skill availability.",
        "Skill extraction quality depends on the model "
        "and available job description text.",
    ]

    if analysed_count < total:

        limitations.append(
            f"Skill extraction succeeded for "
            f"{analysed_count} of {total} relevant postings."
        )

    if not analysed_count:

        limitations.append(
            "No successfully analysed postings were "
            "available for skill frequency estimation."
        )

    return SkillsAnalysis(
        total_relevant_postings=total,

        analysed_postings=analysed_count,

        extraction_coverage_pct=coverage,

        postings_with_skills=len(
            postings_with_skills
        ),

        unique_technical_skills=len(
            technical_skills
        ),

        unique_non_technical_skills=len(
            non_technical_skills
        ),

        technical_skills=technical_skills,

        non_technical_skills=non_technical_skills,

        limitations=limitations,
    )
