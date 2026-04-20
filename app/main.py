"""FastAPI application entrypoint."""

from fastapi import FastAPI

from app.models import AuthorizeRequest, AuthorizeResponse
from app.policy import make_decision
from app.risk_engine import evaluate_risk

app = FastAPI(title="Authorize API", version="1.0.0")


@app.get("/")
def root() -> dict[str, str]:
    return {
        "service": "Authorize API",
        "docs": "/docs",
        "health": "/health",
        "authorize": "POST /authorize",
    }


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/authorize", response_model=AuthorizeResponse)
def authorize(body: AuthorizeRequest) -> AuthorizeResponse:
    risk_score, reason_codes = evaluate_risk(
        body.card_token,
        body.merchant_id,
        body.amount,
    )
    decision, classification = make_decision(risk_score)
    return AuthorizeResponse(
        decision=decision,
        risk_score=risk_score,
        classification=classification,
        reason_codes=reason_codes,
    )
