import pytest

from job_analyzer.infrastructure import langextract_adapter
from job_analyzer.infrastructure.langextract_adapter import (
    LangExtractOpenRouterExtractor,
    _apply_text_inferences,
    _job_from_extractions,
    _job_from_payload,
)


def test_job_from_payload_rejects_unknown_fields() -> None:
    payload = {
        "is_job_description": True,
        "title": "Python Developer",
        "company": "Acme Corp",
        "location": {
            "raw": None,
            "street": None,
            "city": "San Francisco",
            "state": "CA",
            "country": "USA",
            "zip": None,
        },
        "skills_required": ["Python"],
        "duration": "6 months",
        "level": "Senior",
        "salary": "$140,000",
        "unexpected": "model drift",
    }

    with pytest.raises(ValueError, match="invalid job extraction JSON"):
        _job_from_payload(payload)


def test_openrouter_extractor_configures_langextract_openai_provider(monkeypatch) -> None:
    captured = {}

    class Result:
        extractions = [
        type(
            "Extraction",
            (),
            {
                "extraction_class": "not_job",
                "attributes": {},
            },
        )()
        ]

    def fake_extract(**kwargs):
        captured.update(kwargs)
        return Result()

    monkeypatch.setattr(langextract_adapter.lx, "extract", fake_extract)

    extractor = LangExtractOpenRouterExtractor(api_key="test-key")
    assert extractor.extract("hello") is None

    config = captured["config"]
    assert config.model_id == "openrouter/free"
    assert config.provider == "OpenAILanguageModel"
    assert config.provider_kwargs["api_key"] == "test-key"
    assert config.provider_kwargs["base_url"] == "https://openrouter.ai/api/v1"


def test_job_from_extractions_maps_attributes_to_schema() -> None:
    extraction = type(
        "Extraction",
        (),
        {
            "extraction_class": "job_description",
            "attributes": {
                "title": "Python Developer",
                "company": "Acme Corp",
                "location_raw": "San Francisco, CA",
                "street": "",
                "city": "San Francisco",
                "state": "CA",
                "country": "USA",
                "zip": "",
                "skills_required": ["Python"],
                "duration": "6 months",
                "level": "Senior",
                "salary": "$140,000",
            },
        },
    )()

    result = _job_from_extractions([extraction])

    assert result is not None
    assert result.title == "Python Developer"
    assert result.location.raw == "San Francisco, CA"
    assert result.location.street is None
    assert result.location.city == "San Francisco"


def test_social_media_manager_attributes_preserve_implied_requirements() -> None:
    extraction = type(
        "Extraction",
        (),
        {
            "extraction_class": "job_description",
            "attributes": {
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
        },
    )()

    result = _job_from_extractions([extraction])

    assert result is not None
    assert result.title == "Social Media Manager"
    assert result.company is None
    assert result.location.raw == "New England, Florida, and beyond"
    assert result.location.state == "Florida"
    assert result.level == "Senior"
    assert result.salary is None
    assert "AI proficiency" in result.skills_required
    assert "team management" in result.skills_required


def test_text_inferences_upgrade_level_from_five_plus_years() -> None:
    extraction = type(
        "Extraction",
        (),
        {
            "extraction_class": "job_description",
            "attributes": {
                "title": "Social Media Manager",
                "level": "Mid-level",
                "skills_required": ["agency experience"],
            },
        },
    )()
    result = _job_from_extractions([extraction])

    assert result is not None
    _apply_text_inferences(
        result,
        "Qualifications. 5+ years in a social media management role.",
    )

    assert result.level == "Senior"


def test_openrouter_extractor_retries_missing_job_extraction(monkeypatch) -> None:
    calls = 0

    class Result:
        def __init__(self, extractions) -> None:
            self.extractions = extractions

    def fake_extract(**kwargs):
        nonlocal calls
        calls += 1
        if calls == 1:
            return Result([])
        return Result([
            type(
                "Extraction",
                (),
                {
                    "extraction_class": "job_description",
                    "attributes": {
                        "title": "Python Developer",
                        "company": "Acme Corp",
                        "skills_required": ["Python"],
                    },
                },
            )()
        ]
        )

    monkeypatch.setattr(langextract_adapter.lx, "extract", fake_extract)

    extractor = LangExtractOpenRouterExtractor(api_key="test-key", max_attempts=2)
    result = extractor.extract("Python Developer role")

    assert calls == 2
    assert result is not None
    assert result.title == "Python Developer"
