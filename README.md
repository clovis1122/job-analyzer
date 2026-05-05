# Job Analyzer

Job Analyzer extracts structured fields from job descriptions.

This repository is initialized from the `lightstrikelabs/repo-analyzer-green`
agent and process baseline. The copied baseline gives us shared agent conventions, skills,
commit-message checks, and development workflow documentation before the Python
web application is added.

## Planned App

- Python web app managed with `uv`
- Textbox UI for pasting a job description
- API endpoint that uses `google/langextract`
- OpenRouter free model support through `openrouter/free`
- JSON output for title, company, location, skills, duration, level, and salary
- `"Not a job description"` for unrelated input
