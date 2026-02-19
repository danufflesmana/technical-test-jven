# Scaling Perspective: Continuous Automated AI Signal Pipeline

## Overview

This document describes how the current prototype — a one-shot batch pipeline for identifying
early-stage AI builders on X/Twitter — would be evolved into a **continuous, production-grade
intelligence system**.

---

## 1. Data Ingestion Strategy

The current prototype uses a static mock dataset. In production, the system would ingest data
from multiple sources continuously:

**Primary: X (Twitter) API v2**
- Use the **filtered stream endpoint** to capture real-time tweets matching AI-related rules
  (keywords: `LLM`, `AI agent`, `building in public`, `#buildinpublic`, etc.)
- Use **user lookup API** to enrich account metadata for each author captured
- Respect rate limits (Basic tier: 10k tweets/month; Pro tier: 1M tweets/month) using a token
  bucket pattern

**Secondary enrichment sources** (optional but high-value):
- GitHub API — detect if the user has public AI-related repos (signals: language = Python,
  topics = `llm`, `openai`, `langchain`, `huggingface`)
- LinkedIn (via scraping or partner API) — validate founder/researcher claims in bio
- Product Hunt — detect recently launched AI products with a matching X handle
- arXiv RSS feed — match X handles to paper authors for researcher validation

**Ingestion rhythm:** Two complementary modes:
1. **Streaming** — real-time tweet capture for hot signal detection (new launches, viral threads)
2. **Batch backfill** — nightly scan of user profiles whose signals haven't been refreshed in 7+
   days

---

## 2. Deduplication Approach

Deduplication operates at two levels:

**Identity deduplication (account-level)**
- Use `user_id` (immutable X identifier) as the primary key — not `username`, which can change
- Store all known accounts in a central PostgreSQL table with `user_id` as the primary key and
  a `last_seen_at` timestamp
- On each ingestion event, perform an **UPSERT**: update metadata if the account already exists,
  insert if new

**Event deduplication (tweet/signal-level)**
- Use `tweet_id` as the unique key for tweet events
- Implement an idempotency layer using a Redis `SET` (or a Bloom filter for scale) to drop
  duplicate tweet IDs before processing — this is critical when the stream reconnects after a
  dropout

**Re-scoring policy**
- Re-run classification only when `last_tweet_at` changes (new tweet detected) or when the
  model version is bumped — avoid unnecessary LLM API calls

---

## 3. Infrastructure Choice

The pipeline has three stages with different scaling needs:

| Stage | Tool | Rationale |
|---|---|---|
| Ingestion | Apache Kafka or AWS Kinesis | Decouples producers (X API listener) from consumers; handles burst traffic |
| Processing / Classification | AWS Lambda or Cloud Run | Stateless, event-driven; scales to zero; cost-effective for spiky workloads |
| Storage | PostgreSQL (+ pgvector optional) | Relational for metadata; pgvector for embedding-based similarity search |
| Scheduling (batch) | Apache Airflow or cron + SQS | DAG-based retry logic; nightly re-enrichment jobs |
| Orchestration | Prefect or Temporal | Workflow state management with built-in retry and observability |

**Recommended minimal stack for MVP scaling:**
`X API listener (EC2 or ECS) → SQS queue → Lambda (classify + score) → PostgreSQL (RDS)`

This avoids Kafka complexity while still decoupling ingestion from processing.

---

## 4. Error Handling Strategy

**API failures (X rate limits)**
- Implement exponential backoff with jitter on HTTP 429 responses
- Queue unprocessed accounts in SQS with a visibility timeout; retry up to 3 times before
  sending to a dead-letter queue (DLQ) for manual review

**LLM classification failures**
- Wrap every LLM call in a try/except; on failure, fall back to the rule-based keyword scorer
  (as implemented in this prototype) — ensuring 100% coverage even during LLM outages
- Log the failure mode (timeout, invalid JSON, rate limit) for model reliability tracking

**Data quality issues**
- Validate incoming records against a Pydantic schema before insertion
- Quarantine records that fail validation into a `staging_rejected` table with the failure reason
- Alert on-call if rejection rate exceeds 5% in a 1-hour window (CloudWatch alarm / PagerDuty)

**Pipeline observability**
- Emit structured logs (JSON) to CloudWatch Logs or Datadog for every ingestion and
  classification event
- Track key metrics: accounts ingested/hour, classification latency p95, LLM token cost/day,
  dedup hit rate

---

## 5. Classification Enrichment Ideas

To improve signal quality over time:

1. **Embedding-based similarity** — encode bios into dense vectors (e.g., `text-embedding-3-small`)
   and cluster accounts; manually label 50–100 high-confidence examples per cluster to build a
   lightweight supervised classifier
2. **Network graph signals** — accounts followed by known AI builders/investors are more likely
   to be relevant; use a 1-hop graph traversal for "warm signal boost"
3. **Temporal signal decay** — reduce `signal_strength` score over time if the account goes
   silent; re-boost when new relevant tweets are detected
4. **Launch event detection** — detect "just launched", "product hunt", "we're live" patterns for
   a real-time +20 founder signal boost

---

## Summary

The prototype demonstrates the core logic: collect → filter → classify → score. Scaling it is
primarily an engineering problem of **decoupling the stages** (stream vs. batch), **deduplicating
reliably** (user_id primary key + Redis for events), and **making classification fault-tolerant**
(rule-based fallback + DLQ). The scoring model itself can start simple and improve iteratively
with labeled feedback from human reviewers.
