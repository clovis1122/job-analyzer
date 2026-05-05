# Architecture

Job Analyzer is a small Python web application for extracting structured job
information from unstructured job descriptions.

## Direction

- Use `uv` for Python dependency and environment management.
- Keep extraction/domain logic independent of the web framework.
- Treat LangExtract and OpenRouter as infrastructure adapters.
- Validate all model output against an explicit schema before returning JSON.
- Keep normal tests deterministic with fake extraction/model adapters.

## Expected Shape

```text
src/
  job_analyzer/
    domain/
    application/
    infrastructure/
    web/
tests/
docs/
```

The first vertical slice should accept pasted text, classify whether it is a job
description, and return either structured JSON or `"Not a job description"`.
