"""Maps numeric risk scores to authorization decisions and risk classifications.

Scores are interpreted in three bands: low (approve / NORMAL), medium
(step_up / ELEVATED), and high (block / HIGH_RISK). Boundaries are inclusive
on both ends of each band (0–29, 30–59, 60–100).
"""


def make_decision(risk_score: int) -> tuple[str, str]:
    if risk_score <= 29:
        return "approve", "NORMAL"
    if risk_score <= 59:
        return "step_up", "ELEVATED"
    return "block", "HIGH_RISK"
