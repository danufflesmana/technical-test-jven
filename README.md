# AI Signal Pipeline – Technical Assessment

Automated pipeline to identify early-stage AI builders and angel investors from X (Twitter) data.

## Project Structure

```
ai-pipeline/
├── src/
│   ├── generate_mock_data.py   # Generates synthetic dataset (mock X API)
│   ├── part1_filter.py         # Part 1: Data filtering
│   ├── part2_classify.py       # Part 2: AI classification + scoring
│   └── run_pipeline.py         # Master runner (runs all steps)
├── data/
│   ├── raw_accounts.json       # 400 raw mock accounts
│   ├── raw_accounts.csv
│   ├── filtered_accounts.json  # After Part 1 filters (~268 accounts)
│   └── filtered_accounts.csv
├── output/
│   ├── classified_accounts.json  # Final output with category + score
│   └── classified_accounts.csv
├── writeup.md                  # Part 3: Scaling write-up
├── requirements.txt
└── README.md
```

## Setup

**Python 3.10+ required**

```bash
# 1. Clone or unzip the project
cd ai-pipeline

# 2. (Optional) create a virtual environment
python -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the full pipeline
cd src
python run_pipeline.py
```

## What Each Part Does

### Part 1 – Data Collection & Filtering (`part1_filter.py`)

Reads `raw_accounts.json` (mock X API output) and applies three filters:

| Filter | Rule |
|---|---|
| Active | `last_tweet_at` within last 30 days |
| Reach | `followers_count` < 10,000 |
| AI Signal | Bio or recent tweets contain AI/building keywords |

**Input:** 400 raw accounts → **Output:** ~268 filtered accounts

### Part 2 – AI Qualification Layer (`part2_classify.py`)

Classifies each account into one of five categories and assigns an **Early AI Signal Strength** score (0–100).

**Categories:**
- `early_stage_founder` – Building/shipping AI products, mentions startup/launch/MRR
- `ai_researcher` – PhD, papers, alignment, interpretability, fine-tuning
- `ai_operator` – Consultant/educator/freelancer deploying AI tools
- `angel_investor` – Writing checks, scout, pre-seed/seed investor signals
- `noise` – Low AI signal, general tech or non-AI content

**Scoring formula:**
```
signal_strength = category_keyword_score
               + ai_tech_bonus       (LLM mentions, vector, agents, etc.)
               + recency_bonus       (0–10 pts if tweeted in last 7 days)
               + noise_penalty       (negative: crypto, NFT, CSS, etc.)
capped to [0, 100]
```

**To use OpenAI instead of rule-based scoring**, set your API key and use the `classify_with_llm()` function in `part2_classify.py`:
```python
import os
from openai import OpenAI
client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
result = classify_with_llm(account, client)
```

### Part 3 – Scaling Write-up

See [`writeup.md`](./writeup.md) for the full 1-2 page write-up covering:
- Data ingestion strategy (streaming + batch)
- Deduplication approach (user_id primary key + Redis event dedup)
- Infrastructure choice (SQS → Lambda → PostgreSQL)
- Error handling (fallback scorer, DLQ, Pydantic validation)
- Enrichment ideas (GitHub, embeddings, network graph)

## Output Schema

Each record in `classified_accounts.json` contains:

```json
{
  "id": "user_1000042",
  "username": "alexchen_ai",
  "name": "Alex Chen",
  "bio": "Building an AI agent for customer support. Pre-launch.",
  "followers_count": 834,
  "following_count": 412,
  "tweet_count": 287,
  "account_created_at": "2023-01-15T10:22:00Z",
  "last_tweet_at": "2025-02-17T08:45:00Z",
  "location": "San Francisco, CA",
  "verified": false,
  "recent_tweets": ["Just shipped v0.1..."],
  "profile_url": "https://x.com/alexchen_ai",
  "category": "early_stage_founder",
  "signal_strength": 74,
  "signal_confidence": "high",
  "score_breakdown": {
    "founder_signals": 52,
    "researcher_signals": 0,
    "operator_signals": 0,
    "investor_signals": 0,
    "ai_tech_bonus": 12,
    "recency_bonus": 7,
    "noise_penalty": 0
  }
}
```

## Dependencies

```
# No external packages required for core pipeline
# Optional: for LLM classification
openai>=1.0.0
python-dotenv>=1.0.0
```

## Notes on Mock Data

The dataset is synthetically generated to simulate X API responses. It includes realistic
distributions of followers, activity patterns, bios, and tweet content across all target
categories. The filtering logic removes ~33% of accounts (inactive, high-follower, or
low-signal), matching expected real-world distributions.
