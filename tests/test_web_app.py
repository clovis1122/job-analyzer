from starlette.testclient import TestClient

from job_analyzer.application.extraction import ExtractionService
from job_analyzer.domain.models import JobExtraction, Location
from job_analyzer.web.app import create_app


class FakeExtractor:
    calls = 0

    def extract(self, text: str) -> JobExtraction | None:
        self.calls += 1
        if "python developer" not in text.lower():
            return None

        return JobExtraction(
            title="Python Developer",
            company="Acme Corp",
            location=Location(
                raw="123 Market St, San Francisco, CA 94105, USA",
                street="123 Market St",
                city="San Francisco",
                state="CA",
                country="USA",
                zip="94105",
            ),
            skills_required=["Python", "FastAPI", "SQL"],
            duration="6 months",
            level="Senior",
            salary="$140,000",
        )


def test_extract_job_description_returns_structured_json() -> None:
    app = create_app(ExtractionService(FakeExtractor()))
    client = TestClient(app)

    response = client.post(
        "/api/extract",
        json={"description": "Senior Python Developer role at Acme Corp."},
    )

    assert response.status_code == 200
    assert response.json() == {
        "result": {
            "title": "Python Developer",
            "company": "Acme Corp",
            "location": {
                "raw": "123 Market St, San Francisco, CA 94105, USA",
                "street": "123 Market St",
                "city": "San Francisco",
                "state": "CA",
                "country": "USA",
                "zip": "94105",
            },
            "skills_required": ["Python", "FastAPI", "SQL"],
            "duration": "6 months",
            "level": "Senior",
            "salary": "$140,000",
        }
    }


def test_extract_non_job_description_returns_message() -> None:
    extractor = FakeExtractor()
    app = create_app(ExtractionService(extractor))
    client = TestClient(app)

    response = client.post(
        "/api/extract",
        json={"description": "This is a banana bread recipe."},
    )

    assert response.status_code == 200
    assert response.json() == {"result": "Not a job description"}
    assert extractor.calls == 0


def test_home_page_renders_job_description_form() -> None:
    app = create_app(ExtractionService(FakeExtractor()))
    client = TestClient(app)

    response = client.get("/")

    assert response.status_code == 200
    assert 'textarea name="description"' in response.text
    assert 'form id="job-form"' in response.text
