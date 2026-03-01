from __future__ import annotations

import math

from app.indexer import SearchHit


def rerank(hits: list[SearchHit]) -> list[SearchHit]:
    for hit in hits:
        stars = hit.metadata.get("stars", 0) or 0
        star_boost = math.log10(stars + 1) * 0.15
        match_boost = hit.term_matches * 0.05
        hit.score = hit.score + star_boost + match_boost
    return sorted(hits, key=lambda item: item.score, reverse=True)
