from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from app.github_client import GitHubClient
from app.indexer import InvertedIndex
from app.ranker import rerank


@dataclass
class CrawlSummary:
    query: str
    crawled: int


class SearchService:
    def __init__(self, github_client: GitHubClient | None = None) -> None:
        self._github = github_client or GitHubClient()
        self._index = InvertedIndex()

    def crawl(
        self,
        query: str,
        per_page: int = 30,
        max_pages: int = 2,
        include_readme: bool = False,
    ) -> CrawlSummary:
        repos = self._github.search_repositories(
            query=query,
            per_page=per_page,
            max_pages=max_pages,
            include_readme=include_readme,
        )
        self._index.reset()
        for repo in repos:
            doc_id = repo["id"]
            text_parts = [
                repo.get("name", ""),
                repo.get("full_name", ""),
                repo.get("description", ""),
                repo.get("language", ""),
                " ".join(repo.get("topics", [])),
                repo.get("readme", ""),
            ]
            indexable_text = " ".join(part for part in text_parts if part)
            self._index.add_document(
                doc_id=doc_id,
                content=indexable_text,
                metadata=repo,
            )
        return CrawlSummary(query=query, crawled=self._index.size())

    def search(self, query: str, top_k: int = 20) -> list[dict[str, Any]]:
        hits = self._index.search(query, top_k=top_k)
        ranked = rerank(hits)
        return [
            {
                "score": round(item.score, 4),
                "name": item.metadata.get("full_name"),
                "description": item.metadata.get("description"),
                "url": item.metadata.get("url"),
                "language": item.metadata.get("language"),
                "stars": item.metadata.get("stars"),
                "updated_at": item.metadata.get("updated_at"),
            }
            for item in ranked
        ]

    @property
    def indexed_count(self) -> int:
        return self._index.size()
