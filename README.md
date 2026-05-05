# Job Analyzer

Job Analyzer extracts structured fields from job descriptions.

## App

- Python web app managed with `uv`
- Textbox UI for pasting a job description
- API endpoint backed by `google/langextract`
- OpenRouter free model support through `openrouter/free`
- JSON output for title, company, location, skills, duration, level, and salary
- `"Not a job description"` for unrelated input

## Run

```bash
uv sync
export OPENROUTER_API_KEY="..."
uv run uvicorn job_analyzer.web.app:app --reload
```

Open <http://127.0.0.1:8000>.

## Test

```bash
uv run pytest
```
