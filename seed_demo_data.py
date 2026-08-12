"""
Generates realistic demo data for all four sources and runs it through the
SAME classify_category / quality_score functions the real collectors use,
then writes to the DB and exports dashboard_data.json.

This exists so you can see the whole system (schema, scoring, dashboard)
working before wiring up real API keys. Swap this for `python main.py`
once you have credentials -- nothing downstream changes.
"""

import hashlib
import json
import random
from datetime import datetime, timedelta, timezone

from db import init_db, upsert_item, all_items
from scoring import classify_category, quality_score

random.seed(7)

TITLE_TEMPLATES = {
    "Software/Tech": [
        "distributed-cache-{n}", "go-microservices-starter", "react-server-components-demo",
        "k8s-cost-optimizer", "How I passed 6 backend interviews in 2026",
        "Is the SRE job market actually recovering?", "Full Stack Roadmap 2026 (Complete Guide)",
        "Live coding a rate limiter from scratch",
    ],
    "Data/AI": [
        "rag-pipeline-toolkit", "llm-eval-harness", "mlops-terraform-modules",
        "Landed an MLE role with zero PhD - AMA", "Is Data Science oversaturated in 2026?",
        "Building a RAG system end to end (full course)", "AI Engineer vs ML Engineer: what companies actually want",
    ],
    "Finance": [
        "quant-backtest-engine", "options-pricing-lib", "How fintech hiring changed this year",
        "Breaking into quant with a non-finance degree", "Financial Analyst Interview: full mock",
        "risk-model-sandbox",
    ],
    "Healthcare": [
        "fhir-interop-toolkit", "clinical-nlp-pipeline", "Health tech PM roles are exploding right now",
        "Digital Health Interview Prep 2026", "biotech-data-pipeline",
        "Nurse informaticist career switch story",
    ],
    "Marketing": [
        "seo-audit-automation", "Growth marketing roles in 2026: what's changing",
        "How I got a marketing job with zero experience", "content-calendar-generator",
        "Performance Marketing Manager: real interview questions",
    ],
    "Design": [
        "design-tokens-starter", "Building a design system from scratch (full walkthrough)",
        "Is product design hiring finally picking up?", "figma-to-code-pipeline",
        "UX Researcher career path explained",
    ],
    "Sales/Ops": [
        "revops-dashboard-template", "SDR to AE in 12 months: what actually worked",
        "RevOps roles are the hottest thing in ops hiring", "supply-chain-optimizer",
        "Customer Success interview loop breakdown",
    ],
}

GITHUB_OWNERS = ["vercel", "hashicorp", "open-source-labs", "linkedin", "stripe-community",
                  "acme-oss", "dev-collective", "buildwith-ai"]
REDDIT_SUBS = {"Software/Tech": "cscareerquestions", "Data/AI": "MachineLearning",
               "Finance": "FinancialCareers", "Healthcare": "healthIT",
               "Marketing": "marketing", "Design": "UXDesign", "Sales/Ops": "sales"}
YT_CHANNELS = ["Tech With Tim", "CareerFoundry", "NeetCode", "AI Jason", "Exponent",
               "The Design Podcast", "DataCareerJumpstart"]
NEWSLETTERS = ["The Pragmatic Engineer", "Lenny's Newsletter", "Import AI", "TLDR Tech",
               "Stratechery", "Career Pivot Weekly"]


def _rand_time(days_back_max=45):
    delta = timedelta(days=random.uniform(0, days_back_max),
                       hours=random.uniform(0, 24))
    return (datetime.now(timezone.utc) - delta).isoformat()


