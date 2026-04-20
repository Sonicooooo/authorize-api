"""Integration tests for the Authorize API."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_normal_user() -> None:
    response = client.post(
        "/authorize",
        json={
            "card_token": "TOK_123",
            "merchant_id": "MERCH_001",
            "amount": 50,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "approve"
    assert data["classification"] == "NORMAL"


def test_high_amount_step_up() -> None:
    response = client.post(
        "/authorize",
        json={
            "card_token": "TOK_456",
            "merchant_id": "MERCH_002",
            "amount": 600,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "step_up"
    assert data["classification"] == "ELEVATED"
    assert "MEDIUM_AMOUNT" in data["reason_codes"]


def test_fraud_token_block() -> None:
    response = client.post(
        "/authorize",
        json={
            "card_token": "FRAUD_999",
            "merchant_id": "MERCH_003",
            "amount": 100,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "block"
    assert data["classification"] == "HIGH_RISK"
    assert "KNOWN_FRAUD_TOKEN" in data["reason_codes"]


def test_blocked_merchant() -> None:
    response = client.post(
        "/authorize",
        json={
            "card_token": "TOK_789",
            "merchant_id": "BLK_MERCH",
            "amount": 100,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "block"
    assert data["classification"] == "HIGH_RISK"
    assert "BLOCKED_MERCHANT" in data["reason_codes"]


def test_combined_risk() -> None:
    response = client.post(
        "/authorize",
        json={
            "card_token": "SUSP_001",
            "merchant_id": "FOREIGN_MERCH",
            "amount": 1500,
        },
    )
    assert response.status_code == 200
    data = response.json()
    assert data["decision"] == "block"
    assert data["classification"] == "HIGH_RISK"
    assert data["risk_score"] == 100


def test_health_endpoint() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}
