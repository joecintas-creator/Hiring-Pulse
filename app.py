"""
Tiny local API so the dashboard can read live data straight from the
database instead of a manually re-pasted JSON export.

Run it, then open the dashboard artifact — it auto-detects
http://localhost:5000 and switches from demo data to live data.

    python app.py

Endpoints:
    GET  /health          -> {"status": "ok", "items": <count>}
    GET  /items            -> full item list (same shape as dashboard_data.json)
    POST /collect           -> triggers a fresh pull from all 4 sources, then returns /items
                               (slow-ish; only wire a button to this if you're okay waiting
                               on network calls to GitHub/Reddit/YouTube/RSS)

CORS is wide open (Access-Control-Allow-Origin: *) because the dashboard
runs in a browser tab on a different origin than localhost. That's fine
for a tool that only ever binds to 127.0.0.1 on your own machine — do not
deploy this app.py as-is to a public server.
"""

import json
from flask import Flask, jsonify

from db import init_db, all_items

app = Flask(__name__)


@app.after_request
def add_cors_headers(response):
    response.headers["Access-Control-Allow-Origin"] = "*"
    response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    response.headers["Access-Control-Allow-Headers"] = "Content-Type"
    return response


def _serialize(items):
    out = []
    for item in items:
        tags = item.get("tags")
        if isinstance(tags, str):
            try:
                tags = json.loads(tags)
            except (json.JSONDecodeError, TypeError):
                tags = []
        out.append({
            "id": item["id"], "source": item["source"], "category": item["category"],
            "title": item["title"], "description": item["description"] or "",
            "url": item["url"], "author": item["author"],
            "metric_value": item["metric_value"], "metric_label": item["metric_label"],
            "quality_score": item["quality_score"], "published_at": item["published_at"],
            "tags": tags or [],
        })
    return out


@app.route("/health")
def health():
    items = all_items()
    return jsonify({"status": "ok", "items": len(items)})


@app.route("/items")
def items():
    return jsonify(_serialize(all_items()))


@app.route("/collect", methods=["POST"])
def collect():
    """Runs the real collectors (GitHub/Reddit/YouTube/newsletters). Requires
    network access and, for YouTube, YOUTUBE_API_KEY to be set. Sources that
    fail (e.g. missing credentials) are skipped rather than failing the request."""
    import main as pipeline  # imported lazily: collectors pull in deps (e.g. feedparser)
    pipeline.run()           # that /items and /health shouldn't require just to serve data
    return jsonify(_serialize(all_items()))


if __name__ == "__main__":
    init_db()
    print("Hiring Pulse API running at http://localhost:5000")
    print("  GET  /items    -> live data for the dashboard")
    print("  POST /collect  -> re-run all collectors, then return fresh data")
    app.run(host="127.0.0.1", port=5000, debug=False)
