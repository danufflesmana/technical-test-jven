"""
part1_filter.py  –  Part 1: Data Collection & Filtering
=========================================================
Reads raw_accounts.json, applies filtering rules, and outputs
filtered_accounts.json + filtered_accounts.csv

Filtering criteria (per spec):
  1. Active in last 30 days (last_tweet_at)
  2. Followers < 10,000
  3. Signals of building/shipping AI (keywords in bio + recent tweets)
"""

import json
import csv
from datetime import datetime, timedelta, timezone
import os

# ── Config ──────────────────────────────────────────────────────────────────
RAW_PATH    = "../data/raw_accounts.json"
OUT_JSON    = "../data/filtered_accounts.json"
OUT_CSV     = "../data/filtered_accounts.csv"

MAX_FOLLOWERS   = 10_000
ACTIVE_DAYS     = 30

# Keywords that signal AI building/shipping activity
AI_KEYWORDS = [
    # AI topics
    "llm", "gpt", "claude", "openai", "gemini", "mistral", "llama",
    "ai agent", "ai startup", "ai tool", "ai product", "ai builder",
    "machine learning", "deep learning", "neural", "transformer",
    "fine-tun", "rag", "retrieval", "embedding", "vector",
    "prompt engineer", "mlops", "inference", "model",
    # Building signals
    "building in public", "build in public", "buildinpublic",
    "shipping", "launching", "pre-launch", "side project",
    "indie hacker", "founder", "co-founder", "startup",
    "stealth", "open source", "open-source",
    # Research signals
    "researcher", "phd", "arxiv", "paper", "benchmark", "alignment",
    "interpretability", "rlhf", "reinforcement",
    # Investor signals
    "angel investor", "angel", "investing in", "writing checks",
    "early-stage", "pre-seed", "seed investor",
]

# ── Helpers ─────────────────────────────────────────────────────────────────
def parse_dt(s: str) -> datetime:
    return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def is_active(account: dict) -> bool:
    cutoff = datetime.now(tz=timezone.utc) - timedelta(days=ACTIVE_DAYS)
    return parse_dt(account["last_tweet_at"]) >= cutoff


def is_under_follower_limit(account: dict) -> bool:
    return account["followers_count"] < MAX_FOLLOWERS


def has_ai_signal(account: dict) -> bool:
    """Check bio + recent tweets for AI/building keywords."""
    text = account["bio"].lower()
    for tweet in account.get("recent_tweets", []):
        text += " " + tweet.lower()

    return any(kw in text for kw in AI_KEYWORDS)


def apply_filters(accounts: list) -> tuple[list, dict]:
    stats = {
        "total_raw":        len(accounts),
        "failed_active":    0,
        "failed_followers": 0,
        "failed_ai_signal": 0,
        "passed":           0,
    }

    passed = []
    for acc in accounts:
        if not is_active(acc):
            stats["failed_active"] += 1
            continue
        if not is_under_follower_limit(acc):
            stats["failed_followers"] += 1
            continue
        if not has_ai_signal(acc):
            stats["failed_ai_signal"] += 1
            continue
        passed.append(acc)

    stats["passed"] = len(passed)
    return passed, stats


# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    with open(RAW_PATH) as f:
        raw = json.load(f)

    filtered, stats = apply_filters(raw)

    # Save JSON
    with open(OUT_JSON, "w") as f:
        json.dump(filtered, f, indent=2)

    # Save CSV
    csv_rows = []
    for acc in filtered:
        row = {k: v for k, v in acc.items() if k != "recent_tweets"}
        row["recent_tweets"] = " | ".join(acc.get("recent_tweets", []))
        csv_rows.append(row)

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_rows[0].keys())
        writer.writeheader()
        writer.writerows(csv_rows)

    # Report
    print("=" * 50)
    print("PART 1 – Filtering Report")
    print("=" * 50)
    print(f"  Total raw accounts      : {stats['total_raw']}")
    print(f"  ✗ Inactive (>30 days)   : {stats['failed_active']}")
    print(f"  ✗ Followers ≥ 10k       : {stats['failed_followers']}")
    print(f"  ✗ No AI/build signal    : {stats['failed_ai_signal']}")
    print(f"  ✓ Passed filters        : {stats['passed']}")
    print("=" * 50)
    print(f"  Output → {OUT_JSON}")
    print(f"  Output → {OUT_CSV}")


if __name__ == "__main__":
    main()
