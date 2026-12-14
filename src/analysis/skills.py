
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
    "c": "C",
    "c++": "C++",
    "cpp": "C++",
    "c#": "C#",
    "c sharp": "C#",
    "java": "Java",
    "sql": "SQL",
    "structured query language": "SQL",
    "r": "R",
    "golang": "Go",
    "go": "Go",
    "rust": "Rust",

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
    "redis": "Redis",
    "snowflake": "Snowflake",
    "bigquery": "BigQuery",
    "big query": "BigQuery",
    "google bigquery": "BigQuery",
    "google big query": "BigQuery",

    # Analytics and visualisation
    "powerbi": "Power BI",
    "power bi": "Power BI",
    "microsoft power bi": "Power BI",
    "excel": "Microsoft Excel",
    "ms excel": "Microsoft Excel",
    "microsoft excel": "Microsoft Excel",
    "advanced excel": "Advanced Excel",
    "advanced microsoft excel": "Advanced Excel",
    "tableau": "Tableau",
    "power query": "Power Query",
    "data visualization": "Data Visualization",
    "data visualisation": "Data Visualization",
    "data-visualization": "Data Visualization",
    "data-visualisation": "Data Visualization",
    "data cleaning": "Data Cleaning",
    "data cleansing": "Data Cleaning",
    "data analysis": "Data Analysis",
    "data analytics": "Data Analytics",
    "data modelling": "Data Modeling",
    "data modeling": "Data Modeling",
    "statistical analysis": "Statistical Analysis",
    "statistics": "Statistics",
    "databricks": "Databricks",
    "etl": "ETL",
    "elt": "ELT",
    "data warehousing": "Data Warehousing",
    "business intelligence": "Business Intelligence",
    "bi": "Business Intelligence",
    "pandas": "pandas",
    "numpy": "NumPy",
    "matplotlib": "Matplotlib",

    # Development frameworks and tools
    "react": "React",
    "reactjs": "React",
    "react.js": "React",
    "react native": "React Native",
    "node": "Node.js",
    "nodejs": "Node.js",
    "node.js": "Node.js",
    "nextjs": "Next.js",
    "next.js": "Next.js",
    "expressjs": "Express.js",
    "express.js": "Express.js",
    "fastapi": "FastAPI",
    "django": "Django",
    "flask": "Flask",
    "git": "Git",
    "github": "GitHub",
    "docker": "Docker",
    "k8s": "Kubernetes",
    "kubernetes": "Kubernetes",
    "rest api": "REST APIs",
    "rest apis": "REST APIs",
    "restful api": "REST APIs",
    "restful apis": "REST APIs",
    "graphql": "GraphQL",
    "ci/cd": "CI/CD",
    "linux": "Linux",
    "unit testing": "Unit Testing",

    # Cloud platforms
    "aws": "AWS",
    "amazon web services": "AWS",
    "azure": "Microsoft Azure",
    "microsoft azure": "Microsoft Azure",
    "gcp": "Google Cloud Platform",
    "google cloud platform": "Google Cloud Platform",

    # AI and machine learning
    "ai": "Artificial Intelligence",
    "artificial intelligence": "Artificial Intelligence",
    "ml": "Machine Learning",
    "machine learning": "Machine Learning",
    "nlp": "Natural Language Processing",
    "natural language processing": "Natural Language Processing",
    "deep learning": "Deep Learning",
    "tensorflow": "TensorFlow",
    "pytorch": "PyTorch",
    "scikit-learn": "scikit-learn",
    "sklearn": "scikit-learn",
    "llm": "Large Language Models",
    "llms": "Large Language Models",
    "large language models": "Large Language Models",
    "rag": "Retrieval-Augmented Generation",
    "retrieval-augmented generation": "Retrieval-Augmented Generation",

    # Professional skills
    "communication": "Communication",
    "communication skills": "Communication",
    "teamwork": "Teamwork",
    "team work": "Teamwork",
    "team collaboration": "Teamwork",
    "collaboration": "Collaboration",
    "collaboration skills": "Collaboration",
    "problem solving": "Problem Solving",
    "problem-solving": "Problem Solving",
    "problem solving skills": "Problem Solving",
    "analytical skills": "Analytical Thinking",
    "analytical thinking": "Analytical Thinking",
    "attention to detail": "Attention to Detail",
    "stakeholder management": "Stakeholder Management",
    "stakeholder communication": "Stakeholder Communication",
    "critical thinking": "Critical Thinking",
    "leadership": "Leadership",
    "leadership skills": "Leadership",
    "time management": "Time Management",
    "organizational skills": "Organizational Skills",
    "organisational skills": "Organizational Skills",
    "project management skills": "Project Management",
    "project management": "Project Management",
    "documentation": "Documentation",
    "business acumen": "Business Acumen",
    "adaptability": "Adaptability",
    "interpersonal skills": "Interpersonal Skills",
    "presentation skills": "Presentation Skills",
    "decision making": "Decision Making",
    "decision-making": "Decision Making",
}


