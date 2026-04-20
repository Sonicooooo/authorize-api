"""Deterministic risk scoring for authorization.

Each rule adds points and a reason code when its condition matches. All
applicable rules are applied; points and reasons accumulate. Amount tiers
(HIGH_AMOUNT vs MEDIUM_AMOUNT) are mutually exclusive. The total score is
capped at 100 before returning.
"""


def evaluate_risk(card_token: str, merchant_id: str, amount: float) -> tuple[int, list[str]]:
    score = 0
    reason_codes: list[str] = []

    if amount > 1000:
        score += 55
        reason_codes.append("HIGH_AMOUNT")
    elif 500 < amount <= 1000:
        score += 35
        reason_codes.append("MEDIUM_AMOUNT")

    if merchant_id.startswith("BLK_"):
        score += 60
        reason_codes.append("BLOCKED_MERCHANT")

    if card_token.startswith("SUSP_"):
        score += 30
        reason_codes.append("SUSPICIOUS_TOKEN")

    if card_token.startswith("FRAUD_"):
        score += 60
        reason_codes.append("KNOWN_FRAUD_TOKEN")

    if merchant_id.startswith("FOREIGN_"):
        score += 15
        reason_codes.append("FOREIGN_MERCHANT")

    capped = min(score, 100)
    return capped, reason_codes
