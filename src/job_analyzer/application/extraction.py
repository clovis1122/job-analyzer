from typing import Protocol

from job_analyzer.domain.models import JobExtraction


class JobExtractor(Protocol):
    def extract(self, text: str) -> JobExtraction | None:
        """Return extracted job data, or None when text is not a job description."""


class ExtractionService:
    def __init__(self, extractor: JobExtractor) -> None:
        self._extractor = extractor

    def extract(self, description: str) -> JobExtraction | str:
        if not description.strip():
            return "Not a job description"

        if not looks_like_job_description(description):
            return "Not a job description"

        extraction = self._extractor.extract(description)
        if extraction is None:
            return "Not a job description"

        return extraction


def looks_like_job_description(description: str) -> bool:
    normalized = description.lower()
    signals = [
        "benefits",
        "candidate",
        "company",
        "contract",
        "experience",
        "full-time",
        "hiring",
        "job",
        "position",
        "qualifications",
        "required skills",
        "requirements",
        "responsibilities",
        "role",
        "salary",
        "skills",
    ]

    return any(signal in normalized for signal in signals)
