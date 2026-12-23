# PaperScope AI

PaperScope is a Python web application for reading research papers. It extracts text from PDFs and uses the OpenAI API to summarize papers and answer questions with page references.

## Features

- PDF text extraction
- Summaries covering objectives, methodology, findings, limitations and conclusions
- Questions and answers based on the uploaded paper
- Custom browser dashboard

## Setup

After the source files are uploaded, install the dependencies and start the application:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Before starting, replace the placeholder in your local `api_key.txt` with an OpenAI API key. Open http://127.0.0.1:8501 in your browser.

Never commit your real API key. The tracked file is a placeholder only. API usage requires available credits and is billed separately from ChatGPT.

## Packages

- `pypdf`: extracts text from PDF pages.
- `certifi`: supplies trusted SSL certificates for API requests.
- Python standard library: serves the dashboard and handles HTTP requests and JSON.

## Tests

The `tests/` directory is reserved for project tests.

## Development

Inspired by ShivanshGupta1/ResearchPaperAnalyzer. PaperScope was developed with AI assistance as a separate implementation.

Source files and tests are pending upload.
