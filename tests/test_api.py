from fastapi.testclient import TestClient

from main import app


def test_health_and_public_feeds() -> None:
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["status"] == "healthy"
        assert health.json()["data_mode"] == "seeded_demo"

        events = client.get("/api/v1/events")
        assert events.status_code == 200
        assert events.json()["Count"] >= 4

        countries = client.get("/api/v1/risk/countries")
        assert countries.status_code == 200
        assert countries.json()["Count"] >= 5


def test_risk_analysis_and_event_details() -> None:
    with TestClient(app) as client:
        active = client.get("/api/v1/events/active")
        assert active.status_code == 200
        event_id = active.json()["value"][0]["id"]

        detail = client.get(f"/api/v1/events/{event_id}")
        assert detail.status_code == 200
        assert "impacts" in detail.json()

        analysis = client.post("/api/v1/risk/analyze", json={"region": "Middle East", "event_type": "armed_conflict", "severity": 8})
        assert analysis.status_code == 200
        assert analysis.json()["simulated_energy_price_impact_pct"] == 22.4
