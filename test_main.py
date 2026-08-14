from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health_check():
    """Verify that the health check endpoint returns 200 and healthy status."""
    response = client.get("/")
    assert response.status_code == 200
    assert response.json()["status"] == "HEALTHY"

def test_valid_auction_request():
    """Verify standard OpenRTB 2.5 payload execution and telemetry output."""
    payload = {
        "id": "test-req-001",
        "imp": [
            {
                "id": "imp-test-1",
                "bidfloor": 0.50,
                "banner": {"w": 300, "h": 250}
            }
        ],
        "device": {
            "ip": "127.0.0.1",
            "ua": "pytest-runner-agent",
            "os": "Android"
        },
        "tmax": 120
    }
    response = client.post("/v1/auction", json=payload)
    
    # Can return 200 (auction won) or 204 (no-fill if bids fall below floor)
    assert response.status_code in [200, 204]
    if response.status_code == 200:
        data = response.json()
        assert data["id"] == "test-req-001"
        assert "seatbid" in data
        assert "diagnostic_telemetry" in data
        assert data["diagnostic_telemetry"]["clearing_rule"] == "SECOND_PRICE"

def test_invalid_payload_missing_required_fields():
    """Simulate partner error: missing mandatory banner width 'w'."""
    payload = {
        "id": "test-req-broken",
        "imp": [
            {
                "id": "imp-1",
                "banner": {"h": 250}  # Missing 'w'
            }
        ]
    }
    response = client.post("/v1/auction", json=payload)
    # FastAPI schema validation catches this and returns 422
    assert response.status_code == 422