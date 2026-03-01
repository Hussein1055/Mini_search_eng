# Mini Search Engine for GitHub Repositories

Small Python project that crawls GitHub repositories via the GitHub API, builds an inverted index, and provides keyword search with simple ranking through a lightweight web UI.

## Features

- Crawl repositories from GitHub Search API
- Build an in-memory inverted index
- Search by keyword
- Rank with BM25-style relevance + star/match boosts
- Minimal Flask web interface

## Stack

- Python 3.10+
- Flask
- Requests

## Setup

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

Optional: add a GitHub token to raise rate limits.

```bash
copy .env.example .env
```

Then set `GITHUB_TOKEN` in `.env`.

## Run

```bash
python run.py
```

Open `http://127.0.0.1:5000`.

## Usage

1. Enter a GitHub repository query (example: `language:python stars:>1000`).
2. Click **Crawl and Build Index**.
3. Enter keyword query and click **Search**.

## Notes

- Index is in-memory and resets each time you crawl or restart the app.
- If `GITHUB_TOKEN` is missing, GitHub rate limits are lower.
