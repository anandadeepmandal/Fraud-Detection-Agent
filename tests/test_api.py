from fastapi.testclient import TestClient

from app.main import app


def test_health_and_alert_flow():
    with TestClient(app) as client:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["status"] == "ok"

        alerts = client.get("/api/alerts?limit=5")
        assert alerts.status_code == 200
        records = alerts.json()
        assert records

        alert_id = records[0]["id"]
        update = client.patch(f"/api/alerts/{alert_id}", json={"status": "Investigating"})
        assert update.status_code == 200
        assert update.json()["status"] == "Investigating"

        investigation = client.post(
            f"/api/investigate/{alert_id}",
            json={"question": "Why was this alert flagged?"},
        )
        assert investigation.status_code == 200
        assert investigation.json()["evidence"]


def test_scenario_evaluation_endpoint():
    with TestClient(app) as client:
        response = client.post(
            "/api/evaluate",
            json={
                "amount": 180000,
                "velocity_10m": 12,
                "distance_km": 470,
                "account_age_months": 2,
                "beneficiary_age_days": 0,
                "failed_auth_attempts": 1,
                "channel": "UPI",
                "customer_segment": "Retail",
                "new_device": True,
                "mule_link": True,
                "rapid_fund_dispersion": True
            },
        )
        assert response.status_code == 200
        payload = response.json()
        assert payload["score"] >= 80
        assert payload["reason_codes"]
