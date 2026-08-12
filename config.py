"""
Central configuration for Hiring Pulse.

Edit this file to change which sectors, subreddits, search terms, and
newsletter feeds the pipeline pulls from. Nothing else in the codebase
needs to change when you retune these lists.
"""

import os

# --- API credentials (set as environment variables, never hardcode) -------
GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")        # optional, raises rate limit from 60/hr to 5000/hr
YOUTUBE_API_KEY = os.environ.get("YOUTUBE_API_KEY")  # required for YouTube collector
REDDIT_CLIENT_ID = os.environ.get("REDDIT_CLIENT_ID")
REDDIT_CLIENT_SECRET = os.environ.get("REDDIT_CLIENT_SECRET")
REDDIT_USER_AGENT = os.environ.get("REDDIT_USER_AGENT", "hiring-pulse/0.1")

# --- Job sector taxonomy ---------------------------------------------------
# Each category has: search keywords (for GitHub/YouTube query building and
# for classifying items that don't come pre-labeled) and a display color
# used only by the dashboard.
CATEGORIES = {
    "Software/Tech": {
        "keywords": ["software engineer", "backend", "frontend", "full stack",
                     "devops", "cloud", "kubernetes", "web development", "SRE"],
        "subreddits": ["cscareerquestions", "webdev", "programming", "ExperiencedDevs"],
        "color": "#5B8DEF",
    },
    "Data/AI": {
        "keywords": ["machine learning", "data scientist", "LLM", "AI engineer",
                     "MLOps", "data engineer", "generative ai", "PyTorch"],
        "subreddits": ["MachineLearning", "datascience", "artificial", "LocalLLaMA"],
        "color": "#9B6BEF",
    },
    "Finance": {
        "keywords": ["fintech", "quant", "financial analyst", "investment banking",
                     "accounting", "risk management"],
        "subreddits": ["FinancialCareers", "fintech", "quant"],
        "color": "#2BB673",
    },
    "Healthcare": {
        "keywords": ["healthcare IT", "clinical", "nursing", "health tech",
                     "biotech", "medical device", "digital health"],
        "subreddits": ["healthIT", "biotech", "nursing"],
        "color": "#EF5B7A",
    },
    "Marketing": {
        "keywords": ["digital marketing", "growth marketing", "SEO", "content strategy",
                     "brand manager", "performance marketing"],
        "subreddits": ["marketing", "digital_marketing", "PPC"],
        "color": "#F5A623",
    },
    "Design": {
        "keywords": ["product design", "UX research", "UI designer", "design systems"],
        "subreddits": ["UXDesign", "userexperience", "web_design"],
        "color": "#4AC4D9",
    },
    "Sales/Ops": {
        "keywords": ["sales development", "account executive", "revenue operations",
                     "customer success", "supply chain"],
        "subreddits": ["sales", "RevOps", "supplychain"],
        "color": "#8B96A5",
    },
}

# --- Newsletter / blog RSS feeds -------------------------------------------
# Replace with the feeds you actually subscribe to. Any standard RSS/Atom
# feed URL works with the newsletter collector.
NEWSLETTER_FEEDS = [
    {"name": "Lenny's Newsletter", "url": "https://www.lennysnewsletter.com/feed"},
    {"name": "Stratechery", "url": "https://stratechery.com/feed/"},
    {"name": "TLDR Tech", "url": "https://tldr.tech/api/rss/tech"},
    {"name": "Import AI", "url": "https://importai.substack.com/feed"},
    {"name": "The Pragmatic Engineer", "url": "https://newsletter.pragmaticengineer.com/feed"},
]

# --- YouTube search topics --------------------------------------------------
YOUTUBE_SEARCH_TERMS = [
    "system design interview 2026",
    "machine learning engineer roadmap",
    "data analyst career path",
    "product design portfolio",
    "fintech interview prep",
]

# --- GitHub topics to scan for trending repos ------------------------------
GITHUB_TOPICS = ["machine-learning", "web-development", "devops", "fintech",
                  "healthtech", "design-systems", "data-engineering"]

DB_PATH = os.path.join(os.path.dirname(__file__), "data", "hiring_pulse.db")
