"""
generate_mock_data.py
Generates a synthetic dataset of 400 Twitter/X accounts related to AI topics.
Simulates what would be returned from X API search for AI-related accounts.
"""

import json
import csv
import random
from datetime import datetime, timedelta
import os

random.seed(42)

# ── Realistic AI builder personas ──────────────────────────────────────────────
BIOS = [
    # Early-stage founder
    "Building an AI agent that automates customer support. Pre-launch. DMs open.",
    "Co-founder @stealth_ai | LLM-powered devtools | building in public 🚀",
    "Dropped out to build AI infra. Series A coming. Follow my journey.",
    "Solo founder. Building AI writing assistant. 2 months in, 50 beta users.",
    "Ex-Google. Now building AI-native CRM. Open to angels.",
    "Turning GPT-4 into a full-stack dev. Documenting the process.",
    "AI startup founder | agents + automation | $0 → $10k MRR soon",
    "Founder of an LLM tool for legal docs. Stealth mode. Lawyers DM me.",
    "Building agentic workflow for B2B sales. YC S24 hopeful.",
    "Serial builder. Latest: AI code reviewer. 3 weeks old. Growing fast.",
    "Indie hacker building AI-powered newsletter summarizer.",
    "Founder @aiops_startup | automating DevOps with LLMs | building daily",

    # AI researcher
    "PhD candidate @MIT | LLM alignment & interpretability | open-source contributor",
    "AI researcher at small lab | RLHF, fine-tuning, evals | papers: arxiv.org/~me",
    "Postdoc in ML. Focus: efficient transformers. Tweeting research tidbits.",
    "ML researcher. Into mechanistic interpretability. Ex-DeepMind intern.",
    "PhD student studying emergent capabilities in LLMs. Learning in public.",
    "AI safety researcher. Sharing thoughts on alignment daily.",
    "Researcher at independent AI lab | multimodal models | tweets = my own",
    "NLP researcher | open-source LLM tools | ACL 2024 paper incoming",
    "Computational linguist turned LLM researcher. Building evals framework.",
    "AI researcher. Working on reasoning in small models. Sharing findings.",

    # AI operator
    "Helping non-technical teams use AI tools daily | AI educator | 12 guides/week",
    "AI consultant. Deploying LLMs for mid-market companies. Notes from the field.",
    "I help founders integrate AI into their workflows. 3 clients/month.",
    "Automating my agency using AI. Documenting every experiment.",
    "Freelance AI engineer. RAG pipelines, fine-tuning, evals. For hire.",
    "Building internal AI tools at a fintech. Sharing what works.",
    "AI product manager. Translating AI capabilities into user features.",
    "Using Claude + Cursor to ship 10x faster. Sharing the stack.",
    "AI integration specialist. 40+ companies transformed. DM for consulting.",
    "No-code AI builder. Zapier + GPT = revenue. Sharing blueprints.",

    # Angel investor
    "Angel investor | 12 bets on early AI tools | founder-first checks",
    "Operator-angel. 8 investments in AI infra. Looking for the next one.",
    "Former CTO. Now angel investor. Writing checks to AI builders. Pitch me.",
    "Scout @somevc | AI-focused | if you're building in LLMs DM me",
    "Angel + advisor | AI agents, data infra, developer tools | open to founders",
    "Investing in pre-seed AI. Especially vertical AI apps. Intros welcome.",
    "Ex-founder. Now backing early AI startups. 5 investments so far.",
    "Seed investor. AI-native companies only. Looking for technical founders.",

    # Noise (general tech, not AI-specific)
    "Software developer. JavaScript, React. Cat dad. 🐱",
    "Frontend engineer. CSS wizard. Tweeting hot takes.",
    "DevRel at a cloud company. Love conferences.",
    "Crypto enthusiast. Web3 builder. Blockchain believer.",
    "Product manager at a SaaS company. Hiring now.",
    "Tech journalist. Covering startups and big tech.",
    "UX designer. Making apps that don't suck.",
    "Data analyst. Python lover. Coffee addict ☕",
    "Marketing strategist. Growth hacking. NFT art collector.",
    "iOS developer. SwiftUI. Indie app maker.",
]

