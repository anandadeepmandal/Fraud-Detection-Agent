from __future__ import annotations

import os
from dataclasses import dataclass


@dataclass(frozen=True)
class Settings:
    app_name: str = os.getenv("APP_NAME", "SBI Fraud Detective Agent Platform")
    environment: str = os.getenv("ENVIRONMENT", "development")
    seed: int = int(os.getenv("SIMULATION_SEED", "73621"))
    initial_alerts: int = int(os.getenv("INITIAL_ALERTS", "72"))
    max_batch_size: int = int(os.getenv("MAX_BATCH_SIZE", "250"))
    allow_docs: bool = os.getenv("ALLOW_API_DOCS", "true").lower() == "true"


settings = Settings()
