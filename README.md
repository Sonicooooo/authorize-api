# Authorize API

A small FastAPI service that evaluates card authorization requests using a deterministic risk engine and a fixed decision policy. Each request returns a decision (`approve`, `step_up`, or `block`), a numeric risk score, a risk classification, and machine-readable reason codes for auditing and downstream handling.

## Install and run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

The API is served at `http://127.0.0.1:8000` by default. Interactive OpenAPI docs are available at `/docs`.

## Run tests

```bash
pytest tests/
```

## Postman / curl examples

Replace the host/port if your server differs.

**Normal approval** — low risk, no rule hits:

```bash
curl -s -X POST "http://127.0.0.1:8000/authorize" \
  -H "Content-Type: application/json" \
  -d '{"card_token":"TOK_123","merchant_id":"MERCH_001","amount":50}'
```

**Step-up (suspicious token)** — `SUSP_` prefix adds risk; typical outcome is `step_up` / `ELEVATED`:

```bash
curl -s -X POST "http://127.0.0.1:8000/authorize" \
  -H "Content-Type: application/json" \
  -d '{"card_token":"SUSP_001","merchant_id":"MERCH_002","amount":100}'
```

**Block (fraud token + high amount)** — known fraud pattern plus a high transaction amount:

```bash
curl -s -X POST "http://127.0.0.1:8000/authorize" \
  -H "Content-Type: application/json" \
  -d '{"card_token":"FRAUD_999","merchant_id":"MERCH_003","amount":2000}'
```

## Risk rules

Rules are evaluated in a fixed order. Every rule that matches adds points and appends a reason code. Amount rules (`HIGH_AMOUNT` vs `MEDIUM_AMOUNT`) are mutually exclusive. The total score is summed and **capped at 100**.

| Rule | Condition | Points | Reason code |
|------|-----------|--------|-------------|
| High amount | `amount > 1000` | 55 | `HIGH_AMOUNT` |
| Medium amount | `500 < amount ≤ 1000` | 35 | `MEDIUM_AMOUNT` |
| Blocked merchant | `merchant_id` starts with `BLK_` | 60 | `BLOCKED_MERCHANT` |
| Suspicious token | `card_token` starts with `SUSP_` | 30 | `SUSPICIOUS_TOKEN` |
| Known fraud token | `card_token` starts with `FRAUD_` | 60 | `KNOWN_FRAUD_TOKEN` |
| Foreign merchant | `merchant_id` starts with `FOREIGN_` | 15 | `FOREIGN_MERCHANT` |

## Decision policy

The final `decision` and `classification` depend only on the **capped** risk score (0–100):

| Risk score | Decision | Classification |
|------------|----------|----------------|
| 0–29 | `approve` | `NORMAL` |
| 30–59 | `step_up` | `ELEVATED` |
| 60–100 | `block` | `HIGH_RISK` |
