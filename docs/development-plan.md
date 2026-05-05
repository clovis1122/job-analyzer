# Development Plan

## Initial Slice

Build a `uv`-managed Python web app that:

- Renders a page with a textbox for a job description.
- Submits text to an API endpoint.
- Uses `google/langextract` through an adapter.
- Calls OpenRouter with the `openrouter/free` model option.
- Returns JSON containing title, company, location, required skills, duration,
  level, and salary.
- Returns `"Not a job description"` for unrelated input.

## Quality Bar

- Add schema validation around model output.
- Keep provider calls behind an interface so tests can use fakes.
- Include at least one positive extraction fixture and one non-job fixture.
- Do not store API keys in browser state or committed files.
