"""
Run the full collection pipeline: GitHub -> Reddit -> YouTube -> Newsletters
-> SQLite. Each source is wrapped so one failing source (e.g. missing
YOUTUBE_API_KEY) doesn't stop the others from running.

Usage:
    python main.py                  # run all collectors, write to data/hiring_pulse.db
    python main.py --export         # also export data/dashboard_data.json for the dashboard
"""

import argparse
import sys

from db import init_db, upsert_item, all_items
from collectors import github_collector, reddit_collector, youtube_collector, newsletter_collector


COLLECTORS = [
    ("GitHub", github_collector.fetch_trending),
    ("Reddit", reddit_collector.fetch_top_posts),
    ("YouTube", youtube_collector.fetch_popular_tutorials),
    ("Newsletters", newsletter_collector.fetch_recent_articles),
]


def run():
    init_db()
    total = 0
    for name, fetch_fn in COLLECTORS:
        try:
            items = fetch_fn()
        except Exception as e:
            print(f"[{name}] skipped: {e}", file=sys.stderr)
            continue
        for item in items:
            upsert_item(item)
        total += len(items)
        print(f"[{name}] collected {len(items)} items")
    print(f"Done. {total} items collected this run.")


def export_json(path="data/dashboard_data.json"):
    import json
    items = all_items()
    with open(path, "w") as f:
        json.dump(items, f, indent=2, default=str)
    print(f"Exported {len(items)} items to {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--export", action="store_true", help="also export dashboard_data.json")
    args = parser.parse_args()
    run()
    if args.export:
        export_json()
