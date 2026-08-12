# Hiring Pulse

Pulls hiring-adjacent activity signals from GitHub, Reddit, YouTube, and
newsletters, scores and categorizes them by job sector, stores everything
in SQLite, and feeds a dashboard.

## Quick start

```bash
pip install -r requirements.txt

# See it working immediately with realistic demo data (no keys needed):
python seed_demo_data.py

# Once you have credentials, run the real pipeline instead:
python main.py --export
```

Either command writes to `data/hiring_pulse.db` and exports
`data/dashboard_data.json`, which is what the dashboard artifact reads from.
Re-paste that JSON into the dashboard file to refresh it with new data (see
"Connecting real data" below).

## Credentials

Set these as environment variables — never hardcode them in `config.py`.

| Source | Variable(s) | Required? | Get it at |
|---|---|---|---|
| GitHub | `GITHUB_TOKEN` | Optional (60 req/hr without it, 5000/hr with it) | https://github.com/settings/tokens |
| Reddit | `REDDIT_CLIENT_ID`, `REDDIT_CLIENT_SECRET` | Optional (falls back to public JSON endpoints, less reliable) | https://www.reddit.com/prefs/apps |
| YouTube | `YOUTUBE_API_KEY` | **Required** — no keyless tier exists | https://console.cloud.google.com/apis/library/youtube.googleapis.com |
| Newsletters | none | No | Add feed URLs to `config.NEWSLETTER_FEEDS` |

```bash
export GITHUB_TOKEN=ghp_...
export YOUTUBE_API_KEY=AIza...
export REDDIT_CLIENT_ID=...
export REDDIT_CLIENT_SECRET=...
```

## Project layout

```
config.py                    # categories, subreddits, feeds, search terms — edit this to retune scope
db.py                        # SQLite schema + upsert/search helpers
scoring.py                   # quality_score() and classify_category()
collectors/
  github_collector.py        # GitHub repo search API
  reddit_collector.py        # Reddit public JSON or OAuth
  youtube_collector.py       # YouTube Data API v3
  newsletter_collector.py    # generic RSS/Atom via feedparser
main.py                      # orchestrates all 4 collectors -> db -> json export
seed_demo_data.py            # generates demo data through the SAME scoring pipeline
data/
  hiring_pulse.db            # SQLite database (created on first run)
  dashboard_data.json        # export the dashboard reads from
```

## How categorization and scoring work

- **Categorization**: keyword match against `config.CATEGORIES`, deliberately
  simple and transparent rather than ML-based — see `scoring.classify_category`.
  Retune by editing the `keywords` lists in `config.py`.
- **Quality score (0-100)**: blends engagement percentile *within the same
  source* (so GitHub stars aren't compared directly to YouTube views),
  recency (exponential decay, 14-day half-life), and a small authority bonus
  for verified orgs / established sources. See `scoring.quality_score`.

## Extending

- **New source**: add a `collectors/whatever_collector.py` that returns a
  list of dicts matching the `items` schema in `db.py`, then add it to the
  `COLLECTORS` list in `main.py`.
- **New category**: add an entry to `config.CATEGORIES` with keywords and
  (if relevant) subreddits.
- **Scheduling**: run `python main.py --export` on a cron job / GitHub
  Action; each run upserts, so re-running is safe.

## Connecting real data to the dashboard

The dashboard artifact currently has the demo dataset embedded directly in
its code as a JS constant (`SEED_DATA`) so it works standalone with no
backend. To use real data:
1. Run `python main.py --export` to produce `data/dashboard_data.json`.
2. Replace the `SEED_DATA` constant in the dashboard file with that JSON.

If you want the dashboard to stay live (auto-refresh from the DB) rather
than re-pasted manually, the natural next step is a small local API
(e.g. Flask) that serves `all_items()` from `db.py` as JSON, and pointing
the dashboard's fetch at `http://localhost:5000/items` — happy to build
that next if useful.