def _make_item(source, category, title_base, metric, published, author, url_suffix, metric_label,
                pool, authority_bonus=0.0):
    text = f"{title_base} {category}"
    item_id = f"{source}_" + hashlib.sha256(f"{source}{title_base}{author}".encode()).hexdigest()[:16]
    return {
        "id": item_id,
        "source": source,
        "category": category,
        "title": title_base,
        "description": f"Demo {source} item related to {category} hiring signals.",
        "url": f"https://example.com/{source}/{url_suffix}",
        "author": author,
        "metric_value": metric,
        "metric_label": metric_label,
        "quality_score": quality_score(metric, pool, published, authority_bonus),
        "published_at": published,
        "collected_at": datetime.now(timezone.utc).isoformat(),
        "tags": [category.lower().replace("/", "-")],
        "raw_metadata": None,
    }


def generate():
    init_db()
    all_new_items = []

    # ---- GitHub ----
    metrics = [random.randint(40, 18000) for _ in range(60)]
    i = 0
    for category, titles in TITLE_TEMPLATES.items():
        for t in titles:
            if not t[0].islower() or " " in t:
                continue  # skip the human-readable ones, those are for reddit/youtube
            m = metrics[i % len(metrics)]
            i += 1
            all_new_items.append(_make_item(
                "github", category, t.replace("{n}", str(random.randint(1, 9))), m,
                _rand_time(60), random.choice(GITHUB_OWNERS), t, "stars", metrics,
                authority_bonus=0.1 if random.random() > 0.6 else 0.0,
            ))

    # ---- Reddit ----
    metrics = [random.randint(20, 9500) for _ in range(60)]
    i = 0
    for category, titles in TITLE_TEMPLATES.items():
        for t in titles:
            if t[0].islower() and " " not in t:
                continue
            m = metrics[i % len(metrics)]
            i += 1
            all_new_items.append(_make_item(
                "reddit", category, t, m, _rand_time(21),
                f"r/{REDDIT_SUBS[category]}", t.replace(" ", "-")[:30], "upvotes", metrics,
            ))

    # ---- YouTube ----
    metrics = [random.randint(500, 2_400_000) for _ in range(50)]
    i = 0
    yt_titles = [
        "System Design Interview Full Course 2026", "Machine Learning Engineer Roadmap",
        "Data Analyst Career Path Explained", "Product Design Portfolio Review",
        "Fintech Interview Prep: Real Questions", "Breaking Into Health Tech in 2026",
        "SEO Career Path: Complete Guide", "RevOps Explained in 10 Minutes",
        "Cracking the ML Interview", "UX Researcher Day in the Life",
        "Cloud Engineer Roadmap 2026", "How to become a Quant Analyst",
    ]
    for t in yt_titles:
        category = classify_category(t)
        m = metrics[i % len(metrics)]
        i += 1
        all_new_items.append(_make_item(
            "youtube", category, t, m, _rand_time(90),
            random.choice(YT_CHANNELS), t.replace(" ", "-")[:30], "views", metrics,
        ))

    # ---- Newsletters ----
    pseudo_metrics = list(range(40))
    nl_titles = [
        "Why hiring for AI roles looks different in 2026", "The quiet comeback of backend-heavy roles",
        "What 200 job postings taught us about design hiring", "Fintech's hiring freeze is thawing",
        "Healthcare IT is the sleeper category this year", "Marketing headcount is shifting to lifecycle roles",
        "RevOps: the fastest-growing job title nobody explains well",
        "Inside the new grad software hiring slump", "Data engineering roles are quietly booming",
        "The AI engineer title is eating the ML engineer title",
    ]
    for idx, t in enumerate(nl_titles):
        category = classify_category(t)
        m = 40 - idx
        all_new_items.append(_make_item(
            "newsletter", category, t, m, _rand_time(30),
            random.choice(NEWSLETTERS), t.replace(" ", "-")[:30], "recency_rank",
            pseudo_metrics, authority_bonus=0.1,
        ))

    for item in all_new_items:
        upsert_item(item)

    print(f"Seeded {len(all_new_items)} demo items across {len(TITLE_TEMPLATES)} categories.")
    return all_items()


if __name__ == "__main__":
    items = generate()
    with open("data/dashboard_data.json", "w") as f:
        json.dump(items, f, indent=2, default=str)
    print(f"Exported {len(items)} items to data/dashboard_data.json")
