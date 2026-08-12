"""
Quality scoring and category classification.

Quality score (0-100) blends three signals so that a niche-but-excellent
item isn't drowned out by raw popularity:

  1. Engagement percentile — how this item's metric (stars/upvotes/views)
     ranks against other items from the SAME source, since raw counts
     aren't comparable across GitHub stars vs. Reddit upvotes vs. YouTube views.
  2. Recency — newer signals score higher; hiring trends move fast and a
     six-month-old "trending" repo is a different kind of signal than a
     six-day-old one.
  3. Source authority — a light multiplier for markers of credibility
     (verified org account, high-karma subreddit, established newsletter).

Category classification is a simple keyword match against config.CATEGORIES.
It's intentionally simple/transparent rather than ML-based so you can see
exactly why something landed in a bucket and retune keywords easily.
"""

import math
from datetime import datetime, timezone

from config import CATEGORIES


def classify_category(text: str) -> str:
    """Keyword match against title+description. Falls back to 'Software/Tech'
    since that's the largest catch-all bucket for this domain."""
    text_lower = text.lower()
    scores = {}
    for category, cfg in CATEGORIES.items():
        hits = sum(1 for kw in cfg["keywords"] if kw.lower() in text_lower)
        if hits:
            scores[category] = hits
    if not scores:
        return "Software/Tech"
    return max(scores, key=scores.get)


def _recency_score(published_at: str, half_life_days: float = 14.0) -> float:
    """Exponential decay: an item loses half its recency score every
    half_life_days. Returns 0-1."""
    try:
        published = datetime.fromisoformat(published_at.replace("Z", "+00:00"))
    except (ValueError, AttributeError):
        return 0.3
    age_days = (datetime.now(timezone.utc) - published).total_seconds() / 86400
    return math.pow(0.5, max(age_days, 0) / half_life_days)


def _percentile(value: int, all_values: list) -> float:
    """Where value ranks among all_values, 0-1."""
    if not all_values:
        return 0.5
    below = sum(1 for v in all_values if v <= value)
    return below / len(all_values)


def quality_score(item_metric: int, source_metric_pool: list, published_at: str,
                   authority_bonus: float = 0.0) -> float:
    """
    item_metric: this item's raw metric (stars, upvotes, views...)
    source_metric_pool: all metrics from the same source, for percentile ranking
    published_at: ISO timestamp
    authority_bonus: 0-0.15, added for verified/high-credibility sources
    """
    engagement = _percentile(item_metric, source_metric_pool)   # 0-1
    recency = _recency_score(published_at)                       # 0-1
    raw = 0.55 * engagement + 0.30 * recency + 0.15 * min(authority_bonus + 0.5, 1.0)
    return round(min(raw, 1.0) * 100, 1)
