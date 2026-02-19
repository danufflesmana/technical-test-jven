"""
part2_classify.py  –  Part 2: AI Qualification Layer
======================================================
Classifies each filtered account into a category and assigns an
"Early AI Signal Strength" score (0–100).

Classification categories:
  - early_stage_founder
  - ai_researcher
  - ai_operator
  - angel_investor
  - noise

Scoring logic (0–100) based on weighted keyword signals across:
  - Bio relevance
  - Building/shipping signals
  - Research signals
  - Investor signals
  - Activity recency bonus

NOTE: This implements a transparent, rule-based scoring system.
      To swap in an LLM (e.g. OpenAI), see `classify_with_llm()` below.
"""

import json
import csv
from datetime import datetime, timedelta, timezone
import os

# ── Paths ────────────────────────────────────────────────────────────────────
IN_PATH   = "../data/filtered_accounts.json"
OUT_JSON  = "../output/classified_accounts.json"
OUT_CSV   = "../output/classified_accounts.csv"

# ── Signal keyword banks (weighted) ─────────────────────────────────────────
FOUNDER_SIGNALS = {
    "founder": 15, "co-founder": 15, "cofounder": 15,
    "building in public": 12, "buildinpublic": 12, "build in public": 12,
    "startup": 10, "stealth": 10, "pre-launch": 12, "launching": 8,
    "shipping": 8, "shipped": 8, "series a": 10, "yc": 10, "seed": 7,
    "indie hacker": 10, "solo founder": 12, "beta": 7,
    "mRR": 8, "revenue": 6,
}

RESEARCHER_SIGNALS = {
    "researcher": 15, "phd": 15, "postdoc": 15, "professor": 12,
    "arxiv": 12, "paper": 10, "benchmark": 10, "alignment": 12,
    "interpretability": 12, "rlhf": 12, "fine-tuning": 8, "evals": 10,
    "mechanistic": 12, "emergent": 8, "transformer": 8,
    "academic": 8, "lab": 7, "mit": 10, "stanford": 10, "deepmind": 10,
    "publication": 10, "citation": 8,
}

OPERATOR_SIGNALS = {
    "consultant": 12, "consulting": 12, "freelance": 10, "for hire": 10,
    "educator": 10, "teaching": 8, "guide": 7, "tutorial": 7,
    "integrat": 8, "deploy": 8, "automat": 8, "workflow": 7,
    "rag pipeline": 12, "prompt engineer": 10, "ai tools": 8,
    "no-code": 8, "zapier": 7, "client": 7, "agency": 7,
}

INVESTOR_SIGNALS = {
    "angel investor": 20, "angel": 15, "investing": 12,
    "writing checks": 15, "pitch me": 12, "writing check": 15,
    "vc": 10, "venture": 10, "portfolio": 10, "scout": 12,
    "pre-seed": 10, "seed investor": 12, "backed": 8,
    "bets": 8, "operator-angel": 15, "former cto": 8,
}

AI_TECH_BONUS = {
    "llm": 5, "gpt": 5, "claude": 5, "openai": 5,
    "ai agent": 7, "agents": 5, "vector": 5, "embedding": 5,
    "mlops": 5, "inference": 5, "multimodal": 5,
}

NOISE_INDICATORS = {
    "javascript": -20, "react": -10, "css": -20,
    "nft": -25, "crypto": -25, "blockchain": -20, "web3": -20,
    "ux designer": -15, "ios developer": -15,
    "marketing": -8, "journalist": -15,
}


def get_text(account: dict) -> str:
    text = account.get("bio", "").lower()
    for tweet in account.get("recent_tweets", []):
        text += " " + tweet.lower()
    return text


def score_signals(text: str, signal_dict: dict) -> int:
    return sum(weight for kw, weight in signal_dict.items() if kw in text)


