from __future__ import annotations

import math
import re
from collections import Counter, defaultdict
from dataclasses import dataclass
from typing import Any


TOKEN_PATTERN = re.compile(r"[a-zA-Z0-9_]+")


@dataclass
class SearchHit:
    repo_id: int
    score: float
    term_matches: int
    metadata: dict[str, Any]


class InvertedIndex:
    def __init__(self) -> None:
        self._postings: dict[str, dict[int, int]] = defaultdict(dict)
        self._doc_lengths: dict[int, int] = {}
        self._documents: dict[int, dict[str, Any]] = {}

    @staticmethod
    def tokenize(text: str) -> list[str]:
        return [m.group(0).lower() for m in TOKEN_PATTERN.finditer(text)]

    def reset(self) -> None:
        self._postings.clear()
        self._doc_lengths.clear()
        self._documents.clear()

    def add_document(self, doc_id: int, content: str, metadata: dict[str, Any]) -> None:
        terms = self.tokenize(content)
        if not terms:
            return
        freq = Counter(terms)
        for term, count in freq.items():
            self._postings[term][doc_id] = count
        self._doc_lengths[doc_id] = len(terms)
        self._documents[doc_id] = metadata

    def size(self) -> int:
        return len(self._documents)

    def search(self, query: str, top_k: int = 20) -> list[SearchHit]:
        query_terms = self.tokenize(query)
        if not query_terms:
            return []

        n_docs = len(self._documents)
        if n_docs == 0:
            return []

        avg_doc_len = sum(self._doc_lengths.values()) / n_docs
        scores: dict[int, float] = defaultdict(float)
        term_hits: dict[int, set[str]] = defaultdict(set)

        k1 = 1.2
        b = 0.75

        for term in query_terms:
            postings = self._postings.get(term)
            if not postings:
                continue
            df = len(postings)
            idf = math.log(1.0 + (n_docs - df + 0.5) / (df + 0.5))
            for doc_id, tf in postings.items():
                doc_len = self._doc_lengths[doc_id]
                norm = tf * (k1 + 1) / (tf + k1 * (1 - b + b * (doc_len / avg_doc_len)))
                scores[doc_id] += idf * norm
                term_hits[doc_id].add(term)

        hits = [
            SearchHit(
                repo_id=doc_id,
                score=score,
                term_matches=len(term_hits[doc_id]),
                metadata=self._documents[doc_id],
            )
            for doc_id, score in scores.items()
        ]
        hits.sort(key=lambda hit: hit.score, reverse=True)
        return hits[:top_k]
