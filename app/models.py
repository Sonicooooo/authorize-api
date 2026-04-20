"""Request and response models for API endpoints."""

from typing import Literal

from pydantic import BaseModel, Field


class AuthorizeRequest(BaseModel):
    """Payload for the `/authorize` endpoint."""

    card_token: str
    merchant_id: str
    amount: float


class AuthorizeResponse(BaseModel):
    """Result of an authorization decision from `/authorize`."""

    decision: Literal["approve", "step_up", "block"]
    risk_score: int = Field(ge=0, le=100)
    classification: Literal["NORMAL", "ELEVATED", "HIGH_RISK"]
    reason_codes: list[str]