def recency_bonus(account: dict) -> int:
    """Give up to +10 bonus for very recent activity (last 7 days)."""
    try:
        last = datetime.strptime(account["last_tweet_at"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        days_ago = (datetime.now(tz=timezone.utc) - last).days
        if days_ago <= 3:
            return 10
        elif days_ago <= 7:
            return 7
        elif days_ago <= 14:
            return 4
        return 0
    except Exception:
        return 0


def classify_account(account: dict) -> dict:
    text = get_text(account)

    # Score each category
    s_founder    = score_signals(text, FOUNDER_SIGNALS)
    s_researcher = score_signals(text, RESEARCHER_SIGNALS)
    s_operator   = score_signals(text, OPERATOR_SIGNALS)
    s_investor   = score_signals(text, INVESTOR_SIGNALS)
    s_ai_bonus   = score_signals(text, AI_TECH_BONUS)
    s_noise      = score_signals(text, NOISE_INDICATORS)

    scores = {
        "early_stage_founder": s_founder,
        "ai_researcher":       s_researcher,
        "ai_operator":         s_operator,
        "angel_investor":      s_investor,
    }

    # Determine primary category
    best_category = max(scores, key=scores.get)
    best_score = scores[best_category]

    # If no meaningful signal → noise
    if best_score < 8:
        category = "noise"
    else:
        category = best_category

    # ── Early AI Signal Strength (0–100) ─────────────────────────────────────
    # Formula: best_category_score + ai_tech_bonus + recency - noise_penalty
    # Capped at 100, floored at 0
    raw_signal = best_score + s_ai_bonus + recency_bonus(account) + s_noise
    signal_strength = max(0, min(100, raw_signal))

    # Confidence label
    if signal_strength >= 70:
        confidence = "high"
    elif signal_strength >= 40:
        confidence = "medium"
    else:
        confidence = "low"

    return {
        **account,
        "category":              category,
        "signal_strength":       signal_strength,
        "signal_confidence":     confidence,
        "score_breakdown": {
            "founder_signals":    s_founder,
            "researcher_signals": s_researcher,
            "operator_signals":   s_operator,
            "investor_signals":   s_investor,
            "ai_tech_bonus":      s_ai_bonus,
            "recency_bonus":      recency_bonus(account),
            "noise_penalty":      s_noise,
        },
    }


# ── Optional: LLM-based classification (swap-in) ─────────────────────────────
def classify_with_llm(account: dict, client) -> dict:
    """
    Drop-in replacement for classify_account() using OpenAI API.
    
    Usage:
        from openai import OpenAI
        client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        result = classify_with_llm(account, client)
    """
    prompt = f"""You are an AI talent scout analyzing Twitter/X profiles.

Profile:
- Name: {account['name']}
- Bio: {account['bio']}
- Recent tweets: {' | '.join(account.get('recent_tweets', [])[:2])}
- Followers: {account['followers_count']}

Classify this profile into ONE of:
  - early_stage_founder
  - ai_researcher
  - ai_operator
  - angel_investor
  - noise

Also give an "Early AI Signal Strength" score from 0–100.

Respond ONLY in JSON:
{{"category": "...", "signal_strength": 0-100, "reasoning": "one sentence"}}"""

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
        response_format={"type": "json_object"},
    )
    result = json.loads(response.choices[0].message.content)
    return {**account, **result}


# ── Main ─────────────────────────────────────────────────────────────────────
def main():
    with open(IN_PATH) as f:
        accounts = json.load(f)

    classified = [classify_account(acc) for acc in accounts]

    os.makedirs("../output", exist_ok=True)

    # Save JSON
    with open(OUT_JSON, "w") as f:
        json.dump(classified, f, indent=2)

    # Save CSV (flatten nested fields)
    csv_rows = []
    for acc in classified:
        row = {k: v for k, v in acc.items()
               if k not in ("recent_tweets", "score_breakdown")}
        row["recent_tweets"] = " | ".join(acc.get("recent_tweets", []))
        breakdown = acc.get("score_breakdown", {})
        row.update({f"score_{k}": v for k, v in breakdown.items()})
        csv_rows.append(row)

    with open(OUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_rows[0].keys())
        writer.writeheader()
        writer.writerows(csv_rows)

    # Summary report
    from collections import Counter
    cat_counts = Counter(a["category"] for a in classified)
    conf_counts = Counter(a["signal_confidence"] for a in classified)
    avg_score = sum(a["signal_strength"] for a in classified) / len(classified)

    print("=" * 55)
    print("PART 2 – Classification Report")
    print("=" * 55)
    print(f"  Total classified: {len(classified)}")
    print()
    print("  Category breakdown:")
    for cat, count in sorted(cat_counts.items(), key=lambda x: -x[1]):
        print(f"    {cat:<25} : {count}")
    print()
    print("  Signal confidence:")
    for conf in ["high", "medium", "low"]:
        print(f"    {conf:<8} : {conf_counts.get(conf, 0)}")
    print()
    print(f"  Avg signal strength : {avg_score:.1f}/100")
    print("=" * 55)
    print(f"  Output → {OUT_JSON}")
    print(f"  Output → {OUT_CSV}")


if __name__ == "__main__":
    main()
