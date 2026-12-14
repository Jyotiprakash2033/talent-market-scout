
import re

from src.schemas import JobPosting


def normalize_text(value: str | None) -> str:
    """Normalize text for duplicate comparison."""

    value = (value or "").casefold()

    return re.sub(r"\W+", " ", value).strip()


def deduplicate_postings(
    postings: list[JobPosting],
) -> list[JobPosting]:
    """Remove duplicate postings using IDs and fingerprints."""

    seen_ids = set()
    seen_fingerprints = set()
    unique = []

    for posting in postings:

        identifier = (posting.source, posting.id)

        fingerprint = (
            normalize_text(posting.title),
            normalize_text(posting.company),
            normalize_text(posting.location),
            normalize_text(posting.description),
        )

        use_fingerprint = all(fingerprint)

        if identifier in seen_ids:
            continue

        if (
            use_fingerprint
            and fingerprint in seen_fingerprints
        ):
            continue

        seen_ids.add(identifier)

        if use_fingerprint:
            seen_fingerprints.add(fingerprint)

        unique.append(posting)

    return unique