# Known professional skills are assigned to the
# non-technical category regardless of model classification.
NON_TECHNICAL_SKILLS = {
    "Communication",
    "Teamwork",
    "Collaboration",
    "Problem Solving",
    "Analytical Thinking",
    "Attention to Detail",
    "Stakeholder Management",
    "Stakeholder Communication",
    "Critical Thinking",
    "Leadership",
    "Time Management",
    "Organizational Skills",
    "Project Management",
    "Documentation",
    "Business Acumen",
    "Adaptability",
    "Interpersonal Skills",
    "Presentation Skills",
    "Decision Making",
}


# Remaining known aliases represent technical skills.
TECHNICAL_SKILLS = (
    set(SKILL_ALIASES.values())
    - NON_TECHNICAL_SKILLS
)


SKILL_CATEGORIES = {
    **{
        skill.casefold(): "technical"
        for skill in TECHNICAL_SKILLS
    },
    **{
        skill.casefold(): "non_technical"
        for skill in NON_TECHNICAL_SKILLS
    },
}


def normalize_skill(
    skill: str,
) -> str:
    """Return a canonical skill name."""

    cleaned = " ".join(skill.strip().split())

    if not cleaned:
        return ""

    canonical = SKILL_ALIASES.get(
        cleaned.casefold()
    )

    if canonical is not None:
        return canonical

    # Improve display consistency without modifying
    # known technology names or existing acronyms.
    if cleaned.islower():
        return cleaned.title()

    return cleaned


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
    """Calculate canonical, deduplicated skill frequencies."""

    valid_ids = {
        posting.id
        for posting in postings
    }

    total = len(valid_ids)

    # Store observations in both categories before
    # determining a consistent global classification.
    technical_votes = defaultdict(set)
    non_technical_votes = defaultdict(set)

    observed_names = defaultdict(set)

    analysed_ids = set()
    postings_with_skills = set()

    for extraction in extractions:

        posting_id = extraction.posting_id

        # Ignore unknown and duplicate extraction records.
        if posting_id not in valid_ids:
            continue

        if posting_id in analysed_ids:
            continue

        analysed_ids.add(posting_id)

        categories = [
            (
                extraction.technical_skills,
                technical_votes,
            ),
            (
                extraction.non_technical_skills,
                non_technical_votes,
            ),
        ]

        for raw_skills, votes in categories:

            for raw_skill in raw_skills:

                skill = normalize_skill(raw_skill)

                if not skill:
                    continue

                key = skill.casefold()

                observed_names[key].add(skill)

                votes[key].add(posting_id)

                postings_with_skills.add(
                    posting_id
                )

    technical_evidence = {}
    non_technical_evidence = {}
    names = {}

    conflicting_categories = 0

    # Resolve each skill into exactly one category.
    for key in sorted(observed_names):

        names[key] = min(
            observed_names[key],
            key=lambda name: (
                name.isupper() and len(name.split()) > 1,
                name,
            ),
        )

        technical_ids = technical_votes.get(
            key,
            set(),
        )

        non_technical_ids = non_technical_votes.get(
            key,
            set(),
        )

        # Union prevents counting the same posting twice.
        combined_ids = (
            technical_ids | non_technical_ids
        )

        if technical_ids and non_technical_ids:

            conflicting_categories += 1

        category = SKILL_CATEGORIES.get(key)

        # Unknown skills use the observed category majority.
        # Ties use technical as a deterministic fallback.
        if category is None:

            if len(technical_ids) >= len(
                non_technical_ids
            ):

                category = "technical"

            else:

                category = "non_technical"

        if category == "technical":

            technical_evidence[key] = combined_ids

        else:

            non_technical_evidence[key] = combined_ids

    analysed_count = len(analysed_ids)

    coverage = (
        round(analysed_count / total * 100, 2)
        if total
        else 0.0
    )

    technical_skills = build_frequencies(
        technical_evidence,
        names,
        analysed_count,
    )

    non_technical_skills = build_frequencies(
        non_technical_evidence,
        names,
        analysed_count,
    )

    limitations = [
        "Skill percentages use successfully analysed "
        "postings as their denominator.",

        "Skill frequencies represent observed job "
        "requirements, not candidate skill availability.",

        "Skill extraction quality depends on the model "
        "and available job description text.",

        "Known skills use canonical names and categories; "
        "unknown skills use the observed category majority.",
    ]

    if conflicting_categories:

        limitations.append(
            f"Resolved {conflicting_categories} "
            f"skills appearing in both technical and "
            f"non-technical extraction categories."
        )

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
