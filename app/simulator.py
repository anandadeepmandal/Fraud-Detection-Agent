from __future__ import annotations

import random
from datetime import datetime, timedelta, timezone

from app.schemas import ScenarioInput

CIRCLES = [
    "Mumbai", "New Delhi", "Kolkata", "Chennai", "Bengaluru", "Hyderabad",
    "Ahmedabad", "Lucknow", "Bhopal", "Patna", "Guwahati", "Chandigarh",
]
SEGMENTS = ["Retail", "Senior Citizen", "SME", "Corporate", "NRI"]
CHANNELS = ["UPI", "Internet Banking", "IMPS", "Debit Card", "ATM", "Loan Origination", "Cheque"]


class ScenarioSimulator:
    def __init__(self, seed: int = 73621) -> None:
        self.random = random.Random(seed)

    def reseed(self, seed: int) -> None:
        self.random.seed(seed)

    def build(self, preset: str | None = None) -> ScenarioInput:
        preset = preset or self.random.choices(
            ["upi_mule", "account_takeover", "card", "loan", "insider", "benign", "mixed"],
            weights=[24, 20, 14, 10, 7, 10, 15],
            k=1,
        )[0]
        r = self.random
        base = dict(
            circle=r.choice(CIRCLES),
            customer_segment=r.choice(SEGMENTS),
            account_age_months=round(r.uniform(1, 120), 1),
            beneficiary_age_days=round(r.uniform(0, 365), 1),
            amount=round(r.uniform(300, 400_000) / 100) * 100,
            velocity_10m=r.randint(1, 7),
            distance_km=round(r.uniform(0, 1_600), 1),
            failed_auth_attempts=r.randint(0, 4),
            channel=r.choice(CHANNELS),
        )
        if preset == "upi_mule":
            base.update(
                channel="UPI", amount=r.randint(60_000, 350_000), velocity_10m=r.randint(8, 18),
                beneficiary_age_days=r.choice([0, 0.2, 1, 3]), account_age_months=r.uniform(0.2, 6),
                new_device=r.random() < 0.7, mule_link=True, rapid_fund_dispersion=True,
                odd_hour=r.random() < 0.6,
            )
        elif preset == "account_takeover":
            base.update(
                channel=r.choice(["UPI", "Internet Banking", "IMPS"]), amount=r.randint(45_000, 300_000),
                new_device=True, sim_swap=r.random() < 0.65, remote_access_app=r.random() < 0.7,
                risky_ip=True, failed_auth_attempts=r.randint(3, 8), distance_km=r.randint(600, 2_500),
                profile_change=r.random() < 0.5,
            )
        elif preset == "card":
            base.update(
                channel="Debit Card", amount=r.randint(25_000, 180_000), new_device=True,
                risky_ip=True, velocity_10m=r.randint(3, 8), distance_km=r.randint(300, 2_000),
            )
        elif preset == "loan":
            base.update(
                channel="Loan Origination", amount=r.randint(150_000, 900_000),
                account_age_months=r.uniform(0, 4), failed_auth_attempts=r.randint(1, 5),
                risky_ip=r.random() < 0.7, profile_change=True,
            )
        elif preset == "insider":
            base.update(
                channel="Internet Banking", amount=r.randint(400_000, 2_000_000),
                customer_segment="Corporate", privileged_override=True, odd_hour=True,
                rapid_fund_dispersion=r.random() < 0.4,
            )
        elif preset == "benign":
            base.update(
                channel=r.choice(["UPI", "Debit Card"]), amount=r.randint(1_000, 35_000),
                velocity_10m=r.randint(1, 2), beneficiary_age_days=r.randint(90, 900),
                account_age_months=r.randint(24, 180), failed_auth_attempts=0,
                distance_km=r.randint(0, 2_000), new_device=False, risky_ip=False,
            )
        elif preset == "mixed":
            base.update(
                new_device=r.random() < 0.35, sim_swap=r.random() < 0.08,
                risky_ip=r.random() < 0.18, remote_access_app=r.random() < 0.08,
                mule_link=r.random() < 0.1, odd_hour=r.random() < 0.25,
                rapid_fund_dispersion=r.random() < 0.12,
            )
        return ScenarioInput(**base)

    def timestamp(self, max_hours_ago: int = 72) -> datetime:
        minutes = self.random.randint(0, max_hours_ago * 60)
        return datetime.now(timezone.utc) - timedelta(minutes=minutes)
