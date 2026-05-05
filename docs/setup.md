# Setup

This repository uses Python with `uv`.

Install dependencies:

```bash
uv sync
```

Run tests:

```bash
uv run pytest
```

Run the web app:

```bash
export OPENROUTER_API_KEY="..."
uv run uvicorn job_analyzer.web.app:app --reload
```

The app listens on <http://127.0.0.1:8000> by default.
