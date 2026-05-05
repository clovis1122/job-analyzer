import os
import re
from collections.abc import Iterable
from typing import Any

import langextract as lx
from langextract import factory
from pydantic import ValidationError

from job_analyzer.domain.models import JobExtraction


PROMPT = """
Extract one job_description entity when the provided text is a job description.
Use the whole job description as extraction_text. Put structured values in
attributes with these keys: title, company, location_raw, street, city, state, country, zip,
skills_required, duration, level, salary.
Use null or an empty string for unknown scalar values.
Use location_raw for broad, remote, hybrid, regional, or ambiguous location text
that does not fit street/city/state/country/zip.
Use a list of strings for skills_required. Include required tools,
responsibilities, qualifications, required experience, portfolio requirements,
communication expectations, travel requirements, and explicitly required AI
capabilities when they describe candidate requirements.
Infer level from years of experience, title seniority, and management scope when
the job description does not name an explicit level. Examples: 0-2 years is
Entry-level, 3-5 years is Mid-level, 5+ years or people/client leadership is
Senior, and executive ownership is Executive.
If the text is not a job description, return no extractions.
"""


EXAMPLES = [
    lx.data.ExampleData(
        text=(
            "Acme Corp is hiring a Senior Python Developer in San Francisco, "
            "CA for a 6 month contract. Skills: Python, FastAPI, SQL. "
            "Salary is $140,000."
        ),
        extractions=[
            lx.data.Extraction(
                extraction_class="job_description",
                extraction_text=(
                    "Acme Corp is hiring a Senior Python Developer in San Francisco, "
                    "CA for a 6 month contract. Skills: Python, FastAPI, SQL. "
                    "Salary is $140,000."
                ),
                attributes={
                    "title": "Senior Python Developer",
                    "company": "Acme Corp",
                    "location_raw": "San Francisco, CA",
                    "street": "",
                    "city": "San Francisco",
                    "state": "CA",
                    "country": "USA",
                    "zip": "",
                    "skills_required": ["Python", "FastAPI", "SQL"],
                    "duration": "6 months",
                    "level": "Senior",
                    "salary": "$140,000",
                },
            )
        ],
    ),
    lx.data.ExampleData(
        text=(
            "We're on the hunt for a Social Media Manager ready to take the helm "
            "of social media campaigns for multiple high-profile clients based in "
            "New England, Florida, and beyond. Two years of agency experience and "
            "a social media content portfolio are required. Qualifications: 5+ "
            "years in a social media management role, managing channels for "
            "multiple brands, managing internal teams and client communications, "
            "travel and own transportation, social media analytics, strategy, "
            "video editing, Google Sheets, Trello or Notion, and AI proficiency."
        ),
        extractions=[
            lx.data.Extraction(
                extraction_class="job_description",
                extraction_text=(
                    "We're on the hunt for a Social Media Manager ready to take the helm "
                    "of social media campaigns for multiple high-profile clients based in "
                    "New England, Florida, and beyond. Two years of agency experience and "
                    "a social media content portfolio are required. Qualifications: 5+ "
                    "years in a social media management role, managing channels for "
                    "multiple brands, managing internal teams and client communications, "
                    "travel and own transportation, social media analytics, strategy, "
                    "video editing, Google Sheets, Trello or Notion, and AI proficiency."
                ),
                attributes={
                    "title": "Social Media Manager",
                    "company": "",
                    "location_raw": "New England, Florida, and beyond",
                    "street": "",
                    "city": "",
                    "state": "Florida",
                    "country": "USA",
                    "zip": "",
                    "skills_required": [
                        "social media campaign management",
                        "content creation",
                        "short-form video production",
                        "agency experience",
                        "social media content portfolio",
                        "multi-account social media management",
                        "team management",
                        "client communication",
                        "travel and own transportation",
                        "social media analytics",
                        "social media strategy",
                        "video editing",
                        "Google Sheets",
                        "Trello or Notion",
                        "AI proficiency",
                    ],
                    "duration": "",
                    "level": "Senior",
                    "salary": "",
                },
            )
        ],
    ),
]


class LangExtractOpenRouterExtractor:
    def __init__(
        self,
        *,
        api_key: str | None = None,
        model_id: str = "openrouter/free",
        base_url: str = "https://openrouter.ai/api/v1",
        max_attempts: int = 3,
    ) -> None:
        self._api_key = api_key or os.environ.get("OPENROUTER_API_KEY")
        self._model_id = model_id
        self._base_url = base_url
        self._max_attempts = max_attempts

    def extract(self, text: str) -> JobExtraction | None:
        if self._api_key is None:
            raise RuntimeError("OPENROUTER_API_KEY is required for live extraction")

        last_error: Exception | None = None
        for _ in range(self._max_attempts):
            try:
                result = self._extract_once(text)
                job = _job_from_extractions(result.extractions)
                if job is not None:
                    _apply_text_inferences(job, text)
                    return job
            except ValueError as exc:
                last_error = exc

        if last_error is not None:
            raise ValueError(
                "LangExtract did not return valid job extraction JSON"
            ) from last_error

        return None

    def _extract_once(self, text: str) -> Any:
        return lx.extract(
            text_or_documents=text,
            prompt_description=PROMPT,
            examples=EXAMPLES,
            config=factory.ModelConfig(
                model_id=self._model_id,
                provider="OpenAILanguageModel",
                provider_kwargs={
                    "api_key": self._api_key,
                    "base_url": self._base_url,
                    "format_type": lx.data.FormatType.JSON,
                    "temperature": 0.0,
                },
            ),
            fence_output=False,
            use_schema_constraints=False,
            show_progress=False,
        )


def _job_from_payload(payload: dict[str, Any]) -> JobExtraction:
    try:
        return JobExtraction.model_validate(payload)
    except ValidationError as exc:
        raise ValueError("LangExtract returned invalid job extraction JSON") from exc


def _job_from_extractions(extractions: Iterable[Any]) -> JobExtraction | None:
    for extraction in extractions:
        if getattr(extraction, "extraction_class", "") != "job_description":
            continue

        attributes = getattr(extraction, "attributes", None)
        if not isinstance(attributes, dict):
            continue

        return _job_from_payload(
            {
                "title": _empty_to_none(attributes.get("title")),
                "company": _empty_to_none(attributes.get("company")),
                "location": {
                    "raw": _empty_to_none(attributes.get("location_raw")),
                    "street": _empty_to_none(attributes.get("street")),
                    "city": _empty_to_none(attributes.get("city")),
                    "state": _empty_to_none(attributes.get("state")),
                    "country": _empty_to_none(attributes.get("country")),
                    "zip": _empty_to_none(attributes.get("zip")),
                },
                "skills_required": attributes.get("skills_required") or [],
                "duration": _empty_to_none(attributes.get("duration")),
                "level": _empty_to_none(attributes.get("level")),
                "salary": _empty_to_none(attributes.get("salary")),
            }
        )

    return None


def _empty_to_none(value: Any) -> Any:
    if value == "":
        return None
    return value


def _apply_text_inferences(job: JobExtraction, text: str) -> None:
    if _requires_senior_experience(text):
        job.level = "Senior"


def _requires_senior_experience(text: str) -> bool:
    normalized = text.lower()
    if re.search(r"\b(?:5|five)\s*\+?\s+years?\b", normalized):
        return True
    return bool(re.search(r"\b(?:6|six|7|seven|8|eight|9|nine|10|ten)\s+years?\b", normalized))
