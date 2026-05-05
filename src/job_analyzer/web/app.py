from typing import Annotated

import uvicorn
from fastapi import Depends, FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

from job_analyzer.application.extraction import ExtractionService
from job_analyzer.domain.models import JobExtraction
from job_analyzer.infrastructure.langextract_adapter import LangExtractOpenRouterExtractor


class ExtractionRequest(BaseModel):
    description: str = Field(min_length=1)


class ExtractionResponse(BaseModel):
    result: JobExtraction | str


def create_default_service() -> ExtractionService:
    return ExtractionService(LangExtractOpenRouterExtractor())


def create_app(extraction_service: ExtractionService | None = None) -> FastAPI:
    app = FastAPI(title="Job Analyzer")
    service = extraction_service or create_default_service()

    def get_service() -> ExtractionService:
        return service

    @app.get("/", response_class=HTMLResponse)
    def home() -> str:
        return """
        <!doctype html>
        <html lang="en">
          <head>
            <meta charset="utf-8">
            <meta name="viewport" content="width=device-width, initial-scale=1">
            <title>Job Analyzer</title>
            <style>
              body {
                font-family: Arial, sans-serif;
                margin: 0;
                background: #f6f7f9;
                color: #181c20;
              }
              main {
                max-width: 860px;
                margin: 48px auto;
                padding: 0 24px;
              }
              textarea {
                box-sizing: border-box;
                width: 100%;
                min-height: 260px;
                padding: 14px;
                border: 1px solid #b9c0c8;
                border-radius: 6px;
                font: inherit;
              }
              button {
                margin-top: 12px;
                padding: 10px 16px;
                border: 0;
                border-radius: 6px;
                background: #1652f0;
                color: white;
                font: inherit;
                cursor: pointer;
              }
              pre {
                margin-top: 20px;
                padding: 16px;
                border-radius: 6px;
                background: #ffffff;
                border: 1px solid #d8dde3;
                white-space: pre-wrap;
              }
            </style>
          </head>
          <body>
            <main>
              <h1>Job Analyzer</h1>
              <form id="job-form">
                <textarea name="description" aria-label="Job description"></textarea>
                <button type="submit">Extract JSON</button>
              </form>
              <pre id="result" aria-live="polite"></pre>
            </main>
            <script>
              const form = document.querySelector("#job-form");
              const result = document.querySelector("#result");
              form.addEventListener("submit", async (event) => {
                event.preventDefault();
                result.textContent = "Extracting...";
                const description = new FormData(form).get("description");
                const response = await fetch("/api/extract", {
                  method: "POST",
                  headers: {"Content-Type": "application/json"},
                  body: JSON.stringify({description})
                });
                const data = await response.json();
                result.textContent = JSON.stringify(data.result, null, 2);
              });
            </script>
          </body>
        </html>
        """

    @app.post("/api/extract")
    def extract(
        request: ExtractionRequest,
        current_service: Annotated[ExtractionService, Depends(get_service)],
    ) -> ExtractionResponse:
        return ExtractionResponse(result=current_service.extract(request.description))

    return app


app = create_app()


def main() -> None:
    uvicorn.run("job_analyzer.web.app:app", host="127.0.0.1", port=8000, reload=True)
