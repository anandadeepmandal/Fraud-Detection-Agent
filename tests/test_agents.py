from app.agents import orchestrator
from app.schemas import ScenarioInput


def test_high_risk_mule_scenario():
    result = orchestrator.evaluate(
        ScenarioInput(
            amount=250_000,
            velocity_10m=14,
            distance_km=800,
            account_age_months=1,
            beneficiary_age_days=0,
            failed_auth_attempts=4,
            channel="UPI",
            new_device=True,
            mule_link=True,
            rapid_fund_dispersion=True,
            odd_hour=True,
        )
    )
    assert result.score >= 90
    assert result.risk == "Critical"
    assert result.suspected_pattern == "UPI Mule Network"
    assert len(result.agent_trace) >= 6


def test_benign_scenario_remains_low_risk():
    result = orchestrator.evaluate(
        ScenarioInput(
            amount=8_000,
            velocity_10m=1,
            distance_km=40,
            account_age_months=72,
            beneficiary_age_days=300,
            failed_auth_attempts=0,
            channel="UPI",
        )
    )
    assert result.score < 40
    assert result.risk == "Low"
