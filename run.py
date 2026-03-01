from __future__ import annotations

import os

from dotenv import load_dotenv
from flask import Flask, render_template, request

from app.search_service import SearchService

load_dotenv()

app = Flask(__name__)
service = SearchService()


def to_bool(value: str | None) -> bool:
    return value in {"true", "1", "on", "yes"}


@app.route("/", methods=["GET", "POST"])
def index() -> str:
    crawl_message = ""
    error_message = ""
    results = []
    search_query = ""
    crawl_query = "language:python stars:>1000"
    per_page = 30
    max_pages = 2
    include_readme = False

    if request.method == "POST":
        form_action = request.form.get("action", "")
        crawl_query = request.form.get("crawl_query", crawl_query).strip() or crawl_query
        search_query = request.form.get("search_query", "").strip()
        include_readme = to_bool(request.form.get("include_readme"))

        try:
            per_page = max(1, min(100, int(request.form.get("per_page", per_page))))
            max_pages = max(1, min(10, int(request.form.get("max_pages", max_pages))))
        except ValueError:
            error_message = "per_page and max_pages must be numbers."

        if form_action == "crawl" and not error_message:
            if not crawl_query:
                error_message = "Please provide a GitHub repository search query."
            else:
                try:
                    summary = service.crawl(
                        query=crawl_query,
                        per_page=per_page,
                        max_pages=max_pages,
                        include_readme=include_readme,
                    )
                    crawl_message = (
                        f"Crawled and indexed {summary.crawled} repositories "
                        f'for query "{summary.query}".'
                    )
                except Exception as exc:
                    error_message = f"Crawl failed: {exc}"

        if form_action == "search" and not error_message:
            if service.indexed_count == 0:
                error_message = "No index available yet. Crawl repositories first."
            elif not search_query:
                error_message = "Enter a keyword query to search."
            else:
                results = service.search(search_query)

    return render_template(
        "index.html",
        crawl_message=crawl_message,
        error_message=error_message,
        results=results,
        search_query=search_query,
        crawl_query=crawl_query,
        per_page=per_page,
        max_pages=max_pages,
        include_readme=include_readme,
        indexed_count=service.indexed_count,
        github_token_set=bool(os.getenv("GITHUB_TOKEN")),
    )


if __name__ == "__main__":
    app.run(debug=True)
