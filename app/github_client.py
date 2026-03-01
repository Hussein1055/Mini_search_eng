from __future__ import annotations

import base64
import os
import time
from typing import Any

import requests


class GitHubClient:
    BASE_URL = "https://api.github.com"

    def __init__(self, token: str | None = None) -> None:
        resolved = token or os.getenv("GITHUB_TOKEN")
        self._session = requests.Session()
        self._session.headers.update(
            {
                "Accept": "application/vnd.github+json",
                "X-GitHub-Api-Version": "2022-11-28",
                "User-Agent": "mini-search-engine",
            }
        )
        if resolved:
            self._session.headers["Authorization"] = f"Bearer {resolved}"

    def search_repositories(
        self,
        query: str,
        per_page: int = 30,
        max_pages: int = 2,
        include_readme: bool = False,
    ) -> list[dict[str, Any]]:
        repos: list[dict[str, Any]] = []
        safe_per_page = max(1, min(100, per_page))
        safe_pages = max(1, min(10, max_pages))

        for page in range(1, safe_pages + 1):
            payload = self._request(
                "GET",
                "/search/repositories",
                params={
                    "q": query,
                    "sort": "stars",
                    "order": "desc",
                    "per_page": safe_per_page,
                    "page": page,
                },
            )
            items = payload.get("items", [])
            if not items:
                break

            for item in items:
                repo = {
                    "id": item.get("id"),
                    "full_name": item.get("full_name"),
                    "name": item.get("name"),
                    "description": item.get("description") or "",
                    "url": item.get("html_url"),
                    "language": item.get("language") or "",
                    "stars": item.get("stargazers_count", 0),
                    "topics": item.get("topics", []),
                    "updated_at": item.get("updated_at"),
                }
                if include_readme and repo["full_name"]:
                    repo["readme"] = self.get_readme(repo["full_name"])
                repos.append(repo)
            time.sleep(0.1)

        return repos

    def get_readme(self, full_name: str) -> str:
        try:
            payload = self._request("GET", f"/repos/{full_name}/readme")
            encoded = payload.get("content", "")
            if not encoded:
                return ""
            decoded = base64.b64decode(encoded).decode("utf-8", errors="ignore")
            return decoded[:7000]
        except requests.HTTPError:
            return ""

    def _request(self, method: str, path: str, **kwargs: Any) -> dict[str, Any]:
        response = self._session.request(
            method,
            f"{self.BASE_URL}{path}",
            timeout=20,
            **kwargs,
        )
        response.raise_for_status()
        return response.json()