NAMES = [
    "Alex Chen", "Maria Santos", "Raj Patel", "Emma Wright", "James Liu",
    "Sofia Ferreira", "Liam Kim", "Zara Mohammed", "Noah Tanaka", "Ava Nguyen",
    "Ethan Park", "Isabella Rossi", "Mason Garcia", "Olivia Andersen", "Lucas Brown",
    "Mia Johnson", "Logan Zhang", "Charlotte Lee", "Benjamin Wilson", "Amelia Davis",
    "Henry Thompson", "Ella Martinez", "Sebastian White", "Grace Harris", "Owen Taylor",
    "Chloe Clark", "Jack Lewis", "Penelope Walker", "Samuel Hall", "Lily Allen",
    "Daniel Young", "Layla Hernandez", "Matthew King", "Victoria Scott", "David Green",
    "Aria Adams", "Joseph Baker", "Nora Nelson", "Carter Mitchell", "Luna Carter",
    "Wyatt Perez", "Hannah Roberts", "Julian Turner", "Stella Phillips", "Lincoln Campbell",
    "Addison Evans", "Caleb Edwards", "Scarlett Collins", "Ryan Stewart", "Hazel Morris",
    "Dylan Rogers", "Aurora Reed", "Grayson Cook", "Ellie Morgan", "Aiden Bell",
    "Zoe Murphy", "Levi Bailey", "Violet Richardson", "Hudson Cooper", "Savannah Cox",
    "Christian Howard", "Brooklyn Ward", "Jaxon Torres", "Claire Peterson", "Ian Gray",
    "Skylar Ramirez", "Nolan James", "Aaliyah Watson", "Eli Brooks", "Eleanor Kelly",
    "Aaron Sanders", "Maya Price", "Charles Bennett", "Leah Wood", "Thomas Barnes",
    "Audrey Ross", "Connor Henderson", "Paisley Coleman", "Landon Jenkins", "Genesis Perry",
    "Adrian Powell", "Nova Long", "Colton Patterson", "Emilia Hughes", "Josiah Flores",
    "Kinsley Washington", "Luca Butler", "Autumn Simmons", "Easton Foster", "Piper Gonzales",
    "Jordan Bryant", "Briar Alexander", "Dominic Russell", "Everly Griffin", "Zachary Diaz",
]

HASHTAGS_AI = [
    "#buildinpublic", "#LLM", "#AIagents", "#GPT4", "#openai", "#Claude",
    "#MachineLearning", "#AIstartup", "#mlops", "#fineTuning", "#RAG",
    "#promptengineering", "#AItools", "#artificialintelligence", "#deeplearning",
]

TWEET_SAMPLES = [
    "Just shipped v0.1 of my AI agent. It can book meetings autonomously. 3 bugs found, 2 fixed. #buildinpublic",
    "Day 47 of building my LLM startup. Revenue: $0. Lessons: priceless. Thread🧵",
    "Fine-tuned a 7B model on domain-specific data. Accuracy went from 61% → 84%. Here's how:",
    "Hot take: most 'AI products' are just wrappers. Real moat = data + feedback loops.",
    "Published a new eval benchmark for reasoning in small LLMs. Link in bio.",
    "Week 2 update: 200 waitlist signups! The AI writing tool is working. 🚀",
    "My RAG pipeline latency was 4s. Got it to 800ms with these 3 changes:",
    "Signed my first AI consulting client today. $5k/month retainer. It's possible.",
    "Read 12 AI papers this week. Here are the 3 that actually matter:",
    "Just open-sourced my prompt chaining library. 50 stars in 2 hours. #openai",
    "Memo to founders: stop building features, start talking to users. Even in AI.",
    "Thread: How I evaluated 5 LLMs for my use case and picked the winner.",
    "New blog post: Why I left Big Tech to build an AI agent startup.",
    "GPT-4o is wild. I replaced 3 tools in my stack with it today.",
    "Shipping daily is the only strategy that works for AI products right now.",
]


def random_date_within_days(days=30):
    """Return ISO timestamp within the last `days` days."""
    delta = random.randint(0, days * 24 * 60)  # minutes
    dt = datetime.utcnow() - timedelta(minutes=delta)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def random_date_older(min_days=31, max_days=120):
    """Return ISO timestamp older than 30 days (inactive accounts)."""
    delta = random.randint(min_days * 24 * 60, max_days * 24 * 60)
    dt = datetime.utcnow() - timedelta(minutes=delta)
    return dt.strftime("%Y-%m-%dT%H:%M:%SZ")


def generate_username(name):
    parts = name.lower().split()
    patterns = [
        f"{parts[0]}{parts[1]}",
        f"{parts[0]}_{parts[1]}",
        f"{parts[0]}{parts[1]}{random.randint(1, 99)}",
        f"_{parts[0]}{parts[1]}",
        f"{parts[0]}builds",
        f"{parts[0]}ai",
        f"real{parts[0]}{parts[1]}",
    ]
    return random.choice(patterns)


def build_account(idx):
    name = random.choice(NAMES)
    bio = random.choice(BIOS)

    # Assign follower range based on bio type (simulate realistic distribution)
    is_noise = any(
        kw in bio.lower()
        for kw in ["javascript", "css", "crypto", "blockchain", "web3", "nft", "ux designer", "ios developer", "marketing strategist"]
    )

    # ~20% have >10k followers (should be filtered out)
    if random.random() < 0.20:
        followers = random.randint(10001, 80000)
    else:
        followers = random.randint(50, 9999)

    # ~15% inactive (last tweet > 30 days ago)
    if random.random() < 0.15:
        last_tweet_at = random_date_older()
    else:
        last_tweet_at = random_date_within_days(30)

    tweet_count = random.randint(10, 3000)
    following_count = random.randint(50, 2000)
    account_created = (
        datetime.utcnow() - timedelta(days=random.randint(180, 1800))
    ).strftime("%Y-%m-%dT%H:%M:%SZ")

    # Pick 2-4 sample tweets
    num_tweets = random.randint(2, 4)
    recent_tweets = random.sample(TWEET_SAMPLES, num_tweets)

    # Add a hashtag or two to some tweets
    enhanced_tweets = []
    for t in recent_tweets:
        if random.random() < 0.4:
            tag = random.choice(HASHTAGS_AI)
            t = f"{t} {tag}"
        enhanced_tweets.append(t)

    return {
        "id": f"user_{1000000 + idx}",
        "username": generate_username(name),
        "name": name,
        "bio": bio,
        "followers_count": followers,
        "following_count": following_count,
        "tweet_count": tweet_count,
        "account_created_at": account_created,
        "last_tweet_at": last_tweet_at,
        "location": random.choice([
            "San Francisco, CA", "New York, NY", "London, UK", "Berlin, Germany",
            "Singapore", "Remote", "Toronto, Canada", "Amsterdam, NL", "", "Austin, TX",
            "Jakarta, Indonesia", "Bangalore, India", "Seoul, Korea", "Tokyo, Japan",
        ]),
        "verified": random.random() < 0.05,
        "recent_tweets": enhanced_tweets,
        "profile_url": f"https://x.com/{generate_username(name)}",
    }


def main():
    accounts = [build_account(i) for i in range(400)]

    os.makedirs("../data", exist_ok=True)

    # Save as JSON
    with open("../data/raw_accounts.json", "w") as f:
        json.dump(accounts, f, indent=2)
    print(f"✅ Saved {len(accounts)} accounts to data/raw_accounts.json")

    # Save as CSV (flatten recent_tweets to pipe-separated string)
    csv_rows = []
    for acc in accounts:
        row = {k: v for k, v in acc.items() if k != "recent_tweets"}
        row["recent_tweets"] = " | ".join(acc["recent_tweets"])
        csv_rows.append(row)

    with open("../data/raw_accounts.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=csv_rows[0].keys())
        writer.writeheader()
        writer.writerows(csv_rows)
    print(f"✅ Saved {len(accounts)} accounts to data/raw_accounts.csv")


if __name__ == "__main__":
    main()
